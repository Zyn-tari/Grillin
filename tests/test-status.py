#!/usr/bin/env python3
"""Calibrate the status floor — every task carries a valid **Status:** line.

WHERE THIS CAME FROM. T6 of the qa-open-ends plan (decision D20) gutted every check
in FLOORS, one at a time, in a throwaway copy and ran the whole suite plus every CI
step. `check_layout` was the known gap and got its probe first. The audit then
found a second: with the status half of `check_owner_status` gutted, every harness
and every CI step stayed green. The status line is what an orchestrator reads to
resume after a context loss, and nothing proved the gate still demanded it.

Asserted on the FINDING, not the exit code:

  1 · no **Status:** line                → "has no **Status:** line"
  2 · a status outside the four values   → "is not one of ['BLOCKED', 'DONE', …]"

THE CONTROLS: each of the four valid values passes, and so does a valid value
followed by an em-dash note, which the template allows.

    python3 tests/test-status.py
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GATE = ROOT / "scripts" / "validate-plan.py"
GOOD = ROOT / "examples" / "minimal-passing-plan"
LAB = Path(tempfile.mkdtemp(prefix="grillin-status."))
fails = 0


def chk(label, got, want):
    global fails
    ok = got == want
    print(f"  \033[32mPASS\033[0m  {label}" if ok
          else f"  \033[31mFAIL\033[0m  {label}\n        got {got!r}, want {want!r}")
    if not ok:
        fails += 1


def status_rows(status_line):
    """Copy the clean plan, replace its first task's **Status:** line, return the status rows."""
    p = LAB / "p"
    shutil.rmtree(p, ignore_errors=True)
    shutil.copytree(GOOD, p)
    task = sorted((p / "tasks").glob("*/TASK.md"))[0]
    t = task.read_text()
    assert re.search(r"^\*\*Status:\*\*.*$", t, re.M), "fixture has no Status line to replace"
    task.write_text(re.sub(r"^\*\*Status:\*\*.*$", status_line, t, count=1, flags=re.M))
    r = subprocess.run([sys.executable, str(GATE), str(p)], capture_output=True, text=True)
    rows = []
    for line in r.stdout.splitlines():
        verdict, sep, rest = line.partition(" — ")
        if sep and verdict.isupper() and verdict.isalpha() and rest.split(" ", 1)[0] == "status":
            rows.append((verdict.strip(), rest[len("status"):].strip()))
    return rows


print("=== CONTROLS · the four valid values, and a note after one ===")
for value in ("NOT STARTED", "IN PROGRESS", "BLOCKED", "DONE"):
    chk(f"**Status:** {value} passes", [v for v, _ in status_rows(f"**Status:** {value}")], ["PASS"])
chk("a valid value followed by an em-dash note passes",
    [v for v, _ in status_rows("**Status:** IN PROGRESS — waiting on T2")], ["PASS"])

print("\n=== 1 · no **Status:** line ===")
rows = status_rows("Status unknown.")
chk("a task with no **Status:** line fails status", [v for v, _ in rows], ["FAIL"])
chk("...and says the line is missing", "has no **Status:** line" in (rows[0][1] if rows else ""), True)

print("\n=== 2 · a status outside the four ===")
rows = status_rows("**Status:** FINISHED")
chk("**Status:** FINISHED fails status", [v for v, _ in rows], ["FAIL"])
chk("...naming the value and the four it may be",
    ("'FINISHED'" in (rows[0][1] if rows else ""), "'NOT STARTED'" in (rows[0][1] if rows else "")), (True, True))

print(f"\n{'ALL PASS' if not fails else str(fails) + ' FAILED'}  ({LAB})")
if not fails:
    shutil.rmtree(LAB, ignore_errors=True)
sys.exit(1 if fails else 0)
