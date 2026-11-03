#!/usr/bin/env python3
"""An example you are told to copy must work where you copy it.

THE DEFECT THIS FILE EXISTS FOR (QA sweep 2026-09-22, D19).

`README.md` says: *"`examples/one-task-plan/` — copy it, change two files"*.
Copy it outside the repository and gate it, with nothing changed, and it fails:

    FAIL — references   link target does not resolve: '../../templates/BRIEF.md.template'

The gate was right. The example was not portable. `human-worker-plan` broke the
same way on five links and `minimal-passing-plan` — the CI's own known-good
fixture — on one. Seven links in all, every one of them climbing out of the
example directory with `../`, which resolves inside the repository and nowhere
else. The first thing a newcomer is told to do with these plans is the one thing
that broke them, and the breakage arrived as a failing gate on their own copy.

WHAT IS ASSERTED HERE, and why in three independent ways:

  2 · No link in any example escapes its own directory. Read off the files, not
      the gate: the gate reports a link that fails to RESOLVE, so an escaping
      link whose target happens to exist beside the copy passes it quietly.
  3 · Every example README tells a newcomer to copy gates PASS after being
      copied to a directory outside the tree, with nothing changed.
  4 · Copying changes no verdict and no finding. The strongest form, and the one
      that holds for the examples README does NOT tell you to copy.

The set in 3 is read out of README.md rather than listed here. A list in this
file would be a second place to add an example, and the defect being fixed is
already a disagreement between what README promises and what the files do.

NOT asserted: that the known-bad example has no dangling links. It has four, in
`03-CONTRADICTIONS.md`, pointing at `_RULES.md` and two siblings that were never
written. They are the author's own, they fail identically in place, and they are
4 of the 49 findings README quotes. Section 5 asserts the thing that matters
instead: none of its findings is an artefact of having been copied.

    python3 tests/test-examples-portable.py
    python3 tests/test-examples-portable.py <root>   # a probe's mutated copy
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
GATE = ROOT / "scripts" / "validate-plan.py"
EXAMPLES = ROOT / "examples"
RE_MD_LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
fails = 0


def chk(label, got, want):
    global fails
    if got == want:
        print(f"  \033[32mPASS\033[0m  {label}")
    else:
        fails += 1
        print(f"  \033[31mFAIL\033[0m  {label} — want {want!r}, got {got!r}")


def plan_dirs():
    return sorted(p for p in EXAMPLES.iterdir() if p.is_dir() and (p / "PLAN.md").is_file())


def escaping_links(example):
    """Every markdown link in `example` that resolves outside `example`.

    Returns (file:line, target) pairs. Deliberately blind to whether the target
    exists: a link out of the directory is unkeepable once the directory moves,
    whether or not it happens to land on something today.
    """
    out = []
    base = example.resolve()
    for md in sorted(example.rglob("*.md")):
        for i, line in enumerate(md.read_text(errors="replace").splitlines(), 1):
            for t in RE_MD_LINK.findall(line):
                t = t.split("#")[0].strip()
                if not t or "://" in t or t.startswith("mailto:"):
                    continue
                try:
                    (md.parent / t).resolve().relative_to(base)
                except ValueError:
                    out.append((f"{md.relative_to(example)}:{i}", t))
    return out


def gate(path):
    """(verdict, findings) for a plan. findings are (check, message) pairs.

    The plan's own absolute path appears in most messages and is different for
    every copy, so it is substituted out: section 4 compares what a finding
    SAYS, not where it ran. Substituting the one known prefix rather than
    pattern-matching paths out of the prose — the first attempt did the latter
    and quietly ate the filenames too, which made every message differ and
    reported 49 portability defects that were not there.
    """
    r = subprocess.run([sys.executable, str(GATE), str(path), "--run-gates"],
                       capture_output=True, text=True, timeout=600)
    verdict = "PASS" if r.returncode == 0 else ("FAIL" if r.returncode == 1 else f"rc={r.returncode}")
    roots = sorted({str(path.resolve()), str(path)}, key=len, reverse=True)
    findings = []
    for line in (r.stdout + r.stderr).splitlines():
        m = re.match(r"^FAIL — (\S+)\s+(.*)$", line)
        if m:
            msg = m.group(2)
            for root in roots:
                msg = msg.replace(root, "<plan>")
            findings.append((m.group(1), msg))
    return verdict, findings


def gate_a_copy(example):
    """Gate `example` from a scratch directory outside the tree.

    Each copy gets its OWN empty parent. Copying several examples into one lab
    hides the defect: `../research-first-plan/PLAN.md` resolves against a
    sibling that is only there because the harness put it there, and the link
    reads as portable when it is not. Measured, and it cost a reading.
    """
    lab = Path(tempfile.mkdtemp(prefix="grillin-portable."))
    try:
        dest = lab / example.name
        shutil.copytree(example, dest)
        return gate(dest)
    finally:
        shutil.rmtree(lab, ignore_errors=True)


def readme_examples():
    """The examples README.md points a newcomer at, read out of README.md."""
    text = (ROOT / "README.md").read_text(errors="replace")
    names = set()
    for t in RE_MD_LINK.findall(text):
        m = re.fullmatch(r"examples/([^/)#]+)/?", t.split("#")[0].strip())
        if m and (EXAMPLES / m.group(1) / "PLAN.md").is_file():
            names.add(m.group(1))
    return sorted(names)


print("=== 1 · floors · the inputs below are not empty ===")
# A glob that found nothing would make every check under it pass vacuously,
# which is the failure that makes a harness worse than no harness.
examples = plan_dirs()
chk(f"examples/ holds plans ({len(examples)} found: {', '.join(e.name for e in examples)})",
    len(examples) >= 4, True)
named = readme_examples()
chk(f"README names examples to copy ({len(named)} found: {', '.join(named)})", len(named) >= 3, True)
chk("...and each one is on disk", [n for n in named if not (EXAMPLES / n).is_dir()], [])
chk("the gate this harness measures with exists", GATE.is_file(), True)

print("\n=== 2 · no link in an example climbs out of it ===")
for ex in examples:
    esc = escaping_links(ex)
    chk(f"{ex.name}" + (f" — {esc}" if esc else ""), esc, [])

print("\n=== 3 · an example README says to copy gates clean once copied ===")
for name in named:
    verdict, findings = gate_a_copy(EXAMPLES / name)
    chk(f"{name} copied outside the tree, nothing changed", verdict, "PASS")
    if verdict != "PASS":
        for c, m in findings:
            print(f"          {c}: {m}")

print("\n=== 4 · copying an example changes no verdict and no finding ===")
# Holds for every example, including the ones README does not tell you to copy.
# A new finding that appears only in the copy is a portability defect whatever
# the verdict was to begin with.
for ex in examples:
    here_v, here_f = gate(ex)
    there_v, there_f = gate_a_copy(ex)
    chk(f"{ex.name}: verdict in place == verdict copied ({here_v})", there_v, here_v)
    new = sorted(set(there_f) - set(here_f))
    chk(f"{ex.name}: no finding the copy alone produces ({len(here_f)} in place)",
        len(new), 0)
    for c, m in new[:6]:
        print(f"          + {c}: {m[:120]}")

print("\n=== 5 · the known-bad example still fails, and for its own reasons ===")
# Making the examples portable must not quietly repair the one that is supposed
# to fail: it is half of the pair that tells a working validator from a broken
# one, and CI asserts its FAIL. Its own dangling links are self-relative and
# stay — what must not appear is a finding caused by the copy, which section 4
# already forbids for every example and this names for the one that matters.
bad = [ex for ex in examples if gate(ex)[0] == "FAIL"]
chk(f"at least one example fails in place ({', '.join(b.name for b in bad)})", len(bad) >= 1, True)
for ex in bad:
    _, there_f = gate_a_copy(ex)
    escapers = [(c, m) for c, m in there_f if c == "references" and ".." in m]
    chk(f"{ex.name}: no finding about a link that climbs out of the plan"
        + (f" — {escapers}" if escapers else ""), escapers, [])
    chk(f"{ex.name}: still FAILs once copied", gate_a_copy(ex)[0], "FAIL")

if fails:
    print(f"\n\033[31m{fails} failed\033[0m")
else:
    print("\n\033[32mall examples-portable checks passed\033[0m")
sys.exit(1 if fails else 0)
