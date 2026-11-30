#!/usr/bin/env python3
"""Only the Haiku that rejects an effort is exempt from the effort floor.

THE DEFECT (D30, cc-332-alignment T7). `persona-model` exempted the whole Haiku
FAMILY from the effort floor, because Haiku 4.5 rejects the effort parameter at
the API — true, and the reason the exemption exists. Claude Haiku 5.5 does not:
it takes `low` to `max` and defaults to `medium` (Anthropic's model table, read
2026-11-30), and the bare alias `haiku` resolves to it (measured on Claude Code
2.1.332, cc-332-alignment T1). So a Haiku 5.5 task with no effort — running at
`medium`, below the floor — passed, and one that declared `high` was FAILED for
declaring something its model "rejects". Both verdicts were wrong.

Under test:

  1 · the exemption is the version, not the family — unit table.
  2 · PROBES: Haiku 5.5 and bare `haiku` owe an effort like any model, and may
      declare one.
  3 · CONTROLS: Haiku 4.5 and older still declare none, and are still failed for
      declaring one — the original reason for the rule is untouched.

    python3 tests/test-haiku-effort.py
"""
import importlib.machinery
import importlib.util
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GATE = ROOT / "scripts" / "validate-plan.py"
LAB = Path(tempfile.mkdtemp(prefix="grillin-haiku."))
fails = 0
spec = importlib.util.spec_from_loader("vp", importlib.machinery.SourceFileLoader("vp", str(GATE)))
VP = importlib.util.module_from_spec(spec)
spec.loader.exec_module(VP)


def chk(label, got, want):
    global fails
    ok = got == want
    print(f"  \033[32mPASS\033[0m  {label}" if ok
          else f"  \033[31mFAIL\033[0m  {label}\n        got {got!r}, want {want!r}")
    if not ok:
        fails += 1


def verdict(model, effort=None):
    p = LAB / "p"
    shutil.rmtree(p, ignore_errors=True)
    (p / "tasks" / "T1").mkdir(parents=True)
    eff = f" · **Effort:** {effort}" if effort else ""
    (p / "tasks" / "T1" / "TASK.md").write_text(
        "# T1 — fixture\n\n**Status:** NOT STARTED\n"
        f"**Owner:** impl\n**Agent:** `impl` · **Model:** `{model}`{eff}\n"
        "**Blocked by:** — · **Blocks:** —\n\n## Why this exists\n\nIt matters.\n\n"
        "## What you own\n`tasks/T1/`\n\n## Steps\n\n1. Do the thing.\n\n"
        "## Done means\n```\ntest -f tasks/T1/OUT.md\n```\n")
    (p / "PLAN.md").write_text("# plan\n\n**Size:** XS\n\n| ID | Task |\n|---|---|\n| T1 | x |\n")
    r = subprocess.run([sys.executable, str(GATE), str(p)], capture_output=True, text=True, timeout=120)
    lines = [l for l in r.stdout.splitlines() if "— persona-model " in l]
    v = ("FAIL" if any(l.startswith("FAIL") for l in lines)
         else "PASS" if any(l.startswith("PASS") for l in lines) else "NONE")
    return v, "\n".join(lines)


print("=== 1 · the exemption is the version, not the family ===")
for m, want in (("claude-haiku-4-5", True), ("claude-3-5-haiku-20241022", True), ("claude-3-haiku", True),
                ("claude-haiku-5-5", False), ("haiku", False), ("claude-sonnet-5", False),
                ("claude-opus-5-5", False)):
    chk(f"effort_unsupported({m!r}) is {want}", VP.effort_unsupported(m), want)

print("\n=== 2 · PROBES — Haiku 5.5 owes an effort like any model ===")
v, line = verdict("claude-haiku-5-5")
chk("Haiku 5.5 with NO effort FAILS — its default, medium, is below the floor", v, "FAIL")
chk("...as an ordinary missing effort", "names no **Effort:**" in line, True)
chk("Haiku 5.5 with `high` PASSES — it takes the parameter", verdict("claude-haiku-5-5", "high")[0], "PASS")
chk("the bare alias `haiku` resolves to Haiku 5.5 and owes one too", verdict("haiku")[0], "FAIL")
chk("...and may declare one", verdict("haiku", "xhigh")[0], "PASS")

print("\n=== 3 · CONTROLS — the Haiku that rejects an effort still declares none ===")
chk("Haiku 4.5 with no effort PASSES — none is owed", verdict("claude-haiku-4-5")[0], "PASS")
v, line = verdict("claude-haiku-4-5", "high")
chk("Haiku 4.5 WITH an effort still FAILS", v, "FAIL")
chk("...saying the model rejects it", "rejects the effort" in line, True)
chk("an older Haiku id is exempt the same way", verdict("claude-3-5-haiku-20241022")[0], "PASS")
chk("a non-Haiku model's floor is unchanged", verdict("claude-sonnet-5", "medium")[0], "FAIL")

print()
shutil.rmtree(LAB, ignore_errors=True)
print(f"\033[31m{fails} failed\033[0m" if fails else "\033[32mall haiku-effort checks passed\033[0m")
sys.exit(1 if fails else 0)
