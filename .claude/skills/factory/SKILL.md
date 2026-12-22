---
name: factory
description: Run the spec-first software factory for one feature, phases P1–P7. Takes a feature request (free text or a file) or an existing specs/NNN-slug folder to resume. Drives Analyst → Gate 1 → Architect → Gate 2 → Planner → parallel Developers ∥ Test Engineers → parallel Code Review ∥ Test Review → PR.
argument-hint: "<feature request> | specs/NNN-slug | --autopilot specs/NNN-slug [--feedback-file F] [--fix-ci LOG]"
---

# /factory: spec-first feature pipeline (P1–P7)

You are the **orchestrator**. You never write specs, code or tests yourself:
phase agents do. You route work, run the deterministic scripts, hold the
human gates, and **start every independent piece of work in parallel**.

Arguments: `$ARGUMENTS`

## Ground rules
- Hand work over through **files only** (REQ-ORCH-005). Agent prompts name paths
  and task IDs. Never paste another agent's conversation into a prompt.
- **Parallelism (REQ-ORCH-003/008):** whenever several agents can run, start them
  all **in a single message** with several Agent tool calls. Developers and test
  engineers each run with `isolation: "worktree"`.
- After every phase, check its output exists, run the lint, and write the phase
  summary. If an agent fails or produces nothing, write the summary with
  `--result FAIL`, report it, and stop (REQ-ORCH-006).
- Use the user's git name (`git config user.name`) as `<user>` for gate approvals.
- Never push, open a PR, merge or deploy without the user's explicit yes in this
  conversation (REQ-ORCH-007).

## Autopilot mode (`--autopilot`, ADR-0006)
If `$ARGUMENTS` starts with `--autopilot`, you are running headless in GitHub
Actions with nobody to ask. Everything below applies, with these overrides:
- **Step 0:** the feature folder is the first argument that isn't a flag. The
  workflow has already created it and checked out its branch, so go straight
  to the step for its `status`.
- **Never ask the user anything.** Where a step says "ask" or "show the user",
  follow the autopilot rule for that step instead. If you cannot continue,
  write `.factory/out/autopilot-stop.json` as
  `{"phase": "P<n>|GATE<n>", "reason": "<one line>", "detail": "<what you saw>"}`,
  commit what you have, and stop. The workflow raises the alert.
- **Gates 1 and 2 (Steps 2 and 4)** are decided by a script, not by you:
  1. Start the `spec-critic` agent: "Feature folder: `<dir>`. Gate <g> attempt <n>."
  2. If the critic's verdict is `FAIL`, send its BLOCKING findings to the author
     (analyst for Gate 1, architect for Gate 2) **once**, re-run the lint, and run
     the critic again as attempt <n+1> (REQ-AUTO-005).
  3. Run `python3 scripts/factory_state.py autogate <dir> <g> --labels "$FACTORY_ISSUE_LABELS"`.
     Exit 0: the gate is approved by `autopilot`; write the phase summary with
     `--gate approved:autopilot` and continue. Exit 10: commit and **stop**; the
     workflow posts the reasons on the issue (REQ-AUTO-006).
  4. If a gate is already approved by a human (`approved_by` is not
     `autopilot`), write the summary with `--gate approved:<approved_by>`.
- `--feedback-file F`: the maintainer answered on the issue. If `status` is
  `GATE1`/`GATE2`, re-run the author of that gate (Step 1 or 3) with the file's
  text as the gate feedback, then decide the gate as above.
- **Project commands** (Step 7): run them only through
  `python3 scripts/factory_cmd.py <unit|lint|typecheck|cucumber>`.
- **SPEC GAP, merge conflicts, exhausted review loops**: stop with
  `autopilot-stop.json` instead of escalating in the conversation.
- **Step 9:** do not push or open the PR. Write the title to
  `.factory/out/pr-title.txt` and the body to `.factory/out/pr-body.md`, commit,
  and stop. The workflow pushes, opens the PR and enables auto-merge.
- `--fix-ci LOG` (Step F below) replaces Steps 1–9.

## Step F: CI fix (autopilot only)
`LOG` has the failed PR check output. Decide from it what failed: a unit, lint
or typecheck failure goes to a `developer`; a cucumber failure goes to a
`test-engineer` if the step code is wrong or to a `developer` if the product
behaviour is wrong; a spec-lint or phase-check failure goes to the phase's owner.
Prompt: "Feature folder: `<dir>`. Fix this CI failure: `<LOG>`. Change only
what the failure needs." Re-run the failing command with `factory_cmd.py`;
commit with `fix(<id>): CI <check>` when it passes. If it still fails, write
`autopilot-stop.json` and stop. Never weaken or delete a test to make it pass.

Script cheatsheet (all print JSON or one line per problem):
```
python3 scripts/factory_state.py new "<title>"            # → {"dir","id","branch"}
python3 scripts/factory_state.py status <dir>              # → {"next", "ready", ...}
python3 scripts/factory_state.py tick <dir> <T#>
python3 scripts/factory_state.py approve <dir> <file> <user>
python3 scripts/factory_state.py set-status <dir> implemented
python3 scripts/spec_lint.py --feature <dir>
python3 scripts/spec_lint.py --check-approved <dir>
python3 scripts/phase_summary.py new --feature <dir> --phase P<n> --name "<name>" \
    --scope "feature <id>" --owner <agent> --result PASS|FAIL [--gate approved:<user>] \
    [--input <sha>] [--metric k=v ...]
python3 scripts/traceability.py <dir> --base <base_branch>
python3 scripts/factory_state.py autogate <dir> 1|2 --labels L,..   # autopilot only
```
Project commands (unit, lint, typecheck, cucumber) and `base_branch` are in
`.claude/factory.json`.

## Step 0: Resolve the feature
- If `$ARGUMENTS` is an existing `specs/NNN-slug` folder, run `status` and jump to
  the step for its `next` value.
- Otherwise run `new` with a short title from the request (if the argument is a
  file path, read the file for the request text), then put the full request into
  `<dir>/request.md`. Create and switch to the branch from the output:
  `git switch -c <branch>` (or `git switch <branch>` if it exists).
- Commit the factory's spec work at each gate: `git add <dir> docs && git commit -m "docs(spec): <id> <phase>"`.

| `next` | Go to |
|---|---|
| P1 / GATE1 | Step 1 / Step 2 |
| P2 / GATE2 | Step 3 / Step 4 |
| P3 | Step 5 |
| P4P5 | Step 6 |
| SUITE | Step 7 |
| P6P7 | Step 8 |
| PR | Step 9 |
| BLOCKED | Report the reason and stop |

## Step 1: P1 Requirements (analyst)
Agent `analyst`: "Feature folder: `<dir>`. Read `<dir>/request.md`. Write
`requirements.md` and `acceptance.feature`.[ Gate 1 feedback: <feedback>]"
Then run `spec_lint.py --feature <dir>`. If there are errors, send them back to the
analyst once; if they persist, stop.

## Step 2: Gate 1 (human)
Show the user: number of requirements (functional and NFR), a one-line list of
REQ-IDs with titles, the number of scenarios and `@smoke` scenarios, **open
questions** (ask them now if any), and links to both files. Ask: approve, or
reject with feedback.
- Approve: `approve <dir> requirements.md <user>` and
  `approve <dir> acceptance.feature <user>`; then write the P1 summary
  (`--gate approved:<user>`, `--metric requirements=<n> --metric scenarios=<m>`)
  and have the analyst fill its narrative (or fill it yourself in ≤5 sentences if
  the analyst has finished). Commit.
- Reject: go back to Step 1 with the feedback (REQ-GATE-004).

## Step 3: P2 Design (architect)
Agent `architect`: "Feature folder: `<dir>`. Requirements and scenarios are
approved. Write `design.md` and any ADRs; propose deployment spec changes if
needed.[ Gate 2 feedback: …]" Then run the lint.

## Step 4: Gate 2 (human)
Show the user: the component summary, the interfaces, new ADRs (titles), the
**deployment impact** (if `docs/deployment/deployment.md` changed, show the diff;
it is approved here too), and the top risks. Ask: approve or reject.
- Approve: `approve <dir> design.md <user>` (and the deployment spec if it
  changed: `approve docs/deployment deployment.md <user>`, and any new ADRs). Write
  the P2 summary with `--gate approved:<user>`. Commit.
- Reject: Step 3 with the feedback.

## Step 5: P3 Plan (planner)
Run `spec_lint.py --check-approved <dir>`. If it fails, refuse and say what is not
approved (REQ-GATE-007).
Agent `planner`: "Feature folder: `<dir>`. Write `tasks.md` from the approved
specs, maximising parallel tasks." Lint until clean (one retry). Set
`tasks.md` to approved (`approve <dir> tasks.md factory`; plans are lint-gated,
not human-gated). Write the P3 summary with `--metric tasks=<n>`. Commit.

## Step 6: P4 ∥ P5 Parallel build loop
Run `--check-approved` again. Then loop:
1. `status <dir>` gives `ready.dev` and `ready.test`: tasks whose dependencies are done
   and whose files don't overlap.
2. **In one message**, start one Agent per ready task:
   - dev task: `developer` (pass `model: "opus"` when `complex` is true), with
     `isolation: "worktree"`: "Feature folder: `<dir>`. Implement task `<T#>` only.
     Base your work on branch `<branch>`; commit there."
   - test task: `test-engineer`, `isolation: "worktree"`: "Feature folder: `<dir>`.
     Implement step definitions for task `<T#>`."
3. As the agents return, for each one **in task order**: if it reported
   `SPEC GAP`, stop the loop and take the gap to the user (it means a spec change,
   which goes back through Gate 1 or 2). Otherwise merge its worktree branch into
   `<branch>` (`git merge --no-ff <worktree-branch> -m "merge <T#>"`), then
   `tick <dir> <T#>` and commit `tasks.md`. A merge conflict stops the loop and
   escalates to the user.
4. Repeat until `status` no longer returns `P4P5`.

Keep a running log in `<dir>/phases/run-log.md` (one line per agent start and
finish: time, phase, task, result).

## Step 7: Full suite and P4/P5 summaries
Run unit, lint, typecheck and cucumber from `factory.json` on `<branch>` (they are
independent, so run them in parallel as background commands where possible).
- If unit, lint or typecheck fail: start a `developer` for the failing area with
  the output, then re-run. If cucumber fails: decide from the output whether the
  steps or the code are wrong, and send it to a `test-engineer` or `developer`.
  After 3 attempts, escalate.
- When green: write the P4 summary (`--metric tasks=<n> --metric unit=<pass/total>`)
  and the P5 summary (`--metric scenarios=<n> --metric passed=<n>`), and run
  `traceability.py <dir>`. Commit.

## Step 8: P6 ∥ P7 Parallel reviews
**In one message**, start `code-reviewer` and `test-reviewer` (fresh contexts):
"Feature folder: `<dir>`, branch `<branch>`, base `<base_branch>`. Review attempt <N>."
Reviewers run on Sonnet. Pass `model: "opus"` to both when the feature is
high-risk (`python3 scripts/risk_check.py --diff origin/<base_branch> --feature <dir>`
reports `"risky": true`) or any task in `tasks.md` is flagged `complex`.
Read the last `VERDICT:` line of `review-code.md` and `review-test.md`.
- FAIL from code review: start a `developer` with "Fix the BLOCKING findings in
  `<dir>/review-code.md` attempt <N>", re-run the suite, and re-run **only** the
  code review.
- FAIL from test review: the same with a `test-engineer` and `review-test.md`.
- If both fail, run the two fixes in parallel and then both reviews in parallel.
- After `max_review_attempts` (3) failures on either side, stop and show the user
  the outstanding BLOCKING findings (REQ-GATE-006).
- When both PASS: write the P6 and P7 summaries
  (`--metric attempts=<n> --metric findings=<blocking>/<non-blocking>`).

## Step 9: Completion and PR
1. Re-run `traceability.py <dir>`. If it exits 1, P7 fails (REQ-TRC-002): go back to
   Step 6 with the missing REQ-IDs as new test work.
2. Have each phase's owner fill any remaining summary placeholders, then run
   `python3 scripts/phase_summary.py check-feature <dir>`. It must pass, because the
   PR workflow checks the same thing.
3. `set-status <dir> implemented`, run the full lint, and commit.
4. Show the user a PR title (`feat: <title> (<id>)`) and body: a summary, REQ count,
   a table of P1–P7 results, and links to the specs and `traceability.md`.
5. **Ask** whether to push and open the PR. Only on a clear yes:
   `git push -u origin <branch>` and `gh pr create --title … --body-file …`.
   Merging is for a human (P8).

## Resuming
If the session ends, `/factory <dir>` continues from the files. Nothing is kept
only in the conversation.
