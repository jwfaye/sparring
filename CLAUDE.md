# Sparring: agent instructions

Sparring is a local, single-user training app for data science and ML engineering interviews: pandas and SQL
exercises run in the browser (Pyodide in a Web Worker, CodeMirror), a multiple-choice quiz, and an interview mode
whose answers are graded by Claude (`backend/grader.py`) or saved offline in a per-profile SQLite database. A small
Python server (`server.py`, command `sparring`) serves `app/` and a JSON API; the banks live in `bank/`.

The rules every project shares (language, git, commit format, code style, tests, method) are in
`~/.claude/CLAUDE.md`. This file holds only what is specific to Sparring and wins where it says otherwise.
`CONTRIBUTING.md` is the human-facing version of the workflow; keep both in agreement.

## Environment
- Two virtual environments. `.venv-check/` is the only one used for validation (lint, types, tests, bank checkers):
  its `check` extra pins `pandas==2.2.3` and `numpy==2.0.2`, the versions Pyodide 0.27.7 ships. Never bump them,
  here or in a Dependabot pull request (`.github/dependabot.yml` ignores them). `.venv/` is not for validation.
- The pre-commit hook must be installed (`.venv-check/bin/pre-commit install`). It runs the file checks, ruff
  (lint and format), mypy and eslint, as CI does. Let it run; a failure is fixed, never bypassed.

## Commands
Run from the project root:

```bash
.venv-check/bin/python -m pip install -e ".[check,dev]"
.venv-check/bin/pre-commit install
.venv-check/bin/ruff check . && .venv-check/bin/ruff format --check .
.venv-check/bin/python -m mypy .
.venv-check/bin/python -m pytest -q --cov --cov-report=term-missing
npm ci && npm run lint
.venv-check/bin/python -m pip install -e ".[e2e]" && .venv-check/bin/python -m playwright install chromium
.venv-check/bin/python -m pytest -q -m e2e tests/e2e
.venv-check/bin/python -m tools.check_bank
.venv-check/bin/python server.py
```

- Coverage fails under 65 % (`fail_under` in `pyproject.toml`); the browser suite is excluded by `addopts` and
  runs only with `-m e2e`.
- Scripts in `tools/` are a package: always `python -m tools.<name>` (`check_bank`, `check_qcm`, `check_theory`,
  `add_exercises`, `add_qcm`, `add_theory_grids`, `theory_pending`, `import_grades`, `grade_pending`,
  `import_theory_questions`), never `python tools/<name>.py`.
- The server listens on `127.0.0.1:8765` by default (`config.json`). Open it with `?profile=test` when trying a
  change by hand.

## Workflow
- Spec first: every change starts from `docs/specs/<date>_<SP-ID>_<slug>.md`, written from
  `docs/specs/_TEMPLATE.md`, and reaches `status: approved` with an empty Open Questions section before the code.
  Acceptance criteria name real test selectors (`tests/x.py::test_y`).
- Branch `<type>/<slug>` from an up-to-date `main`, one pull request to `main`, squash-merged. The pull request
  title is the commit header; its body and every commit body end with `Spec: <SP-ID>`.
- The owner merges, tags and releases. Agents never merge, tag, close or comment on a pull request, Dependabot's
  included. After each delivered step, explain how to test it, then stop and wait for the owner's go-ahead.
- `CHANGELOG.md`: one line per user-visible change under `[Unreleased]`, in the matching subsection, ending with
  the pull request number, for example `(#28)`. No line for a change the user cannot see.
- `gh pr edit` fails on this repository; edit a pull request with
  `gh api -X PATCH repos/jwfaye/sparring/pulls/<N> -f title=... -f body=...`.
- Review loop once the pull request is open: `repoach review pr <N> --dry-run`, then `repoach review gate <N>`.
  Fix every real finding in a new commit, push, and run both again until the gate passes. The gate grades the union
  of the acceptance selectors of the spec on `main` and in the pull request: never rename an acceptance test in the
  pull request that re-points it.
- Required checks: `test` (summarizing `unit (3.12)` and `unit (3.13)`), `js` and `e2e`, in branch protection and
  in `[auto_merge].required_checks` of `repoach.toml`. `tests/test_ci_config.py` checks the invariants of
  `.github/workflows/ci.yml`, `.github/dependabot.yml`, `.pre-commit-config.yaml` and the coverage floor: change
  them together.

## Safety and data
- The server has no authentication: it stays on a loopback address. Never bind it elsewhere.
- `data/` (answers, per-profile databases) and `.env` never reach a commit. The API key is read from the
  environment only.
- `tools/sources/` holds imported source documents, kept verbatim and excluded from lint and format: leave it
  untouched.
- Browser testing uses only the `test` profile (`?profile=test`) or the `e2e` profile of the browser suite, never
  the owner's default profile. The theme key `tt.theme` in `localStorage` is global, not per profile: remove it
  after a browser test.
- An exercise statement never reveals the method or the trap; those go in its `hints` field.

## Traps
- A shell command that runs `pkill -f` or `pgrep -f` must not contain the text `python server.py` anywhere, heredoc
  included: the pattern matches the shell itself, which kills itself (exit 144).
- Pyodide does not load `sqlite3` by default: the worker loads it explicitly with
  `pyodide.loadPackage(['numpy', 'pandas', 'sqlite3'])` (`app/js/py-worker.js`).
