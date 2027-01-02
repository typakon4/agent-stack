import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(sys.platform.startswith('linux'), 'Linux clients')
class Profiles(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.profile = self.home / '.omp/agent'
        self.profile.mkdir(parents=True)
        self.skills = self.profile / 'skills'

    def cli(self, action, *options, status=0):
        cmd = [sys.executable, '-B', ROOT / 'installers/profile.py', action, 'omp-local',
               '--home', self.home, *options]
        run = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(run.returncode, status, run.stderr)
        if not status:
            return json.loads(run.stdout)

    def test_delivery_is_opt_in_and_reversible(self):
        target = self.profile / 'rules/agent-stack-delivery.md'
        initial = self.cli('preview')
        self.cli('apply', '--delivery', '--expect', initial['pin'], status=2)
        plan = self.cli('preview', '--delivery')
        tx = self.cli('apply', '--delivery', '--expect', plan['pin'])
        self.assertIn('alwaysApply: true', target.read_text())
        self.assertIn(target.name, self.cli('preview')['matched'])
        self.cli('rollback', '--id', tx['id'])
        self.assertFalse(target.exists())
        target.write_text('operator override')
        self.assertIn(target.name, self.cli('preview', '--delivery')['preserve'])

    def test_personal_overrides_and_rollback(self):
        for path in ('config.yml', 'mcp.json', 'extensions/rtk.ts', 'skills/tdd/SKILL.md'):
            dest = self.profile / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text('private custom settings')
        shared = self.home / '.agents/skills/personal-os-workflow'
        shared.mkdir(parents=True)
        (shared / 'SKILL.md').write_text('shared custom skill')
        preview = self.cli('preview')
        self.assertFalse((self.skills / 'stack-delivery').exists())
        self.assertIn('tdd', preview['preserve'])
        self.cli('apply', '--expect', preview['pin'], '--design', status=2)
        first = self.cli('apply', '--expect', preview['pin'])
        self.assertFalse((self.skills / 'personal-os-workflow').exists())
        self.assertTrue((self.skills / 'stack-delivery/SKILL.md').is_file())
        self.assertEqual(self.cli('preview')['change'], [])
        design = self.cli('preview', '--design')
        second = self.cli('apply', '--design', '--expect', design['pin'])
        self.assertTrue((self.skills / 'animate/SKILL.md').is_file())
        self.cli('rollback', '--id', first['id'], status=2)
        self.cli('rollback', '--id', second['id'])
        self.assertFalse((self.skills / 'animate').exists())
        self.cli('rollback', '--id', first['id'])
        self.assertEqual([x.name for x in self.skills.iterdir()], ['tdd'])
        for path in ('config.yml', 'mcp.json', 'extensions/rtk.ts', 'skills/tdd/SKILL.md'):
            self.assertEqual((self.profile / path).read_text(), 'private custom settings')

    def test_edited_or_redirected_skills_are_not_removed(self):
        preview = self.cli('preview')
        transaction = self.cli('apply', '--expect', preview['pin'])
        target = self.skills / 'tdd/SKILL.md'
        target.write_text('local edit')
        self.cli('rollback', '--id', transaction['id'], status=2)
        self.assertEqual(target.read_text(), 'local edit')
        self.assertIn('tdd', self.cli('preview')['preserve'])
        target.unlink()
        target.symlink_to(self.home)
        self.cli('rollback', '--id', transaction['id'], status=2)
        self.assertTrue(target.is_symlink())

    def test_interrupted_promotion_can_be_reversed(self):
        plan = self.cli('preview')
        token = self.cli('apply', '--expect', plan['pin'])['id']
        transaction = self.profile / '.agent-stack-history' / token
        (transaction / 'complete').unlink()
        (self.skills / 'tdd').rename(transaction / 'new/tdd')
        self.cli('preview', status=2)
        self.cli('rollback', '--id', token)
        self.assertEqual(list(self.skills.iterdir()), [])
        self.assertEqual(self.cli('preview')['change'], plan['change'])

    def test_redirected_parent(self):
        self.skills.symlink_to(self.home)
        self.cli('preview', status=2)
        self.assertFalse((self.home / 'code-review').exists())
