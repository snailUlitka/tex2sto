"""Best-effort checks for published tex2sto updates."""

from __future__ import annotations

import json
import re
from queue import Empty, Queue
from threading import Thread
from urllib.request import Request, urlopen

RELEASES_URL = "https://github.com/snailUlitka/tex2sto/releases/latest"
_API_URL = "https://api.github.com/repos/snailUlitka/tex2sto/releases/latest"
_TIMEOUT = 1.0


def _parse_version(value: str) -> tuple[int, ...] | None:
    if not re.fullmatch(r"v?[0-9]+\.[0-9]+\.[0-9]+", value):
        return None
    return tuple(int(part) for part in value.removeprefix("v").split("."))


def _fetch_update(installed_version: str) -> str | None:
    installed = _parse_version(installed_version)
    if installed is None:
        return None
    request = Request(
        _API_URL,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "tex2sto"},
    )
    with urlopen(request, timeout=_TIMEOUT) as response:
        release = json.load(response)
    if not isinstance(release, dict) or not isinstance(release.get("tag_name"), str):
        return None
    tag = release["tag_name"]
    latest = _parse_version(tag)
    if latest is not None and latest > installed:
        return tag.removeprefix("v")
    return None


def available_update(installed_version: str) -> str | None:
    """Return a newer stable version within the CLI's startup time budget."""
    result: Queue[str | None] = Queue(maxsize=1)

    def check() -> None:
        try:
            latest = _fetch_update(installed_version)
        except Exception:
            # The optional check must never interfere with the requested command.
            latest = None
        result.put(latest)

    # Socket timeouts alone cannot bound DNS resolution or the entire response.
    # A daemon thread also lets the process exit if the request is still blocked.
    try:
        Thread(target=check, daemon=True).start()
        return result.get(timeout=_TIMEOUT)
    except (Empty, RuntimeError):
        return None
