#!/usr/bin/env python3
"""Calibrate check_layout — every task in its own tasks/<ID>/ folder.

WHERE THIS CAME FROM. `check_layout` is one of the FLOORS a config cannot turn off,
and until this file it was the one check with no probe anywhere: `grep -rln
check_layout scripts/ tests/ .github/` found only the gate itself. Gutted in a
throwaway copy, the whole suite and check-drift.py stayed green (QA sweep
2026-09-22, decision D20). The control that made that credible: gutting
`check_done_is_command` the same way WAS caught, because check-drift.py saw the
known-bad plan's finding count fall. So the suite catches this class in general,
and missed this one.

What the check is for, and so what this asserts — on the FINDING, not the exit
code, because a plan with three layout faults and a plan with one other fault
exit the same:

  1 · no locatable tasks at all            → "no tasks/<ID>/TASK.md found"
  2 · a TASK.md outside tasks/<ID>/        → "TASK.md outside tasks/<ID>/", naming it
  3 · a task-shaped file at the plan root  → "task-shaped file loose at the plan root"

THE CONTROLS: a clean plan reports `PASS — layout`, and files that merely look like
tasks to a careless regex (`TODO.md`, `Testing.md`, `README.md`) are not flagged.

    python3 tests/test-layout.py
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GATE = ROOT / "scripts" / "validate-plan.py"
GOOD = ROOT / "examples" / "minimal-passing-plan"
LAB = Path(tempfile.mkdtemp(prefix="grillin-layout."))
fails = 0


def chk(label, got, want):
    global fails
    ok = got == want
    print(f"  \033[32mPASS\033[0m  {label}" if ok
          else f"  \033[31mFAIL\033[0m  {label}\n        got {got!r}, want {want!r}")
    if not ok:
        fails += 1


def rows_for(check, plan, *extra):
    """The gate's rows for one check: [(verdict, message-with-location)]."""
    r = subprocess.run([sys.executable, str(GATE), str(plan), *extra],
                       capture_output=True, text=True)
    rows = []
    for line in r.stdout.splitlines():
        verdict, sep, rest = line.partition(" — ")
        # A ROW starts with its verdict word; a wrapped continuation line ("this
        # plan has no tasks at all — layout owns that failure") does not.
        if sep and verdict.isupper() and verdict.isalpha() and rest.split(" ", 1)[0] == check:
            rows.append((verdict.strip(), rest[len(check):].strip()))
    return rows


def layout_rows(plan, *extra):
    return rows_for("layout", plan, *extra)


def fresh(name):
    p = LAB / name
    shutil.rmtree(p, ignore_errors=True)
    shutil.copytree(GOOD, p)
    return p


print("=== CONTROL · a clean plan ===")
rows = layout_rows(fresh("clean"))
chk("a clean plan reports layout PASS", [v for v, _ in rows], ["PASS"])
chk("...counting its tasks, each in its own folder", "each in its own folder" in (rows[0][1] if rows else ""), True)

print("\n=== 1 · no locatable tasks ===")
p = LAB / "empty"
shutil.rmtree(p, ignore_errors=True)
p.mkdir()
(p / "PLAN.md").write_text((GOOD / "PLAN.md").read_text())
rows = layout_rows(p)
chk("a plan with no tasks/<ID>/TASK.md fails layout", [v for v, _ in rows], ["FAIL"])
chk("...and says no task can be found", "no tasks/<ID>/TASK.md found" in (rows[0][1] if rows else ""), True)

print("\n=== 2 · a TASK.md outside its own folder ===")
p = fresh("loose")
(p / "notes").mkdir()
(p / "notes" / "TASK.md").write_text("# a task in the wrong place\n")
(p / "tasks" / "TASK.md").write_text("# a task with no folder of its own\n")
rows = layout_rows(p)
loose = [m for v, m in rows if v == "FAIL" and "TASK.md outside tasks/<ID>/" in m]
chk("each TASK.md outside tasks/<ID>/ is its own finding", len(loose), 2)
chk("...naming notes/TASK.md", any("notes/TASK.md" in m for m in loose), True)
chk("...and tasks/TASK.md, which has no folder of its own",
    any(m.rstrip().endswith("tasks/TASK.md") for m in loose), True)
chk("...and the plan no longer reports layout PASS", "PASS" in [v for v, _ in rows], False)

print("\n=== 3 · task-shaped files at the plan root ===")
p = fresh("stray")
(p / "T9-notes.md").write_text("# T9 — born mid-run, never given a folder\n")
(p / "task-extra.md").write_text("# an extra task\n")
for decoy in ("TODO.md", "Testing.md", "README-extra.md"):
    (p / decoy).write_text("# not a task\n")
rows = layout_rows(p)
stray = [m for v, m in rows if v == "FAIL" and "task-shaped file loose at the plan root" in m]
chk("each task-shaped root file is its own finding", len(stray), 2)
chk("...naming T9-notes.md and task-extra.md",
    (any("T9-notes.md" in m for m in stray), any("task-extra.md" in m for m in stray)), (True, True))
chk("SILENT CONTROL: TODO.md, Testing.md and README-extra.md are not flagged",
    any(d in m for m in stray for d in ("TODO.md", "Testing.md", "README-extra.md")), False)

print("\n=== 4 · `require_layout` is read, and the floor still holds ===")
# qa-open-ends T8, defect 10: the one FLOORS key no code consulted. The check ran
# whatever the key said, so the key meant nothing. Now it is read the way the
# other fourteen are — and a config that turns it off is refused by
# config-integrity, so loosening it is still not a config edit.
p = fresh("key")
(p / "notes").mkdir()
(p / "notes" / "TASK.md").write_text("# a task in the wrong place\n")
off, on = LAB / "off.json", LAB / "on.json"
off.write_text('{"require_layout": false}\n')
on.write_text('{"require_layout": true}\n')
rows = layout_rows(p, "--config", str(off))
chk("with require_layout false the layout check does not run — it SKIPs (its key is read)",
    [v for v, _ in rows], ["SKIP"])
chk("...and the SKIP names the switch, not 'a defect in the gate'",
    ("require_layout" in (rows[0][1] if rows else ""), "defect" in (rows[0][1] if rows else "")),
    (True, False))
chk("...and config-integrity refuses that config, naming the key",
    any(v == "FAIL" and "require_layout" in m for v, m in rows_for("config-integrity", p, "--config", str(off))),
    True)
chk("SILENT CONTROL: with require_layout true the same plan still fails layout",
    [v for v, _ in layout_rows(p, "--config", str(on))], ["FAIL"])

print(f"\n{'ALL PASS' if not fails else str(fails) + ' FAILED'}  ({LAB})")
if not fails:
    shutil.rmtree(LAB, ignore_errors=True)
sys.exit(1 if fails else 0)
