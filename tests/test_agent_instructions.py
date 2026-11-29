"""The agent instruction file, the commit types and the repoach required checks (SP-AGENT-RULES)."""

import os
import re
import tomllib

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLAUDE_MD = os.path.join(ROOT, "CLAUDE.md")
TEMPLATE = os.path.join(ROOT, "docs", "specs", "_TEMPLATE.md")
CONTRIBUTING = os.path.join(ROOT, "CONTRIBUTING.md")
REPOACH = os.path.join(ROOT, "repoach.toml")
WORKFLOW = os.path.join(ROOT, ".github", "workflows", "ci.yml")
BUDGET_BYTES = 20000
SHARED_TYPES = ["feat", "fix", "perf", "refactor", "docs", "test", "build", "ci", "chore", "style", "revert"]
FOREIGN = re.compile(r"ferova|sharp[-_ ]agent|SHARP_|SP-SPEC-TEMPLATE|SP-SPEC-GATE", re.IGNORECASE)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def test_claude_md_within_budget():
    assert os.path.isfile(CLAUDE_MD)
    assert os.path.getsize(CLAUDE_MD) <= BUDGET_BYTES


def test_no_foreign_project_traces():
    for path in (CLAUDE_MD, TEMPLATE):
        assert FOREIGN.findall(read(path)) == [], path
    assert re.search(r"^provides_to: \[\]", read(TEMPLATE), re.MULTILINE)


def test_contributing_lists_the_shared_commit_types():
    match = re.search(r"Types in use: (.+?)\. ", read(CONTRIBUTING), re.DOTALL)
    assert match
    assert re.findall(r"`([a-z]+)`", match.group(1)) == SHARED_TYPES


def test_repoach_requires_the_protected_checks():
    with open(REPOACH, "rb") as fh:
        required = tomllib.load(fh)["auto_merge"]["required_checks"]
    with open(WORKFLOW, encoding="utf-8") as fh:
        jobs = yaml.safe_load(fh)["jobs"]
    assert required == ["test", "js", "e2e"]
    assert set(required) <= set(jobs)
