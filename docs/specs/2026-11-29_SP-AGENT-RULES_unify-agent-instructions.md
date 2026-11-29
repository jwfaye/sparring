---
id: SP-AGENT-RULES
title: Unified agent instructions
version: 0.1
status: reviewed
author: agent
created: 2026-11-29
updated: 2026-11-29

owns:
  code: [CLAUDE.md, tests/test_agent_instructions.py]
  resources: []

depends_on: [SP-CI]
provides_to: []

constraints:
  claude_md_budget_bytes: 20000
  claude_md_target_bytes: 8000
---

# Unified agent instructions

## Intent
Give the coding agents working on Sparring one short project instruction file, `CLAUDE.md`, that holds only the
rules specific to this repository and points to the owner's global rules (`~/.claude/CLAUDE.md`) for the rest, and
remove from the repository the instruction leftovers that belong to another project. It exists so that every agent
starts from the same verified facts instead of a stale memory file or a rule copied from elsewhere.

## Context
Before this change the agent rules were spread over `CONTRIBUTING.md`, the Development section of `README.md` and a
private memory file outside the repository. The owner's global rules list eleven commit types
(`feat fix perf refactor docs test build ci chore style revert`); `CONTRIBUTING.md:13-14` listed a twelfth,
`security`. `docs/specs/_TEMPLATE.md:41` named `ferova arch graph`, a tool of another project, and its guidance
comments cited `SP-SPEC-TEMPLATE` and `SP-SPEC-GATE`, specs that do not exist in this repository. `repoach.toml`
declared `[auto_merge].required_checks = ["test"]`, while branch protection on `main` requires `test`, `js` and
`e2e` (`gh api repos/jwfaye/sparring/branches/main/protection --jq .required_status_checks.contexts`); repoach reads
that key as the check names the merge waits on, defaulting to every job of the `CI` workflow.

## Goals
- G1: `CLAUDE.md` exists at the root, in English, under 8 000 bytes, within the 20 000-byte budget of `/dream`.
- G2: `CLAUDE.md` holds only Sparring-specific rules, each verified against the repository, and points to
  `~/.claude/CLAUDE.md` for the shared ones.
- G3: `CONTRIBUTING.md` lists the eleven shared commit types; a security fix is `fix(security)`.
- G4: `docs/specs/_TEMPLATE.md` and `CLAUDE.md` carry no trace of another project.
- G5: `repoach.toml` requires the same checks as branch protection.

## Non-Goals
- NG1: no change to the application, the banks, the server or the CI workflow behavior.
- NG2: no rewrite of the legacy specs; they stay frozen.
- NG3: no changelog entry: nothing user-visible changes.

## Assumptions
- A1: the owner's global rules live in `~/.claude/CLAUDE.md` and are loaded by Claude Code in every project.
- A2: branch protection on `main` keeps requiring `test`, `js` and `e2e`, all three jobs of `.github/workflows/ci.yml`.

## Interface
Inputs: none at run time. `CLAUDE.md` is read by the agent at session start.

Outputs:
- `CLAUDE.md`: Markdown, sections Project, Environment, Commands, Workflow, Safety and data, Traps.

Errors: none.

## Behavior

### Nominal
An agent opening the repository reads `CLAUDE.md`, follows the global rules it points to, and uses the commands and
workflow it lists. `tests/test_agent_instructions.py` keeps the file within budget, free of foreign traces, the
commit type list of `CONTRIBUTING.md` equal to the shared one, and the repoach required checks equal to jobs of the
CI workflow.

### Edge cases
- A rule of `CLAUDE.md` contradicts the global file -> the project file wins, as the global file states.
- A new CI job becomes required by branch protection -> `repoach.toml` and the test are updated in the same change.

### Failure scenarios
- `CLAUDE.md` grows past the budget -> `test_claude_md_within_budget` fails.
- A foreign name reappears in the template or `CLAUDE.md` -> `test_no_foreign_project_traces` fails.

## Architecture Impact
- Adds dependency: SP-AGENT-RULES -> SP-CI (the required checks it names are the jobs SP-CI defines).
- New / changed coupling, cycles, or shared state: none.

## Diagram
N/A: a documentation change with no internal flow.

## Acceptance Criteria
- [ ] AC1: `CLAUDE.md` exists and is at most 20 000 bytes (target 8 000):
  `tests/test_agent_instructions.py::test_claude_md_within_budget`.
- [ ] AC2: neither `CLAUDE.md` nor `docs/specs/_TEMPLATE.md` mentions `ferova`, `sharp-agent`, `SHARP_`,
  `SP-SPEC-TEMPLATE` or `SP-SPEC-GATE`, and the template keeps `provides_to: []`:
  `tests/test_agent_instructions.py::test_no_foreign_project_traces`.
- [ ] AC3: the commit types listed in `CONTRIBUTING.md` are exactly the eleven shared types, without `security`:
  `tests/test_agent_instructions.py::test_contributing_lists_the_shared_commit_types`.
- [ ] AC4: `[auto_merge].required_checks` of `repoach.toml` is `test`, `js` and `e2e`, each a job of the `CI`
  workflow: `tests/test_agent_instructions.py::test_repoach_requires_the_protected_checks`.

## Open Questions
