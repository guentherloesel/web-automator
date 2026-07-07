# Loop Engineering

This repository is maintained through small, repeatable agent-assisted loops.
The goal is to find small risks, keep follow-ups visible, and prepare
reviewable changes only when a clear verification path exists.

## Scope

- Active repository: `web-automator`.
- Primary subsystem: OpenFaaS Python function in `web-automator/`.
- Neighboring repositories, generated output, and backups are context only
  unless the task explicitly expands scope.
- Local/private files and generated artifacts must not be committed.

## Inputs

- Repository guidance: `AGENTS.md`, `README.md`, `docs/*.md`, and
  `work/loop-state.md`.
- Current `git status` and recent commits.
- TODO/FIXME/open-item searches, excluding private files and generated output.
- Relevant local validation commands.
- Live OpenFaaS, Selenium, OpenAI, or cluster state only when the operator
  explicitly asks for runtime verification.

## Outputs

- Update `work/loop-state.md` with current run metadata, findings,
  verification, skipped checks, durable notes, and next candidate loops.
- For low-risk documentation or workflow changes, prepare a small staged diff.
- For runtime-affecting changes, document the proposed change and stop for
  review before applying it unless explicitly approved.

## Boundaries

- Do not deploy, restart services, edit live secrets, or inspect sensitive
  runtime data without explicit operator approval.
- Do not commit `.env`, `.secrets/`, credentials, private config, backups,
  rendered manifests, logs with secrets, runtime exports, generated build
  output, or `.DS_Store` files.
- Keep generated artifacts under `/tmp` or ignored paths.
- Stage completed repo changes for review, but never commit without explicit
  approval.

## Manual Run Checklist

1. Check repository state:

   ```bash
   git status --short --branch
   git log --oneline -5
   ```

2. Search for actionable project notes:

   ```bash
   rg -n "TODO|FIXME|Open Items|follow-up|known|warning|risk" . -g '!.git/**'
   ```

3. Read project guidance and previous loop state.

4. Run the smallest validation that matches the loop scope.

5. Update `work/loop-state.md` with:

   - current run metadata
   - verification results
   - findings and next actions
   - working notes that matter for future runs
   - next candidate loops

6. If a fix is implemented, run relevant verification, stage the finished diff,
   and propose a short Conventional Commit message.

## Stop Conditions

- `git status` was checked before and after the run.
- Relevant validation was run, or the skip reason is documented.
- Findings are classified as `todo`, `proposed`, `in_progress`, `blocked`, or
  `done`.
- Open risks and next candidate loops are visible in `work/loop-state.md`.

## Finding Statuses

- `todo`: known and not started
- `proposed`: approach documented, not applied
- `in_progress`: actively being worked
- `blocked`: cannot proceed without input or external state change
- `done`: implemented and verified enough for this loop

## Escalation Pattern

Use a separate branch, worktree, thread, or subagent when a finding requires
more than one focused change. For risky work, split roles:

- Maker: implement the narrow fix.
- Checker: review the diff against this contract, project rules, and
  validation evidence.
- Main thread: stage only the final reviewed patch and summarize residual risk.
