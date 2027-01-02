"""Render reviewed startup context to stdout; never edit a client profile."""
import argparse
import hashlib
import sys

from install import plan

SKILL = 'proof-gated-coding-delivery'
NATIVE = {
    'omp': 'Use the current turn for the next authorized action, not a suggested user message or a deferred wake.',
    'agy': ('Finish the requested work, not just a task artifact. Respect Plan mode and approval gates. '
            'For a small task use one or two short sentences. Omit file links, tool logs and step lists unless requested.'),
    'hermes': ('Work within the current profile and run. Do not schedule a follow-up, resume another session '
               'or reset the turn limit. Keep Telegram replies in the original chat/topic via the gateway. '
               'Verify SSH changes on the selected remote host. For delegation use personal-operator-baseline.'),
}


def render(runtime, skill):
    _, header, body = skill.decode('utf-8').partition('\n---\n')
    guard, boundary, _ = body.partition('\n## Conditional proof\n')
    if not header or not boundary or '\n## Decision Guard\n' not in guard:
        raise ValueError('missing Decision Guard in delivery skill')
    prefix = '---\ntrigger: always_on\n---\n\n' if runtime == 'agy' else ''
    return (prefix + guard.strip() + '\n\n' + NATIVE[runtime] + '\n').encode('utf-8')


def startup(runtime, guard, version):
    header = b'---\nalwaysApply: true\n---\n\n' if runtime == 'omp' else b''
    stamp = hashlib.sha256(guard).hexdigest()[:12]
    return header + guard + f'\nAgent Stack {version} · {stamp}\n'.encode()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runtime', choices=NATIVE)
    parser.add_argument('--startup', action='store_true', help='include native activation metadata and fingerprint')
    args = parser.parse_args()
    runtime = args.runtime
    [(_, source, _, _)] = plan('omp' if runtime == 'agy' else runtime, [SKILL], None)
    data = render(runtime, (source / 'SKILL.md').read_bytes())
    if args.startup:
        import json
        from install import REPO
        version = json.loads((REPO / 'manifest.yaml').read_bytes())['parity']['release']
        data = startup(runtime, data, version)
    sys.stdout.buffer.write(data)
