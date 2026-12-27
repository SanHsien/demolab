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


def load_nb3():
    spec = importlib.util.spec_from_file_location("nb3", ROOT / "skills/research-visuals/scripts/nb3.py")
    nb3 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(nb3)
    return nb3


def mock_nb3_response(nb3, monkeypatch, content) -> None:
    reply = json.dumps({"steps": [{"type": "model_output", "content": content}]}).encode()
    monkeypatch.setattr(nb3.urllib.request, "urlopen", lambda *args, **kwargs: io.BytesIO(reply))
    monkeypatch.setenv("GEMINI_API_KEY", "placeholder-not-a-key")


def test_nb3_keeps_every_svg_of_one_response(tmp_path, monkeypatch) -> None:
    nb3 = load_nb3()
    images = [("image/svg+xml", b"<svg>1</svg>"), ("image/svg+xml", b"<svg>2</svg>"), ("image/png", b"png")]
    content = [
        {"type": "image", "mime_type": mime, "data": base64.b64encode(data).decode()} for mime, data in images
    ]
    mock_nb3_response(nb3, monkeypatch, content)
    monkeypatch.setattr(sys, "argv", ["nb3.py", "svg", "--prompt", "x", "--out", str(tmp_path / "art.svg")])

    nb3.main()

    assert {path.name: path.read_bytes() for path in tmp_path.iterdir()} == {
        "art.svg": b"<svg>1</svg>",
        "art_2.svg": b"<svg>2</svg>",
        "art.png": b"png",
    }


@pytest.mark.parametrize("bad_data", ["", "%%%not-base64%%%", None])
def test_nb3_rejects_bad_image_before_writing(bad_data, tmp_path, monkeypatch) -> None:
    nb3 = load_nb3()
    output = tmp_path / "new" / "art.svg"
    content = [
        {"type": "image", "mime_type": "image/svg+xml", "data": base64.b64encode(b"new").decode()},
        {"type": "image", "mime_type": "image/svg+xml", "data": bad_data},
    ]
    mock_nb3_response(nb3, monkeypatch, content)
    monkeypatch.setattr(sys, "argv", ["nb3.py", "svg", "--prompt", "x", "--out", str(output)])

    with pytest.raises(SystemExit, match="base64"):
        nb3.main()

    assert not output.exists()
    assert not output.parent.exists()


def test_nb3_rejects_existing_explicit_output_before_api_call(tmp_path, monkeypatch) -> None:
    nb3 = load_nb3()
    output = tmp_path / "art.png"
    output.write_bytes(b"keep me")
    calls = []
    monkeypatch.setattr(nb3.urllib.request, "urlopen", lambda *args, **kwargs: calls.append(True))
    monkeypatch.setenv("GEMINI_API_KEY", "placeholder-not-a-key")
    monkeypatch.setattr(sys, "argv", ["nb3.py", "generate", "--prompt", "x", "--out", str(output)])

    with pytest.raises(SystemExit, match="already exists"):
        nb3.main()

    assert calls == []
    assert output.read_bytes() == b"keep me"


def test_nb3_validates_all_destinations_before_writing(tmp_path, monkeypatch) -> None:
    nb3 = load_nb3()
    existing = tmp_path / "art_2.svg"
    existing.write_bytes(b"keep me")
    content = [
        {"type": "image", "mime_type": "image/svg+xml", "data": base64.b64encode(b"one").decode()},
        {"type": "image", "mime_type": "image/svg+xml", "data": base64.b64encode(b"two").decode()},
    ]
    mock_nb3_response(nb3, monkeypatch, content)
    monkeypatch.setattr(sys, "argv", ["nb3.py", "svg", "--prompt", "x", "--out", str(tmp_path / "art.svg")])

    with pytest.raises(SystemExit, match="already exists"):
        nb3.main()

    assert not (tmp_path / "art.svg").exists()
    assert existing.read_bytes() == b"keep me"


def test_nb3_does_not_overwrite_on_repeated_execution(tmp_path, monkeypatch) -> None:
    nb3 = load_nb3()
    output = tmp_path / "art.png"
    content = [{"type": "image", "mime_type": "image/png", "data": base64.b64encode(b"one").decode()}]
    mock_nb3_response(nb3, monkeypatch, content)
    monkeypatch.setattr(sys, "argv", ["nb3.py", "generate", "--prompt", "x", "--out", str(output)])

    nb3.main()
    with pytest.raises(SystemExit, match="already exists"):
        nb3.main()

    assert output.read_bytes() == b"one"


def test_nb3_rejects_input_alias_before_api_call(tmp_path, monkeypatch) -> None:
    nb3 = load_nb3()
    input_path = tmp_path / "source.png"
    input_path.write_bytes(b"source")
    calls = []
    monkeypatch.setattr(nb3.urllib.request, "urlopen", lambda *args, **kwargs: calls.append(True))
    monkeypatch.setenv("GEMINI_API_KEY", "placeholder-not-a-key")
    output_alias = tmp_path / "nested" / ".." / "source.png"
    monkeypatch.setattr(sys, "argv", [
        "nb3.py", "restyle", "--prompt", "x", "--input", str(input_path), "--out", str(output_alias),
    ])

    with pytest.raises(SystemExit, match="input"):
        nb3.main()

    assert calls == []
    assert input_path.read_bytes() == b"source"


def test_nb3_rejects_mask_alias_before_api_call(tmp_path, monkeypatch) -> None:
    nb3 = load_nb3()
    input_path = tmp_path / "source.png"
    mask_path = tmp_path / "mask.png"
    input_path.write_bytes(b"source")
    mask_path.write_bytes(b"mask")
    calls = []
    monkeypatch.setattr(nb3.urllib.request, "urlopen", lambda *args, **kwargs: calls.append(True))
    monkeypatch.setenv("GEMINI_API_KEY", "placeholder-not-a-key")
    output_alias = tmp_path / "nested" / ".." / "mask.png"
    monkeypatch.setattr(sys, "argv", [
        "nb3.py", "restyle", "--prompt", "x", "--input", str(input_path), "--mask", str(mask_path),
        "--out", str(output_alias),
    ])

    with pytest.raises(SystemExit, match="mask"):
        nb3.main()

    assert calls == []
    assert mask_path.read_bytes() == b"mask"


def test_nb3_cleans_first_output_when_second_write_fails(tmp_path, monkeypatch) -> None:
    nb3 = load_nb3()
    output = tmp_path / "art.png"
    second = tmp_path / "art_2.png"
    content = [
        {"type": "image", "mime_type": "image/png", "data": base64.b64encode(b"one").decode()},
        {"type": "image", "mime_type": "image/png", "data": base64.b64encode(b"two").decode()},
    ]
    mock_nb3_response(nb3, monkeypatch, content)
    original_open = Path.open

    def open_with_failure(path, *args, **kwargs):
        if path == second:
            raise OSError("simulated disk full")
        return original_open(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", open_with_failure)
    monkeypatch.setattr(sys, "argv", ["nb3.py", "generate", "--prompt", "x", "--out", str(output)])

    with pytest.raises(SystemExit, match="Unable to write image output"):
        nb3.main()

    assert not output.exists()
    assert not second.exists()


def test_nb3_reports_cleanup_failure_path(tmp_path, monkeypatch) -> None:
    nb3 = load_nb3()
    first = tmp_path / "one.png"
    second = tmp_path / "two.png"
    original_open = Path.open
    original_unlink = Path.unlink

    def open_with_failure(path, *args, **kwargs):
        if path == second:
            raise OSError("simulated disk full")
        return original_open(path, *args, **kwargs)

    def unlink_with_failure(path, *args, **kwargs):
        if path == first:
            raise OSError("simulated lock")
        return original_unlink(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", open_with_failure)
    monkeypatch.setattr(Path, "unlink", unlink_with_failure)

    with pytest.raises(SystemExit) as error:
        nb3._write_outputs([(first, b"one"), (second, b"two")])

    assert str(first) in str(error.value)
    assert first.exists()
