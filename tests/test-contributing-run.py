#!/usr/bin/env python3
"""Calibrate check-drift's harness rule — CONTRIBUTING's local run names every harness.

WHERE THIS CAME FROM. CONTRIBUTING.md told a contributor to run 7 of the 15
harnesses in tests/ (QA sweep 2026-09-22, decision D23). Someone who followed it
verbatim believed they had verified locally while eight files never ran, and CI —
which ran all fifteen — never disagreed with them. The list had drifted once, so
check-drift.py now refuses it, both ways.

Each case runs check-drift.py on a throwaway copy of the repository:

  1 · a harness on disk the local run does not name   → DRIFT, naming it
  2 · a name in the local run with no file behind it   → DRIFT, naming it
  3 · a harness named only in PROSE, not in the block   → DRIFT — prose is not a run
  4 · the block itself gone                            → DRIFT

THE CONTROL: the real repository, unchanged, passes.

    python3 tests/test-contributing-run.py
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAB = Path(tempfile.mkdtemp(prefix="grillin-contrib."))
fails = 0


def chk(label, got, want):
    global fails
    ok = got == want
    print(f"  \033[32mPASS\033[0m  {label}" if ok
          else f"  \033[31mFAIL\033[0m  {label}\n        got {got!r}, want {want!r}")
    if not ok:
        fails += 1


def drift(edit=None, extra_test=None):
    """(exit code, output) of check-drift.py on a copy, after `edit(contributing_text)`."""
    r = LAB / "repo"
    shutil.rmtree(r, ignore_errors=True)
    shutil.copytree(ROOT, r, ignore=shutil.ignore_patterns(".git"))
    c = r / "CONTRIBUTING.md"
    if edit:
        c.write_text(edit(c.read_text()))
    if extra_test:
        (r / "tests" / extra_test).write_text("#!/usr/bin/env python3\n")
    p = subprocess.run([sys.executable, str(r / "scripts" / "check-drift.py")],
                       capture_output=True, text=True, cwd=r)
    return p.returncode, p.stdout + p.stderr


print("=== CONTROL · the repository as it is ===")
rc, out = drift()
chk("check-drift passes on the real CONTRIBUTING", rc, 0)

print("\n=== 1 · a harness the local run does not name ===")
rc, out = drift(extra_test="test-brand-new.py")
chk("a new harness nobody listed is drift", rc, 1)
chk("...and the message names it", "tests/test-brand-new.py is not in CONTRIBUTING.md's local run" in out, True)

print("\n=== 2 · a name with no file behind it ===")
rc, out = drift(edit=lambda t: t.replace("python3 tests/test-layout.py",
                                         "python3 tests/test-layout.py\npython3 tests/test-gone.py", 1))
chk("a listed harness that does not exist is drift", rc, 1)
chk("...and the message names it", "names tests/test-gone.py, which does not exist" in out, True)

print("\n=== 3 · named only in prose ===")
rc, out = drift(edit=lambda t: t.replace("python3 tests/test-layout.py\n", "", 1)
                + "\nSee also tests/test-layout.py.\n")
chk("a harness mentioned in prose but not in the run block is drift", rc, 1)
chk("...naming it", "tests/test-layout.py is not in CONTRIBUTING.md's local run" in out, True)

print("\n=== 4 · the block itself gone ===")
rc, out = drift(edit=lambda t: t.replace("Run before you open anything:", "Run things:", 1))
chk("a CONTRIBUTING with no local-run block is drift", rc, 1)
chk("...saying so", "has no ```bash block" in out, True)

print(f"\n{'ALL PASS' if not fails else str(fails) + ' FAILED'}  ({LAB})")
if not fails:
    shutil.rmtree(LAB, ignore_errors=True)
sys.exit(1 if fails else 0)
