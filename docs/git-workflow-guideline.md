# LearnHub Git and Pull Request Guide

## Branching

Keep `main` releasable. Open a short-lived branch from the latest `main` for each Redmine task and merge it through a reviewed GitHub pull request. In GitLab, use the same workflow with a merge request.

| Branch pattern | Use | Example |
| --- | --- | --- |
| `feature/RM-<id>-<short-name>` | Planned features, infrastructure, tests, or documentation | `feature/RM-12345-compose-smoke-test` |
| `fix/RM-<id>-<short-name>` | A routine defect or regression | `fix/RM-12345-notification-read-status` |
| `hotfix/RM-<id>-<short-name>` | An urgent fix for a released production issue | `hotfix/RM-12345-enrollment-timeout` |

Use the actual numeric Redmine issue ID in the branch, commits, and pull request. Use lowercase, hyphen-separated words for the short name. `12345` is an example. A WBS ID such as `W1-S2-T1` can be included in the Redmine ticket or PR description for cross-reference.

Keep DEV and PROD tied to the same release history. Promote the tested image by digest when the deployment workflow is in use.

## Commit workflow

1. Open the Redmine task and confirm its acceptance criteria.
2. Update `main` and create the topic branch.
3. Make a focused change and run the checks relevant to the task.
4. Stage the intended files and review the staged diff. Keep `.env`, credentials, Terraform state, kubeconfigs, and runtime artifacts out of the commit.
5. Commit and push the branch. Add follow-up commits during review to preserve pushed history.

```bash
git status --short
git switch main
git pull --ff-only origin main
git switch -c feature/RM-12345-compose-smoke-test

# Example staging path. Stage the files changed for your ticket.
git add -- tests/smoke.py
git diff --cached --check
git diff --cached
git commit -m "refs #12345 test(compose): Verify the instructor and student workflow"
git push -u origin feature/RM-12345-compose-smoke-test
```

## Commit message

Use `refs #<id> <type>(<scope>): <summary>`. Keep the Redmine reference first, write the summary as an action, and use a short scope such as `frontend`, `courses`, `enrollments`, `notifications`, or `compose`. Omit the scope if the change spans several areas and a scope adds no clarity.

| Type | Use | Example |
| --- | --- | --- |
| `feat` | New behavior | `refs #12345 feat(courses): Add course publishing` |
| `fix` | Correct existing behavior | `refs #12345 fix(enrollments): Preserve progress on repeated completion` |
| `docs` | Documentation, plans, or runbooks | `refs #12345 docs: Record local startup and health results` |
| `test` | Tests or test coverage | `refs #12345 test(compose): Verify the completion notification` |
| `refactor` | Restructure code while preserving behavior | `refs #12345 refactor(users): Reuse token validation` |
| `build` | Dependencies, images, or local build configuration | `refs #12345 build(compose): Add an official image override` |
| `ci` | Build, test, or deployment pipelines | `refs #12345 ci: Run the smoke test before promotion` |
| `chore` | Routine repository maintenance | `refs #12345 chore: Update repository ignore rules` |

For a change that needs more context, add a blank line after the subject and explain why the change is needed and what verification, migration, or configuration details matter.

## Pull request or merge request

Open the request from your topic branch into `main`. Keep it scoped to the Redmine task. Request review from the assigned reviewer and wait for approval and applicable pipeline checks to pass before merging.

**Title**

```text
refs #<id> <type>(<scope>): <summary>
```

**Description template**

```markdown
## Redmine

- Issue: [#<id> — <task title>](<Redmine issue URL>)
- WBS item: <optional, e.g. W1-S2-T1>

## Goal

<What outcome does this change deliver?>

## Changes

- <What changed and why>
- <Configuration, migration, or architecture impact, if applicable>

## Verification

| Check | Actual result | Evidence |
| --- | --- | --- |
| <Command or manual workflow> | <Passed, failed, or not run with reason> | <Output excerpt, screenshot, or pipeline link> |

## Rollout and rollback

<Required deployment or rollback steps, if applicable>

## Review notes

<Known limitations, open questions, or decisions the reviewer should check>
```

For local runtime changes, include actual Compose startup and health output. For an instructor-to-student workflow change, include the smoke result from `python3 tests/smoke.py`, or `wsl --exec python3 tests/smoke.py` from Windows PowerShell.

## Merge and close out

1. Use **Create a merge commit** when merging. The previous guideline also allows rebase merge. Keep individual commits visible and avoid squash merges and force-pushes.
2. If creating a merge commit, edit its subject so it also starts with the Redmine reference.
3. Update Redmine with the merged PR link, verification evidence, time spent, and any remaining follow-up. Record any architecture decision and link it from the ticket.
4. Sync your local `main` for the next task with `git switch main` followed by `git pull --ff-only origin main`.

**Merge commit message template**

```text
refs #<id> Merge <branch-name> into main

<One sentence describing what the change delivers.>
PR: <pull request URL>
Verification: <check and actual result>
```
