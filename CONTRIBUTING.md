# Contributing to BGMI ScoreBot

Thanks for your interest in contributing. This guide explains how to set up the project, pick a task, and submit your work.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Ways to Contribute](#ways-to-contribute)
- [Finding Something to Work On](#finding-something-to-work-on)
- [Development Setup](#development-setup)
- [Branch and Commit Rules](#branch-and-commit-rules)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Submitting a Pull Request](#submitting-a-pull-request)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Features](#suggesting-features)
- [Security and Secrets](#security-and-secrets)

---

## Code of Conduct

Be respectful and constructive. Give feedback on the code, not the person. Harassment or discrimination of any kind is not tolerated.

---

## Ways to Contribute

- Fix bugs or improve extraction accuracy
- Add features from the roadmap
- Improve tests and the screenshot dataset
- Improve documentation

---

## Finding Something to Work On

1. Open the [Issues](../../issues) tab or the project board.
2. Look at the labels:

| Label | Meaning |
|---|---|
| `good first issue` | Good for newcomers |
| `difficulty: easy` / `medium` / `hard` | Expected effort |
| `vision`, `logic`, `agent`, `integration`, `langgraph`, `output` | Area of the project |
| `bug`, `feature`, `testing`, `chore`, `documentation` | Type of work |
| `priority: low` to `critical` | How urgent it is |

3. **Comment on the issue** to claim it before you start, so work is not duplicated.
4. Check the **Depends on** section of the issue. Some tasks need others to be finished first.

Want to work on something that has no issue? Open one first and wait for feedback.

---

## Development Setup

1. **Fork** the repository and clone your fork:

```bash
git clone https://github.com/YOUR-USERNAME/bgmi-scorebot.git
cd bgmi-scorebot
```

2. **Add the original repo as `upstream`:**

```bash
git remote add upstream https://github.com/ORIGINAL-OWNER/bgmi-scorebot.git
```

3. **Create a virtual environment:**

```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

4. **Install dependencies:**

```bash
pip install -r requirements.txt
```

5. **Set up environment variables:** copy `.env.example` to `.env` and fill in your own test keys. Use a **separate test Discord server and a test Google Sheet**, never the live ones.

---

## Branch and Commit Rules

### Branches

Never work on `main`. Create a branch from the latest `main`:

```bash
git checkout main
git pull upstream main
git checkout -b <type>/<short-description>
```

Branch name examples:

- `feature/screenshot-merge`
- `fix/roster-match-threshold`
- `docs/update-readme`
- `test/points-edge-cases`

### Commits

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>: <short summary in present tense>
```

| Type | Use for |
|---|---|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation only |
| `test` | Adding or fixing tests |
| `refactor` | Code change that does not alter behavior |
| `chore` | Tooling, config, dependencies |

Examples:

```
feat: add fuzzy roster matching with configurable threshold
fix: handle duplicate ranks in validation
test: add edge cases for tied kills
```

Keep each commit focused on one change.

---

## Coding Standards

- **Language:** Python 3.11+
- **Style:** follow PEP 8; the project uses `ruff` for linting and formatting
- **Type hints:** required on all public functions
- **Data models:** use the shared Pydantic models for match data. Do not invent new JSON shapes (see `docs/schema.md`)
- **Points logic must stay deterministic.** Do not use an LLM for validation or points calculation
- **Configuration over hard-coding:** points, thresholds, and retry limits live in `config/` or `.env`
- **Logging:** use the `logging` module, not `print`
- **Keep functions small** and give them clear names
- **Comment the why, not the what**

Run before every commit:

```bash
ruff check .
ruff format .
```

---

## Testing

All changes must pass the tests:

```bash
pytest
```

Rules:

- New features need tests. Bug fixes need a test that fails before the fix.
- Logic changes (matching, validation, points) must cover edge cases: ties, zero kills, missing team, duplicate rank, unknown player.
- Do not call real paid APIs in unit tests. Mock the vision model and Google Sheets.
- If you change extraction prompts or the vision pipeline, run the evaluation and include the accuracy numbers in your PR:

```bash
python -m vision.evaluate
```

### Adding Screenshots to the Dataset

Place each match in `dataset/<match_id>/images/` with the correct answer in `dataset/<match_id>/answer.json`. Before adding:

- Remove or blur any personal information that is not part of the game result
- Only add screenshots you are allowed to share

---

## Submitting a Pull Request

1. Sync with upstream and make sure tests pass:

```bash
git fetch upstream
git rebase upstream/main
pytest
ruff check .
```

2. Push your branch:

```bash
git push origin <your-branch>
```

3. Open a pull request against `main` using this format.

**Title:** `feat: add multi-screenshot merge`

**Description:**

```markdown
## Description
What this PR does and why.

## Related Issue
Closes #2

## Changes Made
- ...

## How to Test
1. ...

## Checklist
- [ ] Tests added or updated and passing
- [ ] `ruff check .` passes
- [ ] Docs updated if needed
- [ ] No secrets or `.env` files included
- [ ] PR covers one issue only
```

### Review Process

- One PR should solve one issue. Keep it small.
- A maintainer will review it. Address comments by pushing new commits to the same branch.
- Use a **draft PR** if the work is not ready yet.
- Once approved, the PR is merged and the linked issue closes automatically.

---

## Reporting Bugs

Open an issue using this format:

**Title:** `[Bug] Short, specific description`

```markdown
## Description

## Steps to Reproduce
1.
2.

## Expected Behavior

## Actual Behavior

## Environment
- OS:
- Python version:
- Branch / commit:

## Logs / Screenshots
```

For extraction bugs, attach the screenshot (hide private info), the extracted JSON, and the correct values.

---

## Suggesting Features

Open an issue titled `[Feature] ...` with:

- **Summary:** what you want
- **Motivation:** the problem it solves
- **Proposed solution:** how it could work
- **Acceptance criteria:** how we know it is done

---

## Security and Secrets

- **Never commit** `.env`, tokens, API keys, or `credentials/` files.
- If you accidentally commit a secret, **revoke it immediately** and tell a maintainer. Deleting the commit is not enough.
- Report security problems privately to the maintainer instead of opening a public issue.

---

Thank you for helping improve the project!
