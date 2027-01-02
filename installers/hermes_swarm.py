"""Compile a reviewed Economy wave for Hermes; never start workers or modify a profile."""
import argparse
import json
from pathlib import Path
import runpy

from install import REPO

validate = runpy.run_path(str(REPO / 'runtimes/omp/skills/economy-swarm/plan.py'))['build']


def compile_wave(wave, worker, cap, config):
    if type(cap) is not int or not 1 <= cap <= 2:
        raise ValueError('expected one or two approved workers')
    checked = validate(wave, worker, cap)
    route, effort = worker.rsplit(':', 1)
    provider, model = route.split('/', 1)
    if provider == 'auto' or model == 'auto' or '@' in model or effort not in ('low', 'medium', 'high'):
        raise ValueError('expected explicit Hermes provider/model:effort')
    required = {'provider': provider, 'model': model, 'reasoning_effort': effort,
                'max_spawn_depth': 1, 'fallback_providers': [], 'inherit_mcp_toolsets': False,
                'subagent_auto_approve': False}
    for key, value in required.items():
        if type(config.get(key)) is not type(value) or config[key] != value:
            raise ValueError(f'profile mismatch: delegation.{key}')
    limit = config.get('max_concurrent_children')
    if type(limit) is not int or not len(checked['tasks']) <= limit <= cap:
        raise ValueError('profile concurrency outside approved bounds')
    if type(config.get('max_iterations')) is not int or config['max_iterations'] < 1:
        raise ValueError('missing child iteration budget')
    return {'tasks': [
        {'context': checked['context'],
         'goal': f"{item['name']}: propose a patch only; no edits, execution, delegation or external actions. "
                 f"Allowed paths: {', '.join(item['writes'])}\n{item['change']}\nAcceptance: {item['acceptance']}"}
        for item in wave['tasks']]}


def main():
    from hermes_cli.config import load_config_readonly
    from hermes_cli.profiles import get_profile_dir
    from hermes_constants import get_hermes_home
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    parser.add_argument('--profile', required=True)
    parser.add_argument('--worker-model', required=True)
    parser.add_argument('--max-workers', type=int, required=True)
    args = parser.parse_args()
    try:
        home = get_profile_dir(args.profile)
        if not home.is_dir() or not home.samefile(get_hermes_home()):
            raise ValueError('selected profile does not match the active Hermes home')
        if not args.plan.is_file() or args.plan.stat().st_size > 256000:
            raise ValueError('expected a bounded local wave')
        config = load_config_readonly().get('delegation')
        if not isinstance(config, dict):
            raise ValueError('no delegation policy')
        print(json.dumps(compile_wave(json.loads(args.plan.read_bytes()), args.worker_model,
                                      args.max_workers, config), ensure_ascii=False))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
