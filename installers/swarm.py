#!/usr/bin/env python3
"""Preflight the existing OMP grant and launch a fresh interactive session only on request."""
import argparse
import json
import os
from pathlib import Path
import subprocess

from install import check_parts


def command(repo, provider, preset, config):
    check_parts(repo)
    if not repo.is_absolute() or '..' in repo.parts or not (repo / '.git').exists():
        raise ValueError('pass the absolute Git checkout root, not its parent or a subdirectory')

    def run(*cmd):
        return subprocess.check_output(cmd, cwd=repo, text=True, timeout=15).strip()

    if Path(run('git', 'rev-parse', '--show-toplevel')) != repo:
        raise ValueError('unexpected Git root')
    if run('git', 'status', '--porcelain', '--untracked-files=all', '--ignored'):
        raise ValueError('use a clean checkout without untracked or ignored files')
    head = run('git', 'rev-parse', '--verify', 'HEAD')
    if not provider or provider.startswith('-') or '/' in provider or ':' in provider:
        raise ValueError('use a provider ID from the local OMP catalog')
    worker = provider + '/gpt-6.1-terra'
    planner = provider + '/gpt-6.3-astra'
    overlay = []
    if config:
        check_parts(config)
        if not config.is_absolute() or '..' in config.parts or not config.is_file() or config.is_relative_to(repo):
            raise ValueError('use an external absolute operator config')
        overlay = ['--config', str(config)]
    settings = json.loads(run('omp', 'config', 'list', '--json', *overlay))
    required = {'task.isolation.enabled': True, 'task.isolation.apply': False,
                'task.perCallModel': 'on', 'task.agentModelOverrides': {},
                'task.maxConcurrency': 2, 'task.maxRecursionDepth': 1,
                'task.perCallModelAllow': [worker]}
    blocked = [key for key, value in required.items() if settings.get(key, {}).get('value') != value]
    if blocked:
        raise ValueError('operator settings required: ' + ', '.join(blocked))
    for route in (worker, planner):
        model = route.split('/')[1]
        catalog = json.loads(run('omp', 'models', 'find', model, '--json', *overlay))
        if isinstance(catalog, dict):
            catalog = catalog.get('models', [])
        if not any(item.get('id') == model and item.get('provider') == provider for item in catalog):
            raise ValueError(f'not in catalog: {route}')
    cmd = ['omp', '--cwd', str(repo), '--preset', preset, '--model', planner + ':medium',
           '--no-prewalk', *overlay]
    return {'head': head, 'worker': worker + ':medium', 'command': cmd}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--provider', default='openai-codex', help='exact provider on this host')
    parser.add_argument('--preset', default='Deep', help='operator-reviewed preset on this host')
    parser.add_argument('--repo', required=True, type=Path)
    parser.add_argument('--config', type=Path, help='existing operator-approved overlay only')
    parser.add_argument('--launch', metavar='REVIEWED_HEAD', help='start a new interactive OMP at this exact commit')
    args = parser.parse_args()
    try:
        result = command(args.repo, args.provider, args.preset, args.config)
        if args.launch is None:
            print(json.dumps(result))
            return
        if args.launch != result['head']:
            raise ValueError('HEAD changed since review')
        os.chdir(args.repo)
        os.execvp('omp', result['command'])
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
