"""Build (never dispatch) one bounded native OMP Task batch from a reviewed plan."""
import argparse
import json
from pathlib import PurePosixPath, Path
import re
import sys

MODEL = re.compile(r"[A-Za-z0-9._-]+/[A-Za-z0-9._/-]+(?:@[A-Za-z0-9._-]+)?:(?:minimal|low|medium|high|xhigh|ultra|max|persistent)\Z")
NAME = re.compile(r"[A-Za-z][A-Za-z0-9]{0,31}\Z")

def string(value, label):
    if not isinstance(value, str) or not value.strip() or len(value) > 16000:
        raise ValueError(f"{label}: expected nonempty bounded text")
    return value.strip()

def path(value):
    value = string(value, "write path")
    if any(c in value for c in '\\:*?[]\0\n\r') or any(p in {"", ".", ".."} for p in value.split("/")):
        raise ValueError("write paths must be explicit repository-relative files")
    if any(p.casefold() in {".git", ".omp", ".agents", ".codex", ".env"} or p.casefold().startswith(".env.") for p in value.split("/")):
        raise ValueError("runtime/state paths are not eligible")
    return str(PurePosixPath(value))

def build(plan, worker_model, max_workers):
    if not isinstance(worker_model, str) or not MODEL.fullmatch(worker_model):
        raise ValueError("expected exact worker provider/model:effort")
    if type(max_workers) is not int or not 1 <= max_workers <= 8:
        raise ValueError("worker cap must be 1..8")
    if not isinstance(plan, dict) or set(plan) != {"context", "tasks"}:
        raise ValueError("plan must contain context and tasks only")
    context = string(plan["context"], "context")
    tasks = plan["tasks"]
    if not isinstance(tasks, list) or not 1 <= len(tasks) <= max_workers:
        raise ValueError("task count exceeds approved cap or is empty")
    names, paths, output = set(), set(), []
    for item in tasks:
        if not isinstance(item, dict) or set(item) != {"name", "writes", "change", "acceptance", "solutionSpace"}:
            raise ValueError("every task must provide name, writes, change, acceptance, solutionSpace")
        name = string(item["name"], "name")
        if not NAME.fullmatch(name) or name.casefold() in names:
            raise ValueError("invalid or duplicate task name")
        names.add(name.casefold())
        if not isinstance(item["writes"], list) or not item["writes"]:
            raise ValueError("empty write scope: keep investigative work out of this writer batch")
        writes = [path(v) for v in item["writes"]]
        for p in writes:
            folded = p.casefold()
            if any(folded == prev or folded.startswith(prev+"/") or prev.startswith(folded+"/") for prev in paths):
                raise ValueError(f"overlapping write scope: {p}")
            paths.add(folded)
        change = string(item["change"], "change")
        acceptance = string(item["acceptance"], "acceptance")
        output.append({"name": name, "model": worker_model, "isolated": True,
          "task": "# Target: write only these paths\n" + "\n".join("- "+p for p in writes) +
          "\n# Change\n"+change+"\n# Acceptance\n"+acceptance+
          "\nReturn concise diff paths, checks/results and blockers. No nested delegation, shared edits, push, deployment or full-suite runs.",
          "solutionSpace": string(item["solutionSpace"], "solutionSpace")})
    return {"context": context, "tasks": output, "wake": "all"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--worker-model", required=True)
    parser.add_argument("--max-workers", type=int, required=True)
    args = parser.parse_args()
    try:
        if args.plan.stat().st_size > 256000:
            raise ValueError("plan too large")
        print(json.dumps(build(json.loads(args.plan.read_text(encoding="utf-8")), args.worker_model, args.max_workers), indent=2, ensure_ascii=False))
    except (ValueError, OSError) as exc:
        print(f"plan refused: {exc}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
