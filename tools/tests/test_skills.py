"""The skills this fork ships stay loadable, and nb3.py keeps every image it is sent."""

from __future__ import annotations

import base64
import importlib.util
import io
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SKILLS = sorted((ROOT / "skills").glob("*/SKILL.md"))
# Antigravity loads only this many bytes of a skill's body and drops the rest without an error.
MAX_BODY_BYTES = 24_000


def split_frontmatter(text: str) -> tuple[str, str]:
    match = re.match(r"---\n(.*?)\n---\n(.*)", text, re.DOTALL)
    assert match, "SKILL.md must start with YAML frontmatter"
    return match.group(1), match.group(2)


def test_every_skill_directory_has_a_skill_file() -> None:
    directories = {path.name for path in (ROOT / "skills").iterdir() if path.is_dir()}
    assert directories == {path.parent.name for path in SKILLS}
    assert directories


@pytest.mark.parametrize("path", SKILLS, ids=lambda path: path.parent.name)
def test_skill_can_be_discovered_and_is_not_truncated(path: Path) -> None:
    frontmatter, body = split_frontmatter(path.read_text(encoding="utf-8"))
    assert re.search(rf"^name: {re.escape(path.parent.name)}$", frontmatter, re.MULTILINE)
    assert re.search(r"^description: *\S", frontmatter, re.MULTILINE)
    assert len(body.encode("utf-8")) < MAX_BODY_BYTES


@pytest.mark.parametrize("path", SKILLS, ids=lambda path: path.parent.name)
def test_files_a_skill_links_to_exist(path: Path) -> None:
    targets = re.findall(r"\]\((?!https?:|#|mailto:)([^)#\s]+)", path.read_text(encoding="utf-8"))
    # `<slug>` marks a file name the skill tells the agent to fill in, not a file in the repo.
    files = [target for target in targets if "<" not in target]
    assert [target for target in files if not (path.parent / target).exists()] == []


def test_nb3_keeps_every_svg_of_one_response(tmp_path, monkeypatch) -> None:
    spec = importlib.util.spec_from_file_location("nb3", ROOT / "skills/research-visuals/scripts/nb3.py")
    nb3 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(nb3)
    images = [("image/svg+xml", b"<svg>1</svg>"), ("image/svg+xml", b"<svg>2</svg>"), ("image/png", b"png")]
    content = [
        {"type": "image", "mime_type": mime, "data": base64.b64encode(data).decode()} for mime, data in images
    ]
    reply = json.dumps({"steps": [{"type": "model_output", "content": content}]}).encode()
    monkeypatch.setattr(nb3.urllib.request, "urlopen", lambda *args, **kwargs: io.BytesIO(reply))
    monkeypatch.setenv("GEMINI_API_KEY", "placeholder-not-a-key")
    monkeypatch.setattr(sys, "argv", ["nb3.py", "svg", "--prompt", "x", "--out", str(tmp_path / "art.svg")])

    nb3.main()

    assert {path.name: path.read_bytes() for path in tmp_path.iterdir()} == {
        "art.svg": b"<svg>1</svg>",
        "art_2.svg": b"<svg>2</svg>",
        "art.png": b"png",
    }
