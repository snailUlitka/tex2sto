from __future__ import annotations

import io
import json
from pathlib import Path
from threading import Event
from unittest.mock import Mock
from urllib.error import HTTPError, URLError

import pytest

from tex2sto import cli, updates
from tex2sto.diagnostics import DiagnosticBag


@pytest.fixture
def release_request(monkeypatch: pytest.MonkeyPatch) -> Mock:
    request = Mock(side_effect=lambda *a, **k: io.BytesIO(b'{"tag_name": "v2.2.0"}'))
    monkeypatch.setattr(updates, "urlopen", request)
    monkeypatch.setattr(cli, "__version__", "2.1.0")
    return request


@pytest.mark.parametrize(
    "tag,expected",
    [
        ("v2.1.10", "2.1.10"),
        ("2.2.0", "2.2.0"),
        ("v3.0.0", "3.0.0"),
        ("v2.1.9", None),
        ("v2.1.8", None),
        ("v2.2.0-rc.1", None),
        ("invalid", None),
        (None, None),
        (42, None),
    ],
)
def test_compare_stable_versions(monkeypatch: pytest.MonkeyPatch, tag, expected) -> None:
    response = io.BytesIO(json.dumps({"tag_name": tag}).encode())
    request = Mock(return_value=response)
    monkeypatch.setattr(updates, "urlopen", request)
    assert updates.available_update("2.1.9") == expected
    request.assert_called_once()
    args, kwargs = request.call_args
    assert args[0].full_url == "https://api.github.com/repos/snailUlitka/tex2sto/releases/latest"
    assert kwargs["timeout"] == 1.0


@pytest.mark.parametrize("body", [b"", b"not JSON", b"\xff", b"[]", b"{}"])
def test_invalid_release_response(monkeypatch: pytest.MonkeyPatch, body: bytes) -> None:
    monkeypatch.setattr(updates, "urlopen", Mock(return_value=io.BytesIO(body)))
    assert updates.available_update("2.1.0") is None


@pytest.mark.parametrize(
    "error",
    [
        URLError("offline"),
        TimeoutError(),
        HTTPError(updates.RELEASES_URL, 403, "rate limited", {}, None),
        HTTPError(updates.RELEASES_URL, 404, "no release", {}, None),
        HTTPError(updates.RELEASES_URL, 500, "server error", {}, None),
    ],
)
def test_failed_release_request_is_silent(
    monkeypatch: pytest.MonkeyPatch, project_dir: Path, capsys, error: Exception
) -> None:
    request = Mock(side_effect=error)
    monkeypatch.setattr(updates, "urlopen", request)
    assert cli.main(["check", str(project_dir / "main.tex"), "--strict"]) == 0
    assert capsys.readouterr() == ("", "")
    request.assert_called_once()


def test_check_stops_waiting_for_blocked_request(monkeypatch: pytest.MonkeyPatch) -> None:
    started = Event()
    release = Event()

    def blocked_request(*args, **kwargs):
        started.set()
        release.wait(timeout=5)
        return io.BytesIO(b'{"tag_name": "v2.2.0"}')

    monkeypatch.setattr(updates, "urlopen", blocked_request)
    monkeypatch.setattr(updates, "_TIMEOUT", 0.1)
    try:
        assert updates.available_update("2.1.0") is None
        assert started.is_set()
    finally:
        release.set()


@pytest.mark.parametrize("command", ["check", "build", "check-pages"])
def test_working_commands_check_each_time(
    command, project_dir: Path, release_request: Mock, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    output = project_dir / "main.docx"
    monkeypatch.setattr("tex2sto.build.build_project", lambda *a: (output,))
    monkeypatch.setattr(cli, "check_rendered_pages", lambda *a: (10, DiagnosticBag()))
    args = [command, str(project_dir / "main.tex"), "--strict"]
    if command == "check-pages":
        args.append(str(project_dir / "main.pdf"))
    expected_stdout = {"check": "", "build": f"{output}\n", "check-pages": "Rendered pages: 10\n"}
    for _ in range(2):
        assert cli.main(args) == 0
        out, err = capsys.readouterr()
        assert out == expected_stdout[command]
        assert err == (
            "warning: tex2sto 2.2.0 is available (installed: 2.1.0). "
            f"{updates.RELEASES_URL}\n"
        )
    assert release_request.call_count == 2


@pytest.mark.parametrize("command", ["check", "build", "check-pages"])
@pytest.mark.parametrize("before_command", [True, False])
def test_opt_out_skips_request(
    command, before_command: bool, tmp_path: Path, release_request: Mock, capsys
) -> None:
    args = [command, str(tmp_path / "missing.tex")]
    if command == "check-pages":
        args.append(str(tmp_path / "rendered.pdf"))
    args.insert(0 if before_command else len(args), "--no-update-check")
    assert cli.main(args) == 2
    out, err = capsys.readouterr()
    assert out == ""
    assert err.startswith("error:")
    assert "is available" not in err
    release_request.assert_not_called()


@pytest.mark.parametrize(
    "args,code",
    [
        (["--help"], 0),
        (["--version"], 0),
        (["check", "--help"], 0),
        (["check"], 2),
        (["unknown"], 2),
    ],
)
def test_information_and_invalid_arguments_skip_request(args, code, release_request: Mock) -> None:
    with pytest.raises(SystemExit) as exc:
        cli.main(args)
    assert exc.value.code == code
    release_request.assert_not_called()


def test_update_warning_preserves_command_errors(
    project_dir: Path, release_request: Mock, capsys
) -> None:
    master = project_dir / "main.tex"
    master.write_text(master.read_text().replace("x = y + 1", r"x = y \cdot 1"))
    assert cli.main(["check", str(master), "--strict"]) == 1
    out, err = capsys.readouterr()
    assert out == ""
    assert err.startswith("warning: tex2sto 2.2.0 is available")
    assert "error[T2S-W401]" in err
    assert cli.main(["check", str(project_dir / "missing.tex")]) == 2
    out, err = capsys.readouterr()
    assert out == ""
    assert err.startswith("warning: tex2sto 2.2.0 is available")
    assert "error:" in err
