from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_links
import check_upstream_updates as checker

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"


def test_maintained_documents_exist_and_their_links_resolve() -> None:
    problems = [
        f"{path}: {problem}"
        for path in check_links.iter_documents()
        for problem in check_links.check_document(path)
    ]
    assert problems == []


def test_both_readmes_link_each_other_and_name_the_upstream() -> None:
    zh = (ROOT / "README.md").read_text(encoding="utf-8")
    en = (ROOT / "README.en.md").read_text(encoding="utf-8")
    assert "README.en.md" in zh and "README.md" in en
    assert "google-gemini/demolab" in zh and "SanHsien" in en


def test_upstream_baseline_is_complete() -> None:
    baseline = checker.load_baseline()
    assert baseline["repo"] == "https://github.com/google-gemini/demolab.git"
    assert baseline["branch"] == "main"
    assert re.fullmatch(r"[0-9a-f]{40}", baseline["reviewed_through"])
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", baseline["reviewed_date"])
    assert isinstance(baseline["reviewed_pr_through"], int)
    assert isinstance(baseline["reviewed_issue_through"], int)


def test_upstream_check_is_scheduled_and_strict() -> None:
    workflow = (WORKFLOWS / "upstream-check.yml").read_text(encoding="utf-8")
    assert "cron:" in workflow and "--strict" in workflow


def test_workflows_run_on_windows_with_pinned_actions() -> None:
    for path in WORKFLOWS.glob("*.yml"):
        text = path.read_text(encoding="utf-8")
        assert set(re.findall(r"runs-on: (\S+)", text)) == {"windows-latest"}, path.name
        for action in re.findall(r"uses: (\S+)", text):
            assert re.search(r"@[0-9a-f]{40}$", action), f"{path.name}: {action}"
