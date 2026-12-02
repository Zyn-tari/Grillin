#!/usr/bin/env python3
"""A bare model alias no longer passes as agreement with a version.

THE DRIFT (D28, cc-332-alignment T6). `persona-model` requires a task's
**Model:** and its persona file's `model:` to agree, because the runner pins
subagents from the persona file first and two places holding one fact become two
facts. It compared them BY FAMILY, on the stated ground that an alias and an
identifier "are the same choice written two ways". Claude Code 2.1.332 ended
that: the `sonnet` alias is Sonnet 5.5 on Agent Platform and Foundry and Sonnet
4.5 on Bedrock. A persona file saying `sonnet` beside a task saying
`claude-sonnet-5` agrees on no provider at all — and passed.

Under test:

  1 · PROBES   an alias beside a version FAILS, in either direction, with or
               without a context suffix, and the message says why and how to fix it.
  2 · CONTROLS everything that agreed for a reason still agrees — `inherit`, one
               id in both places, two aliases of one family — and a family
               mismatch still fails for the old reason.
  3 · PROBES   (D38) two versions of one family are two models and FAIL; three
               spellings of ONE model (a context suffix, the `claude-` prefix, a
               dated id beside its undated form) still agree; two dates do not.

WHY THE ALIAS PAIR STAYS A FAIL (D38, measured 2026-12-02, Claude Code 2.1.332):
`--model haiku --permission-mode plan` was answered by claude-sonnet-5-5, 2 of 2,
while `--model claude-haiku-5-5` in plan mode stayed on Haiku. An alias moves with
the permission mode, not only the provider.

    python3 tests/test-alias-drift.py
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
LAB = Path(tempfile.mkdtemp(prefix="grillin-alias."))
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


def task(model):
    return ("# T1 — fixture\n\n**Status:** NOT STARTED\n"
            f"**Owner:** impl\n**Agent:** `impl` · **Model:** `{model}` · **Effort:** high\n"
            "**Blocked by:** — · **Blocks:** —\n\n## Why this exists\n\nIt matters.\n\n"
            "## What you own\n`tasks/T1/`\n\n## Steps\n\n1. Do the thing.\n\n"
            "## Done means\n```\ntest -f tasks/T1/OUT.md\n```\n")


def verdict(task_model, persona_model):
    """persona-model's verdict and lines for one task + one persona file."""
    p = LAB / "p"
    shutil.rmtree(p, ignore_errors=True)
    (p / "tasks" / "T1").mkdir(parents=True)
    (p / "tasks" / "T1" / "TASK.md").write_text(task(task_model))
    (p / "PLAN.md").write_text("# plan\n\n**Size:** XS\n\n| ID | Task |\n|---|---|\n| T1 | x |\n")
    (p / "_personas").mkdir()
    (p / "_personas" / "impl.md").write_text(f"---\nmodel: {persona_model}\n---\nYou are impl.\n")
    r = subprocess.run([sys.executable, str(GATE), str(p)], capture_output=True, text=True, timeout=120)
    lines = [l for l in r.stdout.splitlines() if "— persona-model " in l]
    v = ("FAIL" if any(l.startswith("FAIL") for l in lines)
         else "PASS" if any(l.startswith("PASS") for l in lines) else "NONE")
    return v, "\n".join(lines)


print("=== 0 · what counts as a bare alias ===")
for m, want in (("sonnet", True), ("Opus", True), ("opus[1m]", True), ("haiku", True), ("fable", True),
                ("opusplan", True),
                ("claude-sonnet-5", False), ("claude-opus-5-5[1m]", False), ("inherit", False), ("", False)):
    chk(f"is_bare_alias({m!r}) is {want}", VP.is_bare_alias(m), want)

print("\n=== 1 · PROBES — an alias beside a version is refused ===")
v, line = verdict("claude-sonnet-5", "sonnet")
chk("persona `sonnet`, task `claude-sonnet-5`: FAILS", v, "FAIL")
chk("...naming which side is the alias", "'sonnet' is a bare alias" in line, True)
chk("...saying why: it resolves per provider", "per provider" in line, True)
chk("...and how to fix it", "Write the version in both" in line, True)
chk("...and that it moves with the permission mode too (D38)", "per permission mode" in line, True)
v, _ = verdict("sonnet", "claude-sonnet-5")
chk("the reverse — task alias, persona version: FAILS", v, "FAIL")
v, _ = verdict("claude-opus-5", "opus[1m]")
chk("a context suffix does not make an alias a version: FAILS", v, "FAIL")
# T8's N11: `opusplan` passed beside every Opus id, 6 of 6. It names no version
# and runs Sonnet outside plan mode.
v, line = verdict("claude-opus-5-5", "opusplan")
chk("persona `opusplan` beside `claude-opus-5-5`: FAILS", v, "FAIL")
chk("...as an alias, not as a family mismatch", "'opusplan' is a bare alias" in line, True)

print("\n=== 2 · CONTROLS — what agreed for a reason still agrees ===")
chk("`inherit` pins nothing and agrees with anything", verdict("claude-opus-5", "inherit")[0], "PASS")
chk("one versioned id in both places agrees", verdict("claude-opus-5", "claude-opus-5")[0], "PASS")
chk("two aliases of one family agree — they move together", verdict("sonnet", "sonnet")[0], "PASS")
v, line = verdict("claude-opus-5", "haiku")
chk("a family mismatch still FAILS...", v, "FAIL")
chk("...for the old reason, not the alias one", ("contract does not name" in line,
                                                 "bare alias" in line), (True, False))

print("\n=== 3 · D38 — two versions of one family are two models ===")
v, line = verdict("claude-sonnet-5", "claude-sonnet-5-5")
chk("task `claude-sonnet-5`, persona `claude-sonnet-5-5`: FAILS", v, "FAIL")
chk("...saying the persona file's version is what would run",
    "would run on 'claude-sonnet-5-5'" in line, True)
chk("...as two versions, not as a family mismatch or an alias",
    ("two versions" in line, "bare alias" in line, "would run under a model" in line),
    (True, False, False))
chk("a context suffix is not a version: `claude-opus-5-5[1m]` beside `claude-opus-5-5` agrees",
    verdict("claude-opus-5-5", "claude-opus-5-5[1m]")[0], "PASS")
chk("the `claude-` prefix is not a version: `opus-5-5` beside `claude-opus-5-5` agrees",
    verdict("claude-opus-5-5", "opus-5-5")[0], "PASS")
chk("a dated id beside its undated form agrees",
    verdict("claude-sonnet-4-5", "claude-sonnet-4-5-20250929")[0], "PASS")
chk("two different dates are two models: FAILS",
    verdict("claude-sonnet-4-5-20250514", "claude-sonnet-4-5-20250929")[0], "FAIL")

print()
shutil.rmtree(LAB, ignore_errors=True)
if fails:
    print(f"\033[31m{fails} failed\033[0m")
else:
    print("\033[32mall alias-drift checks passed\033[0m")
sys.exit(1 if fails else 0)
