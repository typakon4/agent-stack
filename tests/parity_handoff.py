"""Run against an explicitly supplied, trusted Personal OS stdio server on disposable data only."""
import json
import os
from pathlib import Path
import selectors
import subprocess
import sys
import tempfile


def call(proc, method, params):
    request = {'jsonrpc': '2.0', 'method': method, 'params': params}
    if not method.startswith('notifications/'):
        request['id'] = 1
    proc.stdin.write(json.dumps(request).encode() + b'\n')
    proc.stdin.flush()
    if 'id' not in request:
        return
    with selectors.DefaultSelector() as selector:
        selector.register(proc.stdout, selectors.EVENT_READ)
        if not selector.select(10):
            raise TimeoutError(method)
        reply = json.loads(proc.stdout.readline())
    if reply.get('id') != 1 or 'result' not in reply:
        raise ValueError(f'Invalid response: {method}')
    return reply['result']


def run(server, home, resume):
    env = {'PATH': os.environ['PATH'], 'HOME': str(home), 'MCP_DB_PATH': str(home / 'fixture.sqlite')}
    with subprocess.Popen(['node', server], cwd=home, env=env, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as proc:
        try:
            call(proc, 'initialize', {'protocolVersion': '2025-03-26', 'capabilities': {},
                                      'clientInfo': {'name': 'parity', 'version': '1'}})
            call(proc, 'notifications/initialized', {})

            def tool(method, **args):
                result = call(proc, 'tools/call', {'name': method, 'arguments': args})
                if result.get('isError'):
                    raise ValueError(f'failed {method}')
                return json.loads(result['content'][0]['text'])

            project = 'parity-fixture'
            if not resume:
                tool('create_project', id=project, name='Synthetic parity fixture')
            context = tool('get_context', project=project)
            if resume:
                record = context['handoffs'][0]
                if record['sessionId'] != 'isolated-a' or record['result'] != 'accepted':
                    raise ValueError('lost handoff')
                return
            args = dict(project=project, baseRevision=context['revision'], sessionId='isolated-a',
                        agent='fixture', goal='restart', result='accepted')
            tool('save_handoff', **args)
            stale = call(proc, 'tools/call', {'name': 'save_handoff',
                                              'arguments': {**args, 'sessionId': 'stale'}})
            if not stale.get('isError'):
                raise ValueError('stale revision accepted')
        finally:
            proc.kill()


if __name__ == '__main__':
    script = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory() as tmp:
        run(script, Path(tmp), False)
        run(script, Path(tmp), True)
    print('stdio MCP: read, handoff, stale rejection, process kill and recovery OK')
