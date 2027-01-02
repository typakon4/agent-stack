#!/usr/bin/env python3
"""Build Linux profile overlays. Never merge into a running client's home."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import uuid

from decision_guard import SKILL, render
from install import REPO, check_parts, check_source, destination_root, plan, relative_path

MANIFEST = json.loads((REPO / 'manifest.yaml').read_text(encoding='utf-8'))
SPEC = MANIFEST['parity']
GENERATION = re.compile(r'[0-9a-f]{64}-[0-9a-f]{12}')


def encoded(data):
    return (json.dumps(data, sort_keys=True, indent=2) + '\n').encode()


def adapter(client):
    if client.startswith('omp-'):
        return Path('.omp/agent'), 'mcp.json'
    return Path('.gemini/config'), 'mcp_config.json'


def payload(args):
    runtime = args.client.split('-')[0]
    base, config = adapter(args.client)
    files = {}

    def add(source, dest):
        paths = source.rglob('*') if source.is_dir() else [source]
        for path in paths:
            if path.is_file():
                target = dest / path.relative_to(source)
                if target in files:
                    raise ValueError(f'duplicate target: {target}')
                files[target] = path.read_bytes()

    names = list(SPEC['core'])
    if args.design:
        names.extend(c['name'] for c in MANIFEST['components'] if c['runtime'] == 'shared'
                     and c['type'] == 'skill' and 'omp' in c['targets'] and c['status'] == 'optional'
                     and c['name'] not in names)
    extra = list(SPEC['skills'])
    swarm = SPEC['swarm'][runtime]
    (names if runtime == 'omp' else extra).append(swarm)
    for name, source, dest, _ in plan('omp', names, None):
        if runtime != 'omp' and not source.is_relative_to(REPO / 'shared'):
            raise ValueError(f'not portable: {name}')
        add(source, base / dest)
    for name in extra:
        if not re.fullmatch('[a-z][a-z0-9-]*', name):
            raise ValueError('invalid skill name')
        source = REPO / 'parity/skills' / name
        check_source(source)
        text = (source / 'SKILL.md').read_text(encoding='utf-8')
        header, separator, _ = text.partition('\n---\n')
        if not separator or not header.startswith('---\n') or f'name: {name}' not in header.splitlines():
            raise ValueError(f'skill name mismatch: {name}')
        add(source, base / 'skills' / name)
    files[base / 'agent-stack/decision-guard.md'] = render(
        runtime, files[base / 'skills' / SKILL / 'SKILL.md'])
    servers = {}
    for name in args.mcp:
        # Host-owned wrappers bind a specific identity. No credentials or host paths in releases.
        entry = ({'command': 'codegraph', 'args': ['serve', '--mcp']} if name == 'codegraph'
                 else {'command': f'agent-stack-{args.client}-{name}', 'args': []})
        entry.update({'type': 'stdio'} if runtime == 'omp' else {'disabled': False})
        servers[name] = entry
    files[base / config] = encoded({'mcpServers': servers})
    backends = {'python3': 'python', 'rg': 'ripgrep', 'codegraph': 'npm:@colbymchenry/codegraph',
                'rtk': 'github:rtk-ai/rtk'}
    tools = [f'"{backends.get(tool, tool)}" = "{pin}"' for tool, pin in SPEC['tools'].items()
             if tool != 'git']
    files[base / 'agent-stack/mise.toml'] = ('[tools]\n' + '\n'.join(tools) + '\n').encode()
    files[base / 'agent-stack/release.json'] = encoded({
        'client': args.client, 'version': SPEC['release'], 'runtime': SPEC['clients'][args.client],
        'tools': SPEC['tools'], 'jev': MANIFEST['jev']['commit'] if 'jev' in servers else None})
    return files


def hashes(files):
    return {str(p): hashlib.sha256(data).hexdigest() for p, data in files.items()}


def digest(index):
    return hashlib.sha256(encoded(index)).hexdigest()


def inspect(root):
    check_parts(root)
    if not root.is_dir():
        raise ValueError('missing release directory')
    result = {}
    for path in root.rglob('*'):
        info = path.lstat()
        if stat.S_ISDIR(info.st_mode):
            continue
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError('unsafe entry in release')
        with path.open('rb') as stream:
            result[str(path.relative_to(root))] = hashlib.file_digest(stream, 'sha256').hexdigest()
    return result


def current(root):
    link = root / 'current'
    if not link.is_symlink():
        if link.exists():
            raise ValueError('current is not a managed link')
        return None, {}
    name = os.readlink(link)
    if not GENERATION.fullmatch(name):
        raise ValueError('invalid current link')
    return name, inspect(root / name)


def switch(root, name):
    with tempfile.TemporaryDirectory(dir=root) as staging:
        link = Path(staging) / 'new'
        link.symlink_to(name)
        os.replace(link, root / 'current')


def release(args, files):
    import fcntl
    store = destination_root(args.store)
    root = store / args.client
    check_parts(root)
    for path in (store, root):
        if path.exists() and (not path.is_dir() or path.stat().st_uid != os.getuid()
                              or path.stat().st_mode & 0o077):
            raise ValueError('store must be a private owner-only directory')
    fd = os.open(store, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        old, actual = current(root)
        if args.action == 'rollback':
            if not old or not GENERATION.fullmatch(args.to):
                raise ValueError('invalid generation')
            target = inspect(root / args.to)
            if digest(target) != args.to[:64]:
                raise ValueError('rollback target has drifted')
            base, _ = adapter(args.client)
            meta = root / args.to / base / 'agent-stack/release.json'
            if json.loads(meta.read_bytes())['client'] != args.client:
                raise ValueError('wrong client')
            switch(root, args.to)
            return {'previous': old, 'current': args.to}, 0
        expected = hashes(files)
        pin = digest(expected)
        if args.expect and args.expect != pin:
            raise ValueError('candidate digest differs from approved pin')
        drift = sorted(key for key in actual.keys() | expected.keys() if actual.get(key) != expected.get(key))
        if not old:
            drift.insert(0, 'missing')
        result = {'current': old, 'candidate': pin, 'drift': drift}
        if args.action == 'diff':
            return result, int(bool(drift))
        if old and digest(actual) != old[:64] and not args.repair:
            raise ValueError('local changes: inspect diff before explicit --repair')
        if not drift and old[:64] == pin:
            return result, 0
        root.mkdir(mode=0o700, exist_ok=True)
        name = pin + '-' + uuid.uuid4().hex[:12]
        with tempfile.TemporaryDirectory(dir=root, prefix='.stage-') as stage:
            tree = Path(stage) / 'tree'
            for path, data in files.items():
                dest = tree / relative_path(str(path))
                dest.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                with dest.open('xb') as stream:
                    stream.write(data)
            if inspect(tree) != expected:
                raise ValueError('staging verification failed')
            tree.rename(root / name)
        switch(root, name)
        return {'previous': old, 'current': name, 'candidate': pin}, 0
    finally:
        os.close(fd)


def doctor(args, files):
    base, config = adapter(args.client)
    home = args.home.resolve(strict=True)
    profile = home / base
    skills = {}
    wanted = {}
    for rel, data in files.items():
        if rel.is_relative_to(base / 'skills'):
            name, *parts = rel.relative_to(base / 'skills').parts
            wanted.setdefault(name, {})[Path(*parts)] = data
    for name, contents in wanted.items():
        folders = [profile / 'skills', home / '.agents/skills']
        if args.client.startswith('agy-'):
            folders.insert(0, home / '.gemini/antigravity-cli/skills')
        for folder in folders:
            path = folder / name
            if (path / 'SKILL.md').is_file():
                try:
                    skills[name] = 'match' if inspect(path) == hashes(contents) else 'different'
                except (OSError, ValueError):
                    skills[name] = 'unverified'
                break
        else:
            skills[name] = 'missing'
    config_path = profile / config
    mcp = {}
    if config_path.is_file():
        config_data = json.loads(config_path.read_bytes())
        if not isinstance(config_data, dict) or not isinstance(config_data.get('mcpServers', {}), dict):
            raise ValueError('expected a JSON object with an mcpServers map')
        entries = config_data.get('mcpServers', {})
        for key in SPEC['mcp']:
            if key in entries:
                entry = entries[key]
                if not isinstance(entry, dict):
                    raise ValueError(f'{key}: expected a server object')
                mcp[key] = 'disabled' if entry.get('disabled') or entry.get('enabled') is False else 'configured'
    tools = {}
    runtime = args.client.split('-')[0]
    for name, pin in {**SPEC['tools'], runtime: SPEC['clients'][args.client]}.items():
        version = None
        if shutil.which(name):
            run = subprocess.run([name, '--version'], capture_output=True, timeout=5, text=True)
            match = re.search(r'\b(\d+\.\d+(?:\.\d+)?)', run.stdout.lstrip('v'))
            version = match[1] if match and not run.returncode else 'unknown'
        tools[name] = {'observed': version, 'target': pin, 'match': version == pin}
    return {'skills': skills, 'tools': tools, 'mcp': {k: mcp.get(k, 'missing') for k in SPEC['mcp']},
            'unresolved': [k for k, v in json.loads(files[base / config])['mcpServers'].items()
                           if not shutil.which(v['command'])]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    for action in ('doctor', 'diff', 'sync', 'rollback'):
        cmd = commands.add_parser(action)
        cmd.add_argument('client', choices=SPEC['clients'])
        if action == 'doctor':
            cmd.add_argument('--home', type=Path, default=Path.home())
        else:
            cmd.add_argument('--store', required=True)
        if action == 'rollback':
            cmd.add_argument('--to', required=True)
        else:
            cmd.add_argument('--design', action='store_true')
            cmd.add_argument('--mcp', action='append', choices=SPEC['mcp'], default=[])
            if action != 'doctor':
                cmd.add_argument('--expect')
        if action == 'sync':
            cmd.add_argument('--repair', action='store_true')
    args = parser.parse_args()
    try:
        files = payload(args) if args.action != 'rollback' else None
        if args.action == 'doctor':
            result, status = doctor(args, files), 0
        else:
            result, status = release(args, files)
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as exc:
        parser.error(str(exc))
    print(json.dumps(result, sort_keys=True))
    return status


if __name__ == '__main__':
    raise SystemExit(main())
