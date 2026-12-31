"""Exercise the Linux release boundary with private temporary homes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / 'installers/parity.py'


@unittest.skipUnless(sys.platform.startswith('linux'), 'Linux profile store')
class Parity(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def cli(self, *args, status=0):
        result = subprocess.run([sys.executable, '-B', CLI, *args, '--store', self.root],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, status, result.stderr + result.stdout)
        if status != 2:
            return json.loads(result.stdout)

    def test_clients(self):
        for client in ('omp-local', 'omp-cloud', 'agy-local', 'agy-cloud'):
            with self.subTest(client=client):
                home = self.root / client / 'current'
                self.assertIn('missing', self.cli('diff', client, status=1)['drift'])
                self.assertFalse(home.parent.exists())
                self.cli('sync', client, '--mcp', 'personal-os')
                omp = client.startswith('omp')
                profile = home / ('.omp/agent' if omp else '.gemini/config')
                skills = profile / 'skills'
                for name in ('personal-os-workflow', 'code-review', 'tdd', 'proof-gated-coding-delivery'):
                    self.assertTrue((skills / name / 'SKILL.md').is_file())
                self.assertEqual((skills / 'economy-swarm').exists(), omp)
                self.assertEqual((skills / 'bounded-swarm').exists(), not omp)
                config = profile / ('mcp.json' if omp else 'mcp_config.json')
                servers = json.loads(config.read_text())['mcpServers']
                self.assertEqual(set(servers), {'personal-os'})
                self.assertIn(client, servers['personal-os']['command'])
                self.assertNotIn('env', servers['personal-os'])
                self.assertEqual(self.cli('diff', client, '--mcp', 'personal-os')['drift'], [])

    def test_repair_update_resume_rollback(self):
        args = ('omp-local',)
        home = self.root / args[0] / 'current'
        self.cli('sync', *args)
        original = home.resolve()
        self.cli('sync', *args)
        self.assertEqual(home.resolve(), original)
        (home.parent / '.stage-crashed').mkdir()
        self.cli('sync', *args, '--design')
        updated = home.resolve()
        self.assertTrue((home / '.omp/agent/skills/animate/SKILL.md').exists())
        self.cli('rollback', *args, '--to', original.name)
        self.assertEqual(home.resolve(), original)
        self.assertFalse((home / '.omp/agent/skills/animate').exists())
        target = updated / '.omp/agent/skills/animate/SKILL.md'
        target.write_text('edited')
        self.cli('rollback', *args, '--to', updated.name, status=2)
        self.assertEqual(home.resolve(), original)
        skill = home / '.omp/agent/skills/tdd/SKILL.md'
        skill.write_text('local edit')
        self.assertIn('.omp/agent/skills/tdd/SKILL.md', self.cli('diff', *args, status=1)['drift'])
        self.cli('sync', *args, status=2)
        self.cli('sync', *args, '--repair')
        self.assertEqual((original / skill.relative_to(home)).read_text(), 'local edit')
        self.assertEqual(self.cli('diff', *args)['drift'], [])

    def test_pinned_sync_and_private_audit(self):
        pin = self.cli('diff', 'agy-local', status=1)['candidate']
        self.cli('sync', 'agy-local', '--design', '--expect', pin, status=2)
        self.assertFalse((self.root / 'agy-local').exists())
        self.cli('sync', 'agy-local', '--expect', pin)
        home = self.root / 'agy-local/current'
        config = home / '.gemini/config/mcp_config.json'
        config.write_text(json.dumps({'mcpServers': {
            'jev': {'disabled': True, 'env': {'PRIVATE': 'private-example'}},
            'personal-os': {'command': 'private-example'}}}))
        result = subprocess.run([sys.executable, '-B', CLI, 'doctor', 'agy-local', '--home', home],
                                capture_output=True, text=True, check=True, env={'PATH': str(self.root)})
        self.assertNotIn('private-example', result.stdout + result.stderr)
        audit = json.loads(result.stdout)
        self.assertEqual(audit['mcp'], {'jev': 'disabled', 'personal-os': 'configured', 'codegraph': 'missing'})
        self.assertEqual(audit['skills']['personal-os-workflow'], 'match')
        self.assertIsNone(audit['tools']['agy']['observed'])

    def test_empty_and_malformed_mcp_config(self):
        config = self.root / '.gemini/config/mcp_config.json'
        config.parent.mkdir(parents=True)
        cmd = [sys.executable, '-B', CLI, 'doctor', 'agy-local', '--home', self.root]
        for data, code in [({}, 0), ({'mcpServers': []}, 2),
                           ({'mcpServers': {'jev': 'private-example'}}, 2)]:
            config.write_text(json.dumps(data))
            result = subprocess.run(cmd, capture_output=True, text=True, env={'PATH': str(self.root)})
            self.assertEqual(result.returncode, code)
            self.assertNotIn('private-example', result.stdout + result.stderr)
            if code == 0:
                self.assertEqual(json.loads(result.stdout)['mcp']['jev'], 'missing')

    def test_refuse_redirect_and_unsafe_store(self):
        self.root.chmod(0o755)
        self.cli('sync', 'agy-cloud', status=2)
        self.root.chmod(0o700)
        self.cli('sync', 'agy-cloud')
        home = self.root / 'agy-cloud/current'
        (home / 'foreign').symlink_to(self.root)
        self.cli('sync', 'agy-cloud', '--repair', status=2)
        self.cli('rollback', 'agy-cloud', '--to', '../other', status=2)
        home.unlink()
        home.symlink_to(self.root)
        self.cli('sync', 'agy-cloud', status=2)
        self.assertEqual(os.readlink(home), str(self.root))
