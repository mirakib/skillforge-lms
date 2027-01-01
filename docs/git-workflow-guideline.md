# LearnHub Git and Pull Request Guide

## Branching

Keep `main` releasable. Open a short-lived branch from the latest `main` for each change and merge it through a reviewed GitHub pull request. In GitLab, use the same workflow with a merge request.

| Branch pattern | Use | Example |
| --- | --- | --- |
| `feature/<short-name>` | Planned features, infrastructure, tests, or documentation | `feature/compose-smoke-test` |
| `fix/<short-name>` | A routine defect or regression | `fix/notification-read-status` |
| `hotfix/<short-name>` | An urgent fix for a released production issue | `hotfix/enrollment-timeout` |

Use lowercase, hyphen-separated words for the branch name.

Keep DEV and PROD tied to the same release history. Promote the tested image by digest when the deployment workflow is in use.

## Commit workflow

1. Confirm what the change must accomplish.
2. Update `main` and create the topic branch.
3. Make a focused change and run the checks relevant to the task.
4. Stage the intended files and review the staged diff. Keep `.env`, credentials, Terraform state, kubeconfigs, and runtime artifacts out of the commit.
5. Commit and push the branch. Add follow-up commits during review to preserve pushed history.

```bash
git status --short
git switch main
git pull --ff-only origin main
git switch -c feature/compose-smoke-test

# Stage the files changed for this feature.
git add -- tests/smoke.py
git diff --cached --check
git diff --cached
git commit -m "test(compose): Verify the instructor and student workflow"
git push -u origin feature/compose-smoke-test
```

## Commit message

Use `<type>(<scope>): <summary>`. Write the summary as an action, and use a short scope such as `frontend`, `courses`, `enrollments`, `notifications`, or `compose`. Omit the scope if the change spans several areas and a scope adds no clarity.

| Type | Use | Example |
| --- | --- | --- |
| `feat` | New behavior | `feat(courses): Add course publishing` |
| `fix` | Correct existing behavior | `fix(enrollments): Preserve progress on repeated completion` |
| `docs` | Documentation, plans, or runbooks | `docs: Record local startup and health results` |
| `test` | Tests or test coverage | `test(compose): Verify the completion notification` |
| `refactor` | Restructure code while preserving behavior | `refactor(users): Reuse token validation` |
| `build` | Dependencies, images, or local build configuration | `build(compose): Add an official image override` |
| `ci` | Build, test, or deployment pipelines | `ci: Run the smoke test before promotion` |
| `chore` | Routine repository maintenance | `chore: Update repository ignore rules` |

For a change that needs more context, add a blank line after the subject and explain why the change is needed and what verification, migration, or configuration details matter.

## Pull request or merge request

Open the request from your topic branch into `main`. Keep it focused on one change. Request review from the assigned reviewer and wait for approval and applicable pipeline checks to pass before merging.

**Title**

```text
<type>(<scope>): <summary>
```

**Description template**

```markdown
## Goal

<What outcome does this change deliver?>

## Changes

- <What changed and why>
- <Configuration, migration, or architecture impact, if applicable>

## Verification

| Check | Actual result |
| --- | --- |
| <Command or manual workflow> | <Passed, failed, or skipped with reason> |

## Rollout and rollback

<Required deployment or rollback steps, if applicable>

## Review notes

<Known limitations, open questions, or decisions the reviewer should check>
```

For local runtime changes, include actual Compose startup and health output. For an instructor-to-student workflow change, include the smoke result from `python3 tests/smoke.py`, or `wsl --exec python3 tests/smoke.py` from Windows PowerShell.

## Merge and close out

1. Use **Create a merge commit** when merging. The previous guideline also allows rebase merge. Keep individual commits visible and avoid squash merges and force-pushes.
2. Record any architecture decision and follow-up in the pull request.
3. Sync your local `main` for the next change with `git switch main` followed by `git pull --ff-only origin main`.

**Merge commit message template**

```text
Merge <branch-name> into main

<One sentence describing what the change delivers.>
PR: <pull request URL>
Verification: <check and actual result>
```
