"""Offline behavior checks for the native Task payload compiler and selected installation."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "runtimes/omp/skills/economy-swarm"
SPEC = importlib.util.spec_from_file_location("economy_plan", SKILL / "plan.py")
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)

class EconomySwarm(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((SKILL / "example.json").read_text())
        self.model = "example/worker:medium"

    def test_exact_route_and_shared_context(self):
        result = mod.build(self.plan, self.model, 2)
        self.assertEqual(result["context"], self.plan["context"])
        self.assertEqual(result["wake"], "all")
        self.assertEqual(len(result["tasks"]), 2)
        for task, source in zip(result["tasks"], self.plan["tasks"]):
            self.assertEqual(task["model"], self.model)
            self.assertTrue(task["isolated"])
            self.assertIn(source["writes"][0], task["task"])
            self.assertNotIn(self.plan["context"], task["task"])
            self.assertNotIn("agent", task)

    def test_overlap_casefold_parent_and_duplicate(self):
        for other in ("src/one.py", "SRC/ONE.PY", "src", "src/one.py/child"):
            with self.subTest(other=other):
                plan = copy.deepcopy(self.plan)
                plan["tasks"][1]["writes"] = [other]
                with self.assertRaises(ValueError):
                    mod.build(plan, self.model, 2)

    def test_no_scope_and_unsafe_paths(self):
        for writes in ([], ["../secret"], ["/root"], ["src\\file"], ["src/*.py"], [".omp/config.yml"], ["sub/.env"]):
            with self.subTest(writes=writes):
                plan = copy.deepcopy(self.plan)
                plan["tasks"][0]["writes"] = writes
                with self.assertRaises(ValueError):
                    mod.build(plan, self.model, 2)

    def test_limit_no_implicit_model(self):
        for model in ("auto", "@smol", "example/*:medium", "example/worker", "example/worker:high,other"):
            with self.subTest(model=model), self.assertRaises(ValueError):
                mod.build(self.plan, model, 2)
        for cap in (0, 1, 9, True):
            with self.subTest(cap=cap), self.assertRaises(ValueError):
                mod.build(self.plan, self.model, cap)

    def test_unexpected_fields_and_duplicate_name(self):
        plan = copy.deepcopy(self.plan)
        plan["tasks"][0]["model"] = "unapproved/model:medium"
        with self.assertRaises(ValueError):
            mod.build(plan, self.model, 2)
        plan = copy.deepcopy(self.plan)
        plan["tasks"][1]["name"] = plan["tasks"][0]["name"]
        with self.assertRaises(ValueError):
            mod.build(plan, self.model, 2)

    @unittest.skipUnless(sys.platform.startswith('linux'), 'Linux launcher')
    def test_launcher_refuses_parent_or_dirty_checkout_before_omp(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / 'trial'
            subprocess.run(['git', 'init', '-q', str(repo)], check=True)
            (repo / 'unreviewed').write_text('local-only')
            for path, error in ((tmp, 'checkout root'), (repo, 'clean checkout')):
                result = subprocess.run([sys.executable, '-B', ROOT / 'installers/swarm.py',
                                         '--repo', str(path)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertIn(error, result.stderr)

    def test_cli_and_install(self):
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d)
            install = [sys.executable, "-B", str(ROOT/"installers/install.py"), "omp", "--component", "economy-swarm", "--destination", d, "--no-clobber"]
            preview = subprocess.run(install+["--dry-run"], capture_output=True, text=True)
            self.assertEqual(preview.returncode, 0, preview.stderr)
            self.assertEqual(list(dest.iterdir()), [])
            applied = subprocess.run(install+["--apply"], capture_output=True, text=True)
            self.assertEqual(applied.returncode, 0, applied.stderr)
            local = dest / "skills/economy-swarm"
            self.assertEqual((local/"SKILL.md").read_bytes(), (SKILL/"SKILL.md").read_bytes())
            cmd = [sys.executable,"-B",str(local/"plan.py"),str(local/"example.json"),"--worker-model",self.model,"--max-workers","2"]
            proc = subprocess.run(cmd, capture_output=True,text=True)
            self.assertEqual(proc.returncode,0,proc.stderr)
            self.assertEqual(json.loads(proc.stdout),mod.build(self.plan,self.model,2))
            proc = subprocess.run(cmd[:-1]+["1"], capture_output=True,text=True)
            self.assertEqual(proc.returncode,2)
            self.assertFalse(proc.stdout)

if __name__ == "__main__":
    unittest.main()
