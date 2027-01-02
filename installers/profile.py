#!/usr/bin/env python3
"""Promote portable directories into a stopped Linux client. Never import client settings."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import uuid

from decision_guard import startup
from install import check_parts, relative_path
from parity import SPEC, adapter, digest, encoded, hashes, inspect, payload


RULE = 'agent-stack-delivery.md'


def location(profile, name):
    if name == RULE:
        return profile / 'rules' / RULE
    if name == 'agent-stack':
        return profile / name
    if not re.fullmatch('[a-z][a-z0-9-]*', name):
        raise ValueError('invalid skill')
    return profile / 'skills' / name


def fingerprint(path):
    check_parts(path)
    if not path.exists():
        return None
    if path.name == RULE:
        if not path.is_file() or path.stat().st_nlink != 1 or path.stat().st_size > 65536:
            raise ValueError('unsafe delivery rule')
        return digest(hashes({Path('.'): path.read_bytes()}))
    return digest(inspect(path))


def transaction(state, key):
    if not re.fullmatch('[a-f0-9]{32}', key):
        raise ValueError('invalid transaction')
    folder = state / key
    check_parts(folder)
    return folder


def read_record(folder):
    path = folder / 'record.json'
    check_parts(path)
    return json.loads(path.read_bytes())


def pointer(state, key):
    tmp = state / uuid.uuid4().hex
    with tmp.open('xb') as f:
        f.write(key.encode())
    tmp.replace(state / 'head')


def candidate(args, profile, owned):
    base, _ = adapter(args.client)
    groups = {}
    for path, data in payload(args).items():
        rel = path.relative_to(base)
        if rel.parts[0] == 'skills':
            name, *rest = rel.parts[1:]
        elif rel.parts[0] == 'agent-stack':
            name, *rest = rel.parts
        else:
            continue  # MCP and all other host settings remain outside this transaction.
        groups.setdefault(name, {})[relative_path('/'.join(rest))] = data
    if args.delivery or RULE in owned:
        runtime = args.client.split('-')[0]
        groups[RULE] = {Path('.'): startup(runtime, groups['agent-stack'][Path('decision-guard.md')], SPEC['release'])}
    change, preserve, matched = {}, [], []
    for name, files in groups.items():
        path = location(profile, name)
        other = [args.home / '.agents/skills']
        if args.client.startswith('agy-'):
            other.append(args.home / '.gemini/antigravity-cli/skills')
        if name != 'agent-stack' and any(os.path.lexists(root / name) for root in other):
            preserve.append(name)
            continue
        if path.is_symlink() or (path.exists() and name not in owned):
            preserve.append(name)
            continue
        old = fingerprint(path)
        new = digest(hashes(files))
        if old != owned.get(name):
            preserve.append(name)
        elif old == new:
            matched.append(name)
        else:
            change[name] = {'old': old, 'new': new}
    summary = {'client': args.client, 'change': sorted(change), 'preserve': sorted(preserve),
               'matched': sorted(matched)}
    summary['pin'] = digest([summary, change, str(profile), owned])
    return summary, change, groups


def rollback(profile, state, folder, record):
    # Validate the entire set before moving anything. Each move can be resumed after interruption.
    moves = []
    for name, pair in record['change'].items():
        dest = location(profile, name)
        backup = folder / 'old' / name
        staged = folder / 'new' / name
        live, saved, pending = map(fingerprint, (dest, backup, staged))
        old, new = pair['old'], pair['new']
        if (live, saved, pending) == (old, None, new):
            continue
        if (live, saved, pending) == (new, old, None):
            moves.append((dest, staged))
        elif (live, saved, pending) != (None, old, new):
            raise ValueError(f'{name}: local changes or damaged backup; refusing rollback')
        if old is not None:
            moves.append((backup, dest))
    (folder / 'complete').unlink(missing_ok=True)
    for source, dest in moves:
        source.rename(dest)
    pointer(state, record['previous'])
    return {'restored': sorted(record['change']), 'head': record['previous']}


def execute(args, profile):
    state = profile / '.agent-stack-history'
    head = state / 'head'
    check_parts(head)
    rules = profile / 'rules'
    check_parts(rules)
    if rules.exists() and (not rules.is_dir() or rules.stat().st_uid != os.getuid()
                           or rules.stat().st_mode & 0o022):
        raise ValueError('unsafe rules directory')
    check_parts(profile / 'skills')
    skills = profile / 'skills'
    if skills.exists() and (not skills.is_dir() or skills.stat().st_uid != os.getuid()
                            or skills.stat().st_mode & 0o022):
        raise ValueError('unsafe skills directory')
    if state.exists() and (state.stat().st_uid != os.getuid() or state.stat().st_mode & 0o077):
        raise ValueError('history must be owner-only')
    key = head.read_text().strip() if head.exists() else ''
    owned = {}
    if key:
        folder = transaction(state, key)
        record = read_record(folder)
        if record['client'] != args.client:
            raise ValueError('wrong client for this history')
        if args.action == 'rollback' and args.id == key:
            return rollback(profile, state, folder, record)
        if not (folder / 'complete').is_file():
            raise ValueError(f'interrupted update: rollback --id {key}')
        owned = record['owned']
    if args.action == 'rollback':
        raise ValueError('only the current transaction can be rolled back')
    summary, change, groups = candidate(args, profile, owned)
    summary['head'] = key
    if args.action == 'preview':
        return summary
    if summary['pin'] != args.expect:
        raise ValueError('preview changed; inspect it again')
    if not change:
        return summary
    state.mkdir(mode=0o700, exist_ok=True)
    folder = transaction(state, uuid.uuid4().hex)
    folder.mkdir(mode=0o700)
    (folder / 'old').mkdir()
    for name, pair in change.items():
        staged = folder / 'new' / name
        for rel, data in groups[name].items():
            dest = staged / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open('xb') as stream:
                stream.write(data)
        if fingerprint(staged) != pair['new']:
            raise ValueError('invalid staging')
        owned[name] = pair['new']
    record = {'client': args.client, 'previous': key, 'change': change, 'owned': owned}
    (folder / 'record.json').write_bytes(encoded(record))
    (profile / 'skills').mkdir(mode=0o700, exist_ok=True)
    if RULE in change:
        rules.mkdir(mode=0o700, exist_ok=True)
    pointer(state, folder.name)
    try:
        for name, pair in change.items():
            dest = location(profile, name)
            if fingerprint(dest) != pair['old']:
                raise ValueError(f'{name}: concurrent change')
            if pair['old'] is not None:
                dest.rename(folder / 'old' / name)
            (folder / 'new' / name).rename(dest)
        (folder / 'complete').touch(exist_ok=False)
    except (OSError, ValueError):
        rollback(profile, state, folder, record)
        raise
    return {**summary, 'id': folder.name}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.set_defaults(mcp=[])
    actions = parser.add_subparsers(dest='action', required=True)
    for action in ('preview', 'apply', 'rollback'):
        cmd = actions.add_parser(action)
        cmd.add_argument('client', choices=SPEC['clients'])
        cmd.add_argument('--home', required=True, type=Path)
        if action == 'rollback':
            cmd.add_argument('--id', required=True)
        else:
            cmd.add_argument('--design', action='store_true')
            cmd.add_argument('--delivery', action='store_true', help='activate the native Decision Guard rule')
            if action == 'apply':
                cmd.add_argument('--expect', required=True)
    args = parser.parse_args()
    try:
        if not args.home.is_absolute() or '..' in args.home.parts or args.home == Path('/'):
            raise ValueError('use an absolute client home')
        profile = args.home / adapter(args.client)[0]
        check_parts(profile)
        if profile.stat().st_uid != os.getuid() or profile.stat().st_mode & 0o022:
            raise ValueError('profile owner or permissions mismatch')
        fd = os.open(profile, os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            print(json.dumps(execute(args, profile), sort_keys=True))
        finally:
            os.close(fd)
    except (ValueError, KeyError, OSError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
