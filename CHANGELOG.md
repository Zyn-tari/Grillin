# Changelog

## Unreleased — an instrument cannot certify itself, and a mention is not a run · 2026-12-02

`instrument` counted a helper as calibrated when any text naming it also held a calibration word, and that included
the helper's OWN text: a docstring reading "Self-test against a known fixture: python3 checks/common.py --self-test"
passed it as proven though nothing ran it (measured on `49ea439`: docstring present PASS, removed FAIL). The word could
also sit anywhere in a file, so a gate that imported the helper to use it and printed "fixture" vouched for it, and
`known` matched inside `unknown`. Now an instrument's own text never counts; a filename reference needs the word on the
same logical line (`python3 tools/ruler.py fixtures/known.txt`, backslash continuations joined); an import needs the
word on its line or a file whose name says it is a test (`test_common.py`); the words match as words. On a copy of a
real operator's plan with its self-test removed from the done-commands, the gate went from "1 instrument, proven" to
FAIL. `tests/test-instrument-fixture.py` §3 (6 probes and controls).

## Unreleased — a helper a Python gate imports is an instrument · 2026-12-02

`instrument` found a gate's helpers only as literal filenames in the gate's text, so `from common import fixture`
named nothing and the helper was never held to a known answer. A real operator's plan had six gates, every one
importing `checks/common.py`, and the gate printed "no plan-local instrument is load-bearing". Measured on two plans
identical but for the call: named as a file, the helper FAILED as uncalibrated; imported, it PASSED as absent. Python
imports are now followed (`ast`, no new dependency) to a plan-local module — beside the gate, at the plan root, or under
a literal `sys.path.insert`/`append` — including package forms, one level of helper-imports-helper, and a non-empty
`__init__.py`; the standard library, installed packages, modules outside the plan and empty package markers are not
instruments. A known-answer test may calibrate a helper by importing it. `tests/test-instrument-fixture.py` §2
(10 probes and controls); mutants each killed by their own check.

## Unreleased — two versions of one model family are two models · 2026-12-02

`persona-model` passed a task saying `claude-sonnet-5` beside a persona file saying `claude-sonnet-5-5`, because it
compared them by family. The runner pins subagents from the persona file first, so the task ran on a model its own
contract does not name. Two versioned ids now agree only when they name one model: a context suffix (`[1m]`), the
`claude-` prefix and a dated id beside its undated form fold together, and two different dates do not — the same rule
as Smokin's `_same_model`. The alias-beside-a-version FAIL (D28) stays, and its message now says why with a
measurement: on Claude Code 2.1.332 `--model haiku --permission-mode plan` was answered by `claude-sonnet-5-5`, 2 of 2,
while `--model claude-haiku-5-5` in plan mode stayed on Haiku (cc-332-alignment D38). Softening that FAIL to a note
had been proposed; the measurement is why it was not. `tests/test-alias-drift.py` §3 (7 checks).

## Unreleased — a field in a sentence is not a field · 2026-12-01

Eleven field patterns (`Branch`, `Kind`, `Worktree`, `Model`, `Effort`, `Agent`/`Persona`, `Blocked by`, `Blocks`,
`Timebox`, `Reversible`, `Rollback`) matched **anywhere** in TASK.md. A Steps sentence mentioning `**Branch:**`
declared a branch named after the rest of the sentence, and `integration` failed a valid plan (found running
cc-332-alignment, where a plan step had to be reworded to get past the gate). They now match only where a header puts
a field — at the start of a line, or after the ` · ` that joins fields on one line — and `[ \t]*` replaces `\s*`
after the name, so an empty field no longer takes the next line as its value. Every shipped example, template and
plan contract was scanned first: no real field sits anywhere else. `tests/test-integration-and-placeholders.py` §6
(5 behaviour checks) and §6b (one check per pattern); 22 mutants, each killed by its own check.

## Unreleased — a switched-off check does not say PASS · 2026-12-01

`owner` and `status` printed `PASS — every task names an owner` / `…a valid status line` with `require_owner` /
`require_status` off and nothing checked. `config-integrity` still failed the run, so no verdict was ever wrong, but
the line claimed work that was not done. They now go quiet like every other floor check, and the SKIP line names the
switch. The entry below claimed the SKIP wording for these two was already reachable; it was not — found while writing
its probe (qa-open-ends D26). `tests/test-check-accounting.py`: 4 new checks, each read off the SKIP line itself.

## Unreleased — `require_layout` means something · 2026-12-01

`require_layout` was the one `FLOORS` key no code read (qa-open-ends T8, defect 10): `check_layout` ran whatever the
key said. It now reads its key the way the other fourteen do; a config that turns it off is still refused by
`config-integrity`, so the floor holds and the key stops lying. The SKIP reason for `layout`, `owner` and `status`
said a quiet check was "a defect in the gate"; all three read their keys, so the reason now names the switch.
`tests/test-layout.py` §4 (4 checks) is the probe; two mutants are each killed by their own check (T11).

## Unreleased — CONTRIBUTING names every harness, and is checked · 2026-12-01

`CONTRIBUTING.md`'s local run named 7 of the harnesses in `tests/` (QA sweep 2026-09-22, decision D23): a
contributor who followed it verbatim believed they had verified locally while the rest never ran, and CI, which runs
them all, never disagreed. It now names all 21, and `check-drift.py` fails when it does not — both ways (a harness on
disk the run omits; a name in the run with no file), reading only the bash block under "Run before you open anything",
because a name in prose is not a name anybody runs. `tests/test-contributing-run.py` (9 checks) is the probe and the
control; four mutants of the rule are each killed by their own check (qa-open-ends T7).

## Unreleased — the two floors nothing probed · 2026-12-01

A QA sweep (2026-09-22) gutted `check_layout`, one of the FLOORS a config cannot turn off, in a throwaway copy:
the whole suite and `check-drift.py` stayed green. qa-open-ends T6 (decision D20) gave it a probe, then audited
EVERY floor by hand — gut each check, run every harness and every CI step — to learn the size of the gap.

- **`tests/test-layout.py`** (11 checks): no locatable tasks, a `TASK.md` outside `tasks/<ID>/`, a task-shaped
  file at the plan root — each asserted on its finding; a clean plan and look-alike names (`TODO.md`,
  `Testing.md`) are the controls.
- **`tests/test-status.py`** (9 checks): the audit's second gap. With the status half of `check_owner_status`
  gutted, every harness and CI step stayed green. A missing `**Status:**` line and a value outside the four
  are asserted on their findings; the four values and a value with an em-dash note are the controls.
- **The audit:** 15 of 15 floors (18 gutted units). Before T6, 13 were caught; now all 15 are. Six of the units
  (`done-self-reference`, `adversary-context`, `confirmed-is-exercised`, `rollback-real`, `paths-disjoint`,
  `research-task`) are caught only by gate.yml's "every new check fires" step — a probe, but a single one.
  No meta-check was built (D20); the table is in the plan's `tasks/T6/REPORT.md`.


## Unreleased — `opusplan` is a bare alias · 2026-11-30

A fresh adversary (cc-332-alignment T8) found `opusplan` passing the new alias check beside every Opus
id, 6 of 6. It names no version, and it runs Opus in plan mode and Sonnet otherwise, so half its turns
are not on the family it reads as. `is_bare_alias()` now counts it: a persona file saying `opusplan`
beside a task saying `claude-opus-5-5` FAILS with the alias message. `tests/test-alias-drift.py` gains
the probe (24 checks); its mutant is killed and T6's five mutants still apply and are killed.

## Unreleased — the docs say what Claude Code 2.1.332 does; Haiku 5.5 owes an effort · 2026-11-30

**One rule changed (D30).** `persona-model` exempted the whole Haiku family from the effort floor,
because Haiku 4.5 rejects the effort parameter. Claude Haiku 5.5 takes one — `low` to `max`, default
`medium` (Anthropic's model table, read 2026-11-30) — and the bare alias `haiku` resolves to it
(measured on Claude Code 2.1.332). So a Haiku 5.5 task with no effort, running at `medium` below the
floor, passed; and one that declared `high` was failed for declaring something its model "rejects".
The exemption is now Haiku 4.x and older (`effort_unsupported()`), and a Haiku 5.5 or bare-`haiku` task
owes an effort like any other. `tests/test-haiku-effort.py` — 17 checks in `gate.yml`, four mutants
killed, silent control passes. Haiku 4.5 behaves exactly as before.

**And the docs catch up:**
- **Plan mode** (GRILLING, WORKING-WITH-CLAUDE-CODE, OPERATING): the terminal refuses writes; since
  2.1.332 the desktop Code tab and VS Code may *ask* instead when no auto-mode check can judge a
  command, so there the guarantee includes a person declining.
- **`_WORKTREES.md.template`**: since 2.1.323 `git worktree add`/`move`/`remove` fail inside a sandboxed
  session, so a person or the runner creates the worktree and the worker is started in it.
- **`TASK.md.template`**: the model placeholder lists the 5.5 generation first; the Haiku comment
  says only 4.5 omits an effort; the Skills note warns that a skill with its own `model` runs part of
  a task on a model the contract does not name (2.1.330).
- **`hooks.json.template`**: `/status` lists hook matchers that never match (2.1.327); compaction hooks
  carry `agent_id`/`agent_type` for a subagent (2.1.323).
- **`_ROSTER.md.template`**: dated, not rewritten — its pairings were reasoned against the 5 generation
  and nobody has re-measured them on 5.5, so the ids stay and a note says what changes if you move.

## Unreleased — a bare model alias no longer passes as agreement with a version · 2026-11-30

**One rule changed, and a plan can feel it.** `persona-model` requires a task's **Model:** and its
persona file's `model:` to agree, because the runner pins subagents from the persona file first. It
compared them by family, on the ground — written in the code — that an alias and an identifier "are
the same choice written two ways". Claude Code 2.1.332 ended that: the `sonnet` alias is Sonnet 5.5 on
Agent Platform and Foundry and Sonnet 4.5 on Bedrock. A persona file saying `sonnet` beside a task
saying `claude-sonnet-5` agrees on no provider, and passed.

**An alias beside a version now FAILS**, in either direction, with or without a `[1m]`-style suffix,
and the message says which side is the alias, why it drifts, and the one-word fix: write the version
in both places, or `inherit` in the persona file. Unchanged: `inherit` agrees with anything; one id in
both places agrees; two aliases of one family agree (they move together); two versioned ids of one
family still agree by family; a family mismatch fails for the old reason.

`tests/test-integration-and-placeholders.py` asserted the old rule — *"alias `opus` agrees with
`claude-opus-5`"*. That line is **reversed, not deleted**, with a comment saying when and why; it now
asserts one versioned id in both places agrees, and `tests/test-alias-drift.py` (21 checks, in
`gate.yml`) owns the new claim with five mutants and a silent control. No shipped example, template or
doc carries an alias-beside-a-version pair. Calibration holds: known-good 0, known-bad 1 with 49
findings, no `--run-gates` 2.

## Unreleased — the examples work where you are told to put them · 2026-11-03

**No check changed, and the `references` check was right the whole time.** This is the examples
being made to keep the promise README makes about them (QA sweep 2026-09-22, D19).

`README.md` says *"`examples/one-task-plan/` — copy it, change two files"*. Copy it outside the
repository and gate it, with nothing changed, and it failed:

```
FAIL — references   link target does not resolve: '../../templates/BRIEF.md.template'
RESULT: FAIL — 1 finding(s). This plan is not operable as written.
```

**Seven links, in three examples.** `one-task-plan` had one, `human-worker-plan` five, and
`minimal-passing-plan` — the known-good fixture CI calibrates the gate against — one, on
`../a-real-first-plan`. Every one of them climbed out of the example directory with `../`, which
resolves inside the repository and nowhere else. `research-first-plan` was already portable. So the
first thing a newcomer is told to do with one of these plans was the thing that broke it, and the
breakage arrived as a failing gate on their own copy, which is the worst possible place to meet it:
a gate that fails on a file you were told to copy unchanged teaches you to distrust the gate.

Each link is now prose naming the path, so a reader with the repository can still find it, and a
copy keeps its promise. Nothing points at a sibling example or a repo template any more.

**`tests/test-examples-portable.py`** — 25 checks, five mutants, a silent control. It copies each
example to its own scratch directory outside the tree and gates it there, and asserts three things,
in increasing strength: no link in any example climbs out of it; every example README names gates
PASS once copied; and copying changes no verdict and no finding, which holds for the examples README
does *not* tell you to copy as well. The copyable set is read out of `README.md` rather than listed
in the harness — a list there would be a second place to register an example, and the defect being
fixed was already a document disagreeing with the files. Registered in `.github/workflows/gate.yml`.

**The known-bad example is untouched.** `a-real-first-plan` still fails with 49 findings, and four of
them are dangling links of its own — `_RULES.md` and two siblings that were never written. They fail
identically in place, they are the author's, and that example is unedited on purpose. What the
harness forbids there is a finding caused by the copy, which is the thing that was actually wrong.

**And a workaround went with the defect.** The mutation-probe step in `gate.yml` opened with a `sed`
that rewrote the fixture's `../a-real-first-plan` link so the copy under `/tmp` would not dangle.
The link is gone, so the `sed` is gone.


## Unreleased — `-` is not stdin to a shell; a wrapper no longer hides a script · 2026-09-22

The adversarial review of `7a4e381` (T26 in the suite-timing plan) upheld 21 of 28 claims. Its five
refutations of the gate are answered here, four by building and one by withdrawing a sentence.

**`sh - tasks/T1/run.sh` runs `run.sh`.** The `-` rule added in `7a4e381` assumed a bare `-` means
"read the program from stdin". That is true of `python3`, `node`, `perl` and `ruby`, and **false of
`sh`, `bash`, `zsh` and `dash`**, where POSIX makes it the end-of-options marker — so the next word
is the script. A missing script went from flagged to accepted under all four shells. This was a
regression, and the mutation that should have caught it probed `python3 - build.py` only: it proved
the rule fired and never asked whether it was true of every interpreter it applied to.

**A word in front of the interpreter used to hide it.** The rule reads the head of each segment, so
`exec python3 run.py`, `timeout 5 python3 run.py`, `env FOO=1 python3 run.py`, `nohup`, `stdbuf`,
`command`, `nice`, `ionice`, `setsid` and `time` all ran a missing script unseen. A closed list of
wrappers, with their own options, assignments and durations, is stripped first. This is lexical, not
grammar, and it can only make the check look deeper — the direction it is allowed to err in.

**A shell's bundled options are options.** `sh -ec '<code>'` reported the whole code string as a
missing script and `bash -euo pipefail -c '<code>'` reported one called `pipefail`. Both statements
were false about the plan's own files. For a shell, a bundled short-option group containing `c`
means inline code, and one ending in `-o` takes the next word.

**A file named on the command line has a ceiling.** `--config` was `os.stat`-ed before it was
opened; `--contract-hash` was not, and a 2 GiB TASK.md gave a `MemoryError` traceback and exit **1**
— FAIL's code, which is the exact thing the exit-code work set out to stop. Both now share
`ARG_FILE_MAX_BYTES` (1 MiB) and the regular-file check. An **empty-string** `--config` or
`--contract-hash` exits 3 as well; both were truthiness tests, so `''` fell through to a normal run
and exited 2, reading as "you forgot `--run-gates`".

**And one sentence is withdrawn.** "A missing script is flagged, guarded or not" was stated without
qualification and is not true: `( … )`, `{ …; }`, a one-line `if`, `xargs`, and a script path
relative to a directory an earlier `cd` moved to all still hide one. Those are `sh` grammar,
pre-existing at `8d3caad`, and closing them means re-entering the arms race this check withdrew
from. The code comment now says what the rule reads and what it does not. A rule stated without
qualification that is not true is worse than a rule with a documented edge.

`test-gate-fails-first.py`: 129 checks (was 93). All 15 harnesses and all 26 CI steps pass.

## Unreleased — the guard rule is withdrawn; every caller mistake exits 3 · 2026-09-22

The third adversarial review in a row (T23 in the suite-timing plan) broke the guard rule again, so
the owner withdrew it (suite-timing D12). Predicting `sh` from a command's text was an arms race
this check cannot win, and the rule it replaced was never the thing that hurt.

**`test -f X && python3 X` is flagged again, and no guard excuses it.** `_sh_segments`, `_guarded_path` and
`_drop_redirections` are gone; `_missing_prereq` is back to its `8d3caad` form. Write the gate so
it does not name a script the task itself produces — that, not a guard, is the honest shape.

**Newlines are split points.** The `8d3caad` form split on `&&`, `||`, `;` and `|` only, so a
missing script on a later line of a multi-line gate hid inside the first command — `cat <<EOF … ‹body› …
python3 X` was read as one `cat` and never examined. A quoted or heredoc line that merely looks like
a script run is now flagged too. The check is allowed to err toward flagging; it is not allowed to
miss.

**`-` means the program comes from stdin.** With newlines honoured, `python3 - <<'EOF'` read `<<EOF`
as a script and hid the known-bad example's real T3 finding. `_interpreter_script` now skips any
redirection token and stops at a bare `-`, so a path after it (`python3 - build.py`) is an argv
word, not a script that must exist.

**The remaining caller mistakes exit 3, never a traceback.** Examining a path can itself raise — a
name too long, a symlink loop, a `--contract-hash` file inside a directory the caller cannot enter —
and an uncaught traceback exits 1, which is FAIL's code. A `--config` is now stat'd before it is
opened: a FIFO would block forever and `/dev/zero` would never end, so it must be a regular file of
at most 1 MiB, and JSON nested past the recursion limit is a caller mistake too. `--help` states all
four codes.

`test-gate-fails-first.py`: 93 checks. The eleven dangerous gates from T20 and T23 all FAIL, the
guard helpers are asserted absent, and the stdin/redirection rules have their own probes. Four
mutations, each caught: dropping the newline split misses 3 checks, dropping the `-` rule 1, a wrong
exception clause on the plan path 2, dropping the config regular-file check 2. All 15 harnesses and
all 26 CI steps pass.

## Unreleased — the guard is read the way sh reads it · 2026-09-17

The adversarial review of `0c039cd` (T20 in the suite-timing plan) found three gates the new guard
rule accepted that run the missing script, and three caller mistakes still exiting 1. All fixed.

**The done-command is now split the way `sh` splits it** (`_sh_segments`): quotes are respected, an
unquoted newline separates commands, a backslash-newline continues a line, `>&2`/`2>&1` stay inside
their command, `#` after whitespace starts a comment, and a heredoc's body is skipped as data.
Redirections are dropped before looking for a script, so `python3 - <<'EOF'` no longer reads
`<<EOF` as a script (that misreading surfaced the moment newlines were honoured, and hid the
known-bad example's real T3 finding until it was fixed).

**A guard counts only if it certainly runs** — nothing before it, or `;`, `&`, `&&` — and only for
a script reached from it through `&&` alone, with no `cd` between, on the same normalised path.
`sh` groups `&&` and `||` left to right, so `true || test -f X && python3 X` skips the guard and
runs the script: now flagged. So are a guard inside quotes, a script on the next line, a negated
guard and a `-d` test. `A || B && test -f X && python3 X` stays accepted — it is
`((A || B) && G) && S`.

**The remaining caller mistakes exit 3:** a `--config` that is valid JSON but not an object (`42`,
`[1]`), an unreadable `--contract-hash` file, an unreadable plan directory. `install.sh`'s exit-code
legend now lists 3.

`test-gate-fails-first.py`: T20's three cases end to end, eleven more at the parser, the heredoc and
redirection cases, and the four exit-3 cases. Undoing each piece fails its checks — quotes 1,
newlines 1, the `||` rule 1, heredoc skipping 1, the config-type check 2. All 15 harnesses and all
26 CI steps pass.

## Unreleased — a guarded script is a clean fail; caller mistakes exit 3 · 2026-09-17

Two older issues, confirmed against the code and decided by the owner.

**`test -f X && python3 X` is no longer flagged.** `gate-fails-first` refused any done-command that
runs a script which does not exist yet, including one behind a guard that makes the command fail
cleanly — and a real plan reshaped its check around the rule rather than use the honest form
(suite-timing T10). `_missing_prereq` now accepts a script that an earlier clause checks with
`test -f|-e|-s|-x` or `[ … ]` / `[[ … ]]`, but only for the **same path** and only while every
operator in between is `&&`. A guard on another path, a guard joined by `||`, `;` or `|`, and a
second unguarded script after a guarded one are all still flagged.

**Caller mistakes exit 3.** Exit 2 meant both INCOMPLETE (gates not run) and "you called it wrongly",
so a CI step reading only the code could not tell them apart. Now:

| exit | meaning |
|---|---|
| 0 | structurally operable |
| 1 | FAIL — findings |
| 2 | INCOMPLETE — `--run-gates` not given |
| 3 | the caller got something wrong — a plan path that is not a directory, an unreadable `--config`, a missing `--contract-hash` file, a refused `GRILLIN_GATE_TIMEOUT`, an unknown option |

The repo's `.githooks/pre-commit` names exit 3 in its own message; the installed hook already
treats any non-zero code as a refusal. `gate.yml`'s INCOMPLETE calibration (exit 2) is unchanged.

`test-gate-fails-first.py` gains both sections — each caller mistake, the INCOMPLETE and FAIL
controls, and nine guard cases. With the guard skip removed, four checks fail; with `||`/`;`/`|`
no longer breaking the guard, three fail; with argparse's own exit back, one fails. All 15
harnesses and all 26 CI steps pass.

## Unreleased — the timeout test ignores the caller's environment · 2026-09-16

Found by the review of the change below (T14 in the suite-timing plan): `test-gate-fails-first.py`
passed its own environment to every gate it ran, so a `GRILLIN_GATE_TIMEOUT=soon` exported in the
caller's shell failed 43 checks unrelated to the timeout. The harness now clears the variable at
start; the checks that want a limit set their own. Verified with `soon`, `600` and an empty value
exported: 0 failures each.

Noted by the same review and left as it is: a refused `GRILLIN_GATE_TIMEOUT` exits 2, the code CI
also reads as INCOMPLETE; only the message on stderr tells them apart.

## Unreleased — the done-command timeout can be shortened · 2026-09-16

Every done-command `--run-gates` executes is killed after 60 seconds and reported as a hanging
gate. That limit was a literal (`timeout=60`), so the one check proving "a hanging gate still
FAILS" had to wait a full minute on every run: `tests/test-gate-fails-first.py` took 63.5s, and
60.1s of it was that single wait, locally and in CI alike (measured 2026-09-16).

- **`GRILLIN_GATE_TIMEOUT`** sets the limit in seconds. Unset, it is 60, exactly as before.
- **It may shorten the limit and never lengthen it** — anything that is not a number above 0 and
  at most 60 is refused, and the gate exits 2 before reading the plan. Same rule as `--config`,
  which may only tighten the floors: a shorter limit fails more gates, a longer one would pass
  gates that fail today.
- The timeout message now names the limit it hit.
- `test-gate-fails-first.py` runs its hanging gate at 2s and checks the message says so; it also
  checks the default is still 60 and that `0`, `-5`, `61`, `600` and `soon` are all refused.
  Harness 63.5s → 5.6s. With the variable ignored, nine of its checks fail.

All 15 harnesses and all 26 CI steps pass.

## Unreleased — compared against the superpowers skills · 2026-09-11

A research agent compared all fourteen of Anthropic's `superpowers` skills against this method.
Every actionable claim it returned was re-checked before anything was built on it, and the
re-checking changed the result: two of its gaps were overstated, one proposal could not work,
and the finding it scored as its own miss turned out to be the most important thing in the
report. **28 gate checks, up from 26.**

### The integrator was declared, and wired to nothing

Phase 7's output includes "an integrator role", the M band adds one, the roster prices one as
the persona that "merges work it did not write", and every contract says "Do NOT merge". No
check read any of it and the runner never reached it, so a plan could verify every task and
report complete with all of its work still on branches. The agent concluded nothing decides
what happens to branches after a plan verifies. It had missed the integrator *role*; its
conclusion was right anyway, because a role wired to nothing is indistinguishable from no role.

`check_integration`: a plan whose tasks declare a **Branch:** must have a `**Kind:** integration`
task downstream of each — by reachability, not adjacency — whose done-command names each
branch it merges. `Branch` moves from the unparsed list to the parsed one, announced in the
register. Smokin's half refuses `complete` in the same state.

### Placeholders — `check_no_placeholders`, and the owner check

Probed against a clean control before a line was written: `TODO: fill in details.` in Steps,
`implement later` in Steps, and an Owner left as the template's `<agent id, …>` all passed.
The first two are now refused in Steps and Done means — outside code, inline code, quoted
text and comments, because a known-bad fixture's own contract says `no "TBD"` and the first
draft failed it for the mention. The owner check now consults `RE_PLACEHOLDER`, which already
refused that exact string in three other fields and was simply never asked here. The vaguer
half of the writing-plans list ("add appropriate error handling") needs a reader and is
stated as unchecked.

### Haiku takes no effort; a persona file and its task name one model

Haiku 4.5 **rejects** the effort parameter at the API, and the floor demanded one anyway. A
Haiku task now declares no Effort, and one that does is refused — an unappliable pairing
recorded as if applied is the false record this gate exists to stop. And since the runner now
pins a task's subagents from its persona file's `model:` first and its **Model:** second, the
two must agree by family, or the gate fails the plan rather than let the runner pick one.

### Also

- **The fix ladder** (`_RULES` §5): rounds 1–3 the same worker, 4–5 a fresh one with **Model:**
  amended a tier up, then adjudicate. From `subagent-driven-development`, moved from inside a
  session to across dispatches, where the model choice lives.
- **Every finished agent is debriefed** (`_RULES` §1c) — by Haiku, into the task's `debriefs/`,
  in four fixed sections, marked SUSPECTED, grading nothing. Installed from Smokin.
- **Pointers**, not adoptions, in `WORKING-WITH-CLAUDE-CODE.md`: `using-git-worktrees` and
  `finishing-a-development-branch` for work below the method's threshold; and
  `verification-before-completion`, whose principle is this method's and whose use as a
  standing instruction is what Claude 5 retires.
- **The worker follows its persona's model, not only its helpers** — decided the same day.
  Smokin launched every worker on the runtime's default and recorded the pairing as
  "requested, not applied"; once subagents were pinned, a Haiku persona meant Opus doing the
  work with Haiku helpers. The template and `_RULES` §1b now say the model governs both.
- **…and runs at its declared Effort.** The `high` floor had never reached a worker — Smokin
  passed no effort at all — so it was a declaration nothing applied. It is passed as
  `--effort` now, and withheld on Haiku, where the API rejects it.
- **Refused:** a check for the brainstorming → writing-plans seam. When writing-plans is used
  instead of Grillin there is no plan directory, so no gate runs; and looking for its output
  means reading the project, which the gate's boundary forbids.
- **`stripped` shipped on 2026-09-07 with a harness CI never ran and no probe** — the shape of
  the check that shipped dead before it, repeated by the same author. Both added; all 37
  probes replayed locally before trusting CI with them, 0 dead.
- A control caught a real defect in the new check before it shipped: the template's own
  `<prefix>/<ID>-<slug>` read as a real branch, because `RE_PLACEHOLDER` only recognises a
  value that is one `<…>` end to end. Any angle brackets now mean unfilled, as for Model.


## Unreleased — a false positive from the field · 2026-09-10

**Reported:** `python3 -m pytest` refused as a missing script. **Two defects were
behind the one report**, and the first hypothesis — read off the code before
reproducing — was the wrong one of the two.

### A flag's value is not a script

`_missing_prereq` took the first argument not starting with `-` as the script an
interpreter runs. That is right for `python3 build.py` and wrong for every flag
that CONSUMES the next word. `python3 -m pytest` looked for a file called
`pytest`; so did `python3 -m unittest`, `python3 -m pip`, `node -e '…'`,
`bash -c '…'`, and `python3 -X dev build.py`, which looked for `dev`.

Split into two cases, because they need different answers. `-m`, `-c`, `-e` and
friends take a module name or inline code, so there is no script and the search
stops. `-X`, `-W` and friends take a value that is neither, so it is stepped over
and the search continues — which is what keeps the check alive rather than
blinded. Same shape as Smokin's `VARIADIC_FLAGS`: a flag that eats the next word
is the thing both tools kept getting wrong.

### A test runner's own "not found" is not a broken gate

Found only by reproducing, and it is the one that actually fired on the reported
command. `\bnot found\b` sat in the unambiguous blow-up list with no
inside-or-outside-the-plan test. `python3 -m pytest tests/` on unstarted work
prints *"ERROR: file or directory not found: tests/"* — and `tests/` is what the
task produces, so that is the gate **working**.

This is the `grep` trap again on a different phrase, with the same cost: the
documented way out of a false "your gate is unanchored" is a weaker gate. The
specific spellings that name a missing binary (`command not found`) stay
unambiguous; the bare phrase moved to the branch that asks *which* file, which
this file has had since the `grep` fix and simply was not wired to it.

`tests/test-gate-fails-first.py` +13 cases, four of them controls proving the
check was not blinded. Two of my own fixtures were wrong before they were right —
one named `python`, which does not exist on this box, so it measured a missing
interpreter and blamed the tool; the other was appended below the summary line,
so the harness printed success before running it.


## Unreleased — parked items · 2026-09-08

### `check-index.py` reads the gating relation — check 5

A plan of plans has edges between its MEMBERS, not just inside them, and nothing
read them. A task-level dependency cycle fails the gate; a plan-level one does not
fail at all — the runner dispatches nothing and looks idle, which is
indistinguishable from work in progress and the most expensive symptom in the file
to diagnose.

Opt-in via `--gates-re`, capturing (name, blockers). It refuses a gating row naming
a shard the index links nowhere (the common defect: a track renamed on one side
only, leaving an edge that points at nothing and silently stops gating), a shard
blocked by itself, and any cycle — printing the path rather than only its
existence. Same reasoning as `check_graph`, one level up, and it lives in the
pointable tool rather than the self-check because it is decidable from an index
file alone and is not specific to Grillin's own surfaces.

Harness 14 → 20 checks. A self-gate briefly produced two findings — the dedicated
message and the cycle walk — and 8d now asserts it produces one.

### Two standing offers, both refused, both recorded

Neither was a defect; both were open because nobody had written down the decision,
which is how the same question gets asked a third time.

**Removing drift block 2b** — refused on evidence from the run that offered it. The
argument was that `--version` now derives its count, so nothing hardcodes it. True
of the script, false of the prose: adding the 26th check left README twice and
WORKING-WITH-CLAUDE-CODE still saying 25, and 2b is what caught all three. A
numeral written into a sentence cannot derive from anything.

**Narrowing the What-you-own harvest** — refused, and the reasoning is now in
`check_paths_disjoint`'s docstring. The error direction is asymmetric (a false
collision is loud, a missed one clobbers at merge time and no later run finds it),
the escape already costs one word, and the pain was never the harvest — it was that
nobody was told about the marker. Both surfaces that could tell them now do.


## Unreleased — Claude 5 · 2026-09-07

Anthropic deleted over 80% of Claude Code's own system prompt for the Claude 5 generation with no
measurable loss on their coding evals, and published the diagnosis: they had been
over-constraining the model. This is Grillin's half of that. **26 gate checks, up from 25.**

The headline is what did NOT change. The guidance says to strip explicit verification
instructions out of prompts because Opus 5 already verifies its own work and instructions to do
it again cause over-verification. Read carelessly that retires the method. It does not: a
done-command is a command a machine runs, an adversary is a different agent judging a result it
did not produce, and Anthropic's most emphasised advice for Claude Code is *give Claude a way to
verify its work*. The rule that separates the two — **cut it if the same agent does the checking,
keep it if a different agent or a machine does** — is now written down in
WORKING-WITH-CLAUDE-CODE.md §6c.

### The converge loop asked for the wrong thing, in the file that matters most

`TASK.md.template` read `do → verify → fix → confirm the fix → re-verify`, which asks the worker
to re-read its own output twice — the documented over-verification trigger. The plan-level copy
in `_RULES.md` §5 always carried the clause this one had dropped, *"by someone who did not make
it"*, so for as long as the two disagreed, **the file the worker actually reads was the one asking
for the behaviour that now costs the most.** Both now name the done-command for those two steps,
which is what they always meant, and the independent-confirm step is untouched.

### `check_stripped_contract` — the 26th check

`TASK.md.template` is over 370 lines and more than half is `<!-- -->` commentary written for the
curator. It has said *"deleted before the file reaches the worker"* since the beginning and
nothing checked, which by this method's own rule made it a preference. The failure mode it
guards is now named by Anthropic: *"If your CLAUDE.md is too long, Claude ignores half of it
because important rules get lost in the noise."*

Fails any shipped `TASK.md` carrying a comment block over 6 lines. **It deliberately does not ban
comments** — a curator's own one-line note to a colleague is legitimate and stays. A short
template fragment left behind therefore passes; that limit is asserted out loud in
`tests/test-stripped-contract.py`, because a check that overstated its own enforcement is the
exact defect the field register was rewritten to stop.

### Phases 0–4 run in plan mode, and the honour system becomes a mechanism

The premise has always said the first phases produce no plan text and are the highest-value
phases. Nothing enforced it. Where the harness has a plan mode the tool layer refuses writes, so
a phase-1 worker cannot "just fix" the thing it was sent to count, and leaving plan mode is the
phase 4 → 5 boundary as an explicit human approval. **Not checkable and never will be** — no
artefact records which mode a phase ran in — so it is registered ADVISORY in
`OPERATING-THE-PLAN.md` §11 with that reason stated.

### Phase 0 interviews instead of guessing

Was *restate and stop*. Restating finds the misunderstandings you can see. Two rounds now, using
a structured question tool where the harness has one, multiple choice rather than open questions:
once before anything is shaped, once after the diagram and before phase 5 writes a task.

### `templates/CLAUDE.md.template` — the calibration file

New, and short on purpose. `TASK.md` is the contract — what to do. `CLAUDE.md` beside it is the
calibration — response length, narration cadence, scope, delegation. Four behaviours that were
free before this generation and are not now, and none of them are about the task. It is named
`CLAUDE.md` because a harness auto-loads that name from its working directory and auto-loads
nothing else; Smokin copies it to the worktree at dispatch, since that is where it gets read.

### `Do NOT spawn sub-agents` is gone from the template, and enforced instead

It sat there for a year as a line nothing could check. Read out of the installed bundle
(`@anthropic-ai/claude-code` 2.1.263), `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` falls back to **20**
and `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` to **3**. The prose is now a paragraph on *whether*
delegating is worth it; *how many* is four entries in Smokin's `runtimes.json`. The prose was
deleted only because the enforcement landed first, which is the order that rule requires.

### Also

- The `--version` check count in `tests/test-check-accounting.py` was the third hardcoded literal
  to break on a new check — `24` when `worktree-disjoint` landed, `25` when this one did. Derived
  now, so it cannot break again.



## v1.2.0 — 2026-08-20

No new gate checks — still 24 — and **no verdict changes**: every finding message on the
known-bad fixture is byte-identical, so a plan that passed v1.1.0 passes this. What changed is
that three surfaces stopped disagreeing with the gate, and CI stopped reporting its own probes
dead.

### The CI was failing, and it was failing honestly — 2026-08-20

Two probes in `.github/workflows/gate.yml` reported their own checks dead on every run. That
is the failure mail, and both were the exact defect class the probes exist to catch: **a
mutation that does not apply.**

- `model-is-tier-word` sed'd `claude-sonnet-5` while the fixture says `claude-opus-5`, so the
  plan stayed unmutated and green.
- `done-self-ref` used `|` as its `s///` delimiter over a replacement containing a pipe, so
  sed died with ``unknown option to `s'``.

All 31 probes now fire. **Five harnesses had no CI step at all** — `brainstormed`,
`gate-fails-first`, `citations-and-promises`, `check-accounting`, and the human-worker example
— and a check with no CI step only runs when somebody remembers, which is what the two dead
probes look like from the inside.

### Two numbers that did not add up

- **The size table overlapped the gate.** `GRILLING-THE-PLAN.md` said M `10–25`, L `25–60`,
  XL `60+` while `BANDS` says `11–25`, `26–60`, `61+` — so a 25-task plan was two sizes. It
  survived because `check-drift.py` compared `BANDS` to `SCALING.json` and never to the prose.
- **"the readers caught 50" could not be added up.** Health found ~20, the adversary 44 (30
  blocking + 14 non-blocking), plus 1 fixture defect — which sums to 64, not 50. The headline
  counts health plus the adversary's *blocking* findings, and nothing said so. Now recorded in
  `measurement.headlineDecomposition`, and the gate prints this number on every run, so it had
  better be addable.

**Both are now drift checks** (7 and 8), each mutation-proven, because the reason each survived
is that nothing was reading that surface.

### Asking and owning are two things

`OPERATING-THE-PLAN.md` §10a names them apart. **ASKING** — the work is an agent's, only the
decision is yours: `QUESTIONS.md` → `ANSWER.md`, and the plan does not stop while it waits.
**OWNING** — the work itself is a person's. Reach for asking unless the *work* is human, not
just the decision.

The template said *"record it in `QUESTIONS.md` and stop"*, which is now the opposite of what
the tools do: the worker stops its own branch, never the plan. And the `**Workers:** human`
exemption hole is recorded as a stated limit rather than left implicit — the plan-level line
lifts the model floor for every task while the freeze reads each task's Owner, so write both.

## v1.1.0 — 2026-08-20

**Read this before you re-run the gate on a plan that was green.** This release changes
verdicts in BOTH directions, which no previous release has done:

- Plans of **4 tasks or more that were passing will now FAIL** until they add a
  `**Brainstormed:**` line. That is a new obligation, not a bug fix.
- Plans that were **failing on `gate-fails-first` may now PASS**, because a done-command that
  grades content is no longer misread as a broken gate. If a plan of yours goes green here,
  it was green all along and the gate was wrong.

The gate is **24 checks**, up from the 23 that v1.0.0 shipped. `--version` reported "1.0.0"
alongside "gate: 24 checks" for a few hours today — the same version string describing two
different gates, which is the exact class of defect this repo exists to catch.

### The shape gets argued before the files exist — 2026-08-20

Every other check in this gate reads structure, and a plan can be structurally perfect and
about the wrong problem. QUICKSTART §0b was the first answer to that and it is necessary, not
sufficient: a curator can answer all five questions inside their own head in the same two
minutes they decided what to build.

- **New check `brainstormed`** (gate: 23 → 24). A plan of **4 tasks or more** must record that
  its shape was agreed with a person before the files were written:
  `**Brainstormed:** architectural · approved 2026-08-19`.
- **It is size-aware, and the band is read from `SCALING.json`** rather than written into the
  checker. That is deliberate: `check_persona_model` is size-BLIND while SCALING.json declares
  per-band behaviour, and two independent rounds of first-time users found the contradiction.
  A new scaling check with its own hardcoded bands would be the third place a band is written
  down and the second place it is wrong. `band_rule()` is the shared reader; a mutation to
  size-blindness fails 8 checks in `tests/test-brainstormed.py`.
- **The value is checked, not just its presence.** `spike` and `bounded` are defined as
  producing no plan document, so a five-task plan declaring itself bounded is a plan whose own
  header says it should not exist. The message says re-classify rather than relabel — the
  ratchet is one-way.
- **Approval is required, in those words** (`approved`, `agreed`, `signed off`). Presenting a
  design and starting in the same breath is the failure being recorded.
- **Claude Code's `brainstorming` skill is named as the mechanism**, with the seam stated:
  on its architectural path it ends by invoking its own `writing-plans` skill, and it must not
  — Grillin *is* the plan-writing method, and running both yields two plans in two formats.
  QUICKSTART §0 maps its three paths onto this method's size rows; the detail is in
  `WORKING-WITH-CLAUDE-CODE.md` §6b, and `OPERATING-THE-PLAN.md` §11 records it as ENFORCED.
- **Calibration held, and got more honest.** `examples/minimal-passing-plan` records the field
  and still exits 0. `examples/a-real-first-plan` still exits 1 — and it is a genuine specimen
  of this exact failure: its own `04-SHAPE.md` says *"This diagram has not been approved… I
  wrote the task contracts anyway."*

`tests/test-brainstormed.py` — 44 checks.

### The `grep` trap — 2026-08-20

**Open since v1.0.0, recommended by our own QUICKSTART, and reached independently by four
first-time users.** A done-command that grades CONTENT — `grep -q DONE tasks/T1/OUT.md` —
says "No such file or directory" while the work is unstarted, because the artefact it grades
does not exist yet. That is the gate working. `check_gates_fail_first` called it a broken
gate and told the author *"Its paths are unanchored"*, which was false: the path was
anchored; `grep` exits 2 on stderr where `test -s` exits 1 silently.

The wasted cycle was never the cost. **The documented way out is a bare `test -s`, which is
satisfied by writing any file at all** — so the refusal pushed authors off a gate that reads
content and onto one that gates paperwork. A curator said exactly that, unprompted.

- **A missing FILE is now ambiguous and gets resolved.** Inside the plan directory → an
  artefact the plan has not produced yet → clean fail. Outside it → a gate that cannot run
  here → still refused, and the message now names the file instead of blaming the author's
  paths. Exit `126`/`127` and a shell naming a missing tool, module, permission or syntax
  error remain blow-ups, by exit status where possible because dash and bash word them
  differently.
- **Diagnosis is read from stderr only.** This fixes the mirror defect reported from the
  field: a check that PASSED while printing the words *"cannot open"* in its own message was
  reported as broken — a string match on prose. stdout is the gate's output, not its opinion
  of itself.
- **`QUICKSTART.md` §0b question 4 no longer recommends the failing form**, and now says why
  the content check is the one worth writing.
- **The known-bad fixture got a better diagnosis, not just fewer findings** (51 → 49): T3's
  real defect is that its gate passes on unstarted work, which the missing-file misreading
  had been hiding behind the wrong message.

`tests/test-gate-fails-first.py` — 21 checks. Mutation-proven: reverting to the v1.0.0
behaviour fails 11 of them while every broken-gate control still passes, so the file is not
merely asserting that everything fails.

### The known-bad example was telling three different stories — 2026-08-20

`examples/a-real-first-plan` is this repo's known-bad calibration fixture, and the record of
what the gate says about it had rotted in three places at once:

| Surface | Said | Reality |
|---|---|---|
| `a-real-first-plan-GATE-REPORT.txt` | 26 findings | 51 |
| `examples/README.md` (twice) | "30+", then 26 | 51 |
| `examples/minimal-passing-plan/PLAN.md` | "30+" | 51 |

The report was generated once, on 17 August, and never regenerated — so every check added
since had silently invalidated it, `brainstormed` included. All four surfaces now say 51.

**And the rot is now checkable, which is the actual fix.** `check-drift.py` gained a sixth
check: the stored report must agree with its own FAIL lines, with a live gate run, and with
every prose surface that states a count. A stored measurement of the gate rots every time the
gate gains a check, which makes it exactly the class of fact this repo says must be derived
rather than remembered — and it was the one such fact nothing was deriving. Mutation-proven
both ways: a stale report and stale prose each fail it with the surface named.

## The policy, before the entries

**A new version can add checks, and a plan that passed before may fail after.**

That is not a regression. A check exists because a defect was found, so a plan that
starts failing has been failing all along — the gate has only just learned to see it.
The count went 21 → 23 in two days for exactly that reason.

If you need a plan to keep its answer across a job, **pin the version**:

```bash
GRILLIN_REF=v1.0.0 sh grillin-install.sh
```

Then update deliberately, between jobs, and read the entry below before you do.

Checks are only ever **added or tightened**, never quietly loosened. `self_check`
enforces that at runtime: the hardcoded floors cannot be lowered by a config file,
because a gate you can switch off with one line is not a gate.

---

## v1.0.0 — 2026-08-18

First public release. Everything below already existed; this is the point it got a
number so you can pin it.

**The method** — eleven phases, sixteen principles, twenty-seven anti-patterns, the
scaling model, and [`OPERATING-THE-PLAN.md`](OPERATING-THE-PLAN.md) for being inside a
plan after it turns out to be wrong.

**The gate** — 23 checks, python3 stdlib only. Calibrated in CI against a known-good
fixture that must pass and a known-bad example that must fail, and every check has a
mutation probe proving it fires on its own defect.

**Task types** — `Kind: research` for a timeboxed task graded on the findings it writes
rather than on what it found. Five first-time users each invented this independently
before it existed.

**Human-owned plans** — `**Workers:** human` in `PLAN.md` stands the model floor down.
A person has no model and no effort; their contracts freeze on delivery instead.

**Templates** — including `BRIEF.md.template` for one delegated task with no plan
directory around it.

### Known limits, stated rather than discovered

- `_owned_paths` reads disclaimers line by line. A "you do not own X" split across two
  lines still contributes X to the owned set — over-claiming is a loud false collision,
  which is the safe direction to be wrong in.
- `check-drift.py` and `check-boundary.py` are hardcoded to this repository's own files.
  They are not installed and they will not work on yours. `check-index.py` will.
- The gate proves a plan is **operable**, never that it is correct. On the one job
  measured end to end it caught 2 defects and the readers caught 50.
