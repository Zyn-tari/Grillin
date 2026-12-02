#!/usr/bin/env python3
"""Calibrate check_instrument — the check that had never once fired.

WHERE THIS CAME FROM. An 11-track, 180-task XL program — the first real exercise
of the band — reported that `instrument` printed the identical line on all six of
its plans: "no plan-local instrument is load-bearing in any gate". It had never
fired. The cause was two lines: `plan / ref.lstrip("./")` turned an ABSOLUTE
reference into a relative one and joined it onto the plan root, where it never
resolved; and the check never opened the gate it found, so an instrument invoked
one level down was invisible. Meanwhile that program's own face/F4 gate ran a
plan-local measuring script whose bar F5 later demonstrated three ways past.

THE REASON IT COULD HAPPEN AT ALL is the thing this file fixes. Of the gate's 24
checks, `instrument` was the ONLY one with no mutation probe in CI and no
harness here. Without a probe, "my check works" and "my check has never fired"
produce the same output — a clean PASS — and this repository's own first
standard says so in as many words. The check shipped dead for months and was
found by a stranger's program, not by us.

THE MODEL, which the fix also corrects: the script named IN a done-command is
the GATE, and a gate is not an instrument. Scripts the gate CALLS, that live
inside the plan, are the instruments, and each must be run against a fixture
with a known answer.

    python3 tests/test-instrument-fixture.py
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GATE = ROOT / "scripts" / "validate-plan.py"
LAB = Path(tempfile.mkdtemp(prefix="grillin-instrument."))
fails = 0


def chk(label, got, want):
    global fails
    ok = got == want
    print(f"  \033[32mPASS\033[0m  {label}" if ok
          else f"  \033[31mFAIL\033[0m  {label}\n        got {got!r}, want {want!r}")
    if not ok:
        fails += 1


def build(calibrated: bool, absolute: bool):
    """A plan whose done-command runs a GATE, which calls an INSTRUMENT."""
    plan = LAB / "plan"
    shutil.rmtree(plan, ignore_errors=True)
    shutil.copytree(ROOT / "examples" / "minimal-passing-plan", plan)
    (plan / "tools").mkdir()
    (plan / "fixtures").mkdir()
    (plan / "tools" / "ruler.py").write_text("#!/usr/bin/env python3\nprint('measured')\n")
    (plan / "fixtures" / "known-answer.txt").write_text("measured\n")
    ruler = f"{plan}/tools/ruler.py" if absolute else "tools/ruler.py"
    body = f"#!/usr/bin/env bash\npython3 {ruler}\n"
    if calibrated:
        # Calibration may live in the gate's own body — it does NOT require
        # naming the instrument in a done-command, which would promote it to a
        # gate and exempt it. That escape would make the check unsatisfiable in
        # the only way that matters, so it is asserted here.
        body += f"python3 {ruler} {plan}/fixtures/known-answer.txt\n"
    (plan / "tools" / "gate.sh").write_text(body)
    for f in (plan / "tools").iterdir():
        f.chmod(0o755)
    t2 = plan / "tasks" / "T2" / "TASK.md"
    gate_ref = f"{plan}/tools/gate.sh" if absolute else "tools/gate.sh"
    s = t2.read_text().replace("test -f findings/T2.md", f"bash {gate_ref}")
    t2.write_text(s)
    return plan


def verdict(plan):
    p = subprocess.run([sys.executable, str(GATE), str(plan), "--run-gates"],
                       capture_output=True, text=True)
    for line in (p.stdout + p.stderr).splitlines():
        if line.startswith(("PASS — instrument", "FAIL — instrument")):
            return line.split()[0], line
    return "ABSENT", "the check emitted nothing at all — it did not run"


try:
    # The exact shape that was dead: the gate named by ABSOLUTE path.
    kind, line = verdict(build(calibrated=False, absolute=True))
    chk("probe · absolute gate ref, uncalibrated instrument -> FAIL", kind, "FAIL")
    chk("probe · and it names the instrument, not the gate", "ruler.py" in line, True)

    kind, _ = verdict(build(calibrated=False, absolute=False))
    chk("probe · relative gate ref, uncalibrated instrument -> FAIL", kind, "FAIL")

    # The control. A check that fails everything is as useless as one that
    # passes everything, and this is the half that was never in doubt.
    kind, line = verdict(build(calibrated=True, absolute=True))
    chk("control · calibrated inside the gate body -> PASS", kind, "PASS")
    chk("control · and it says it actually found one", "1 instrument" in line, True)

    kind, _ = verdict(build(calibrated=True, absolute=False))
    chk("control · same, relative ref -> PASS", kind, "PASS")

    # The regression that started all this: a plan with no instrument at all
    # must still say so, rather than the check going silent.
    plain = LAB / "plain"
    shutil.rmtree(plain, ignore_errors=True)
    shutil.copytree(ROOT / "examples" / "minimal-passing-plan", plain)
    kind, line = verdict(plain)
    chk("control · a plan with no instrument passes, and says which", kind, "PASS")
    chk("control · ...with the no-instrument wording, not silence",
        "no plan-local instrument" in line, True)

    # ── 2 · A PYTHON GATE CALLS ITS HELPER BY IMPORTING IT (2026-12-02) ──────
    # A real operator's six gates all did `from common import ...`, and the
    # check said no instrument existed: it only knew a helper by its filename.
    def pyplan(name, files, done="python3 checks/gate.py"):
        """minimal-passing-plan, with T2 graded by `done` and these files."""
        plan = LAB / name
        shutil.rmtree(plan, ignore_errors=True)
        shutil.copytree(ROOT / "examples" / "minimal-passing-plan", plan)
        for rel, body in files.items():
            (plan / rel).parent.mkdir(parents=True, exist_ok=True)
            (plan / rel).write_text(body)
        t2 = plan / "tasks" / "T2" / "TASK.md"
        t2.write_text(t2.read_text().replace("test -f findings/T2.md", done))
        return plan

    HELPER = "def expected():\n    return 'measured'\n"
    GATE_IMPORTS = "import sys\nfrom common import expected\nsys.exit(1)\n"

    kind, line = verdict(pyplan("imp", {"checks/common.py": HELPER, "checks/gate.py": GATE_IMPORTS}))
    chk("probe · a gate that IMPORTS an uncalibrated helper -> FAIL", kind, "FAIL")
    chk("probe · ...naming the helper, not the gate", "common.py" in line and "gate.py runs it" in line, True)

    kind, line = verdict(pyplan("syspath", {
        "lib/ruler.py": HELPER,
        "checks/gate.py": "import sys\nsys.path.insert(0, 'lib')\nimport ruler\nsys.exit(1)\n"}))
    chk("probe · a helper reached through a literal sys.path.insert -> FAIL", (kind, "ruler.py" in line), ("FAIL", True))

    kind, line = verdict(pyplan("pkg", {
        "checks/__init__.py": "", "checks/common.py": HELPER,
        "checks/gate.py": "import sys\nsys.path.insert(0, '.')\nfrom checks.common import expected\nsys.exit(1)\n"}))
    chk("probe · `from checks.common import ...` (package form) -> FAIL", (kind, "common.py" in line), ("FAIL", True))

    kind, line = verdict(pyplan("fromname", {
        "checks/__init__.py": "", "checks/common.py": HELPER,
        "checks/gate.py": "import sys\nsys.path.insert(0, '.')\nfrom checks import common\nsys.exit(1)\n"}))
    chk("probe · `from checks import common` (the module is the imported NAME) -> FAIL",
        (kind, "common.py" in line), ("FAIL", True))

    kind, line = verdict(pyplan("initcode", {
        "checks/__init__.py": "ROWS = [1, 2, 3]\n", "checks/common.py": HELPER,
        "checks/gate.py": "import sys\nsys.path.insert(0, '.')\nfrom checks import common\nsys.exit(1)\n"}))
    chk("probe · a package __init__.py that HAS code is still an instrument",
        (kind, "__init__.py" in line), ("FAIL", True))

    kind, line = verdict(pyplan("deep", {
        "checks/common.py": "from _data import ROWS\n", "checks/_data.py": "ROWS = []\n",
        "checks/gate.py": GATE_IMPORTS}))
    chk("probe · a helper's own import is followed one level further", "_data.py" in line, True)

    kind, line = verdict(pyplan("cal", {
        "checks/common.py": HELPER, "checks/gate.py": GATE_IMPORTS,
        "checks/test_common.py": "import sys\nfrom common import expected\n"
                                 "# known answer\nsys.exit(0 if expected() == 'measured' else 1)\n"},
        done="python3 checks/test_common.py && python3 checks/gate.py"))
    chk("control · an imported helper calibrated by a known-answer test that IMPORTS it -> PASS", kind, "PASS")
    chk("control · ...and it says it found one", "1 instrument" in line, True)

    kind, line = verdict(pyplan("stdlib", {
        "checks/gate.py": "import sys, json, pathlib\nfrom os import path\nsys.exit(1)\n"}))
    chk("control · a gate importing only the standard library has no instrument",
        (kind, "no plan-local instrument" in line), ("PASS", True))

    outside = LAB / "outside-lib"
    outside.mkdir(exist_ok=True)
    (outside / "far.py").write_text(HELPER)
    kind, line = verdict(pyplan("outside", {
        "checks/gate.py": f"import sys\nsys.path.insert(0, {str(outside)!r})\nimport far\nsys.exit(1)\n"}))
    chk("control · a module outside the plan is not a plan-local instrument",
        (kind, "no plan-local instrument" in line), ("PASS", True))

    kind, line = verdict(pyplan("broken", {"checks/common.py": HELPER,
                                           "checks/gate.py": "from common import (\n"}))
    chk("control · a gate that does not parse still gets a verdict, not a crash", kind in ("PASS", "FAIL"), True)

    # ── 3 · NOTHING CERTIFIES ITSELF, AND A MENTION IS NOT A RUN (2026-12-02) ─
    SELF_DOC = ('"""Self-test against a known fixture: python3 checks/common.py --self-test"""\n'
                + HELPER)
    kind, line = verdict(pyplan("selfcert", {"checks/common.py": SELF_DOC, "checks/gate.py": GATE_IMPORTS}))
    chk("probe · a helper whose OWN docstring describes its self-test, which nothing runs -> FAIL",
        (kind, "common.py" in line), ("FAIL", True))

    kind, _ = verdict(pyplan("usesword", {
        "checks/common.py": HELPER,
        "checks/gate.py": "import sys\nfrom common import expected\n"
                          "print('capturing the fixture site')\nsys.exit(1)\n"}))
    chk("probe · a gate that imports the helper and says 'fixture' on ANOTHER line -> FAIL", kind, "FAIL")

    kind, _ = verdict(pyplan("shellword", {
        "tools/ruler.py": HELPER,
        "checks/gate.sh": "#!/usr/bin/env bash\npython3 tools/ruler.py\n# compared with a known answer\nexit 1\n"},
        done="bash checks/gate.sh"))
    chk("probe · a gate that runs the ruler on one line and says 'known' on another -> FAIL", kind, "FAIL")

    kind, _ = verdict(pyplan("unknown", {
        "tools/ruler.py": HELPER,
        "checks/gate.sh": "#!/usr/bin/env bash\npython3 tools/ruler.py --mode unknown\nexit 1\n"},
        done="bash checks/gate.sh"))
    chk("probe · 'unknown' is not the word 'known' -> FAIL", kind, "FAIL")

    kind, line = verdict(pyplan("continued", {
        "tools/ruler.py": HELPER, "fixtures/known.txt": "measured\n",
        "checks/gate.sh": "#!/usr/bin/env bash\npython3 tools/ruler.py \\\n  fixtures/known.txt\nexit 1\n"},
        done="bash checks/gate.sh"))
    chk("control · a calibration split over a backslash continuation still counts -> PASS",
        (kind, "1 instrument" in line), ("PASS", True))

    kind, line = verdict(pyplan("importline", {
        "checks/common.py": HELPER,
        "checks/gate.py": "import sys\nfrom common import expected  # checked against a known answer below\n"
                          "sys.exit(0 if expected() == 'measured' else 1)\n"}))
    chk("control · the calibration keyword on the import line itself counts -> PASS", kind, "PASS")
finally:
    shutil.rmtree(LAB, ignore_errors=True)

print()
print(f"\033[31m{fails} failed\033[0m" if fails
      else "\033[32mall instrument-fixture tests passed\033[0m")
sys.exit(1 if fails else 0)
