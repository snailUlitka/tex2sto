"""Split abbreviated names used in SSAU document forms."""

import re

_INITIAL = r"[^\W\d_]\.(?:-[^\W\d_]\.)*"
_INITIALS = rf"(?:{_INITIAL}\s*)+"
_SURNAME_FIRST = re.compile(rf"(?P<surname>.+?)(?:,\s*|\s+)(?P<initials>{_INITIALS})")
_INITIALS_FIRST = re.compile(rf"(?P<initials>{_INITIALS})\s+(?P<surname>.+)")


def split_abbreviated_name(value: str) -> tuple[str, str]:
    match = _SURNAME_FIRST.fullmatch(value) or _INITIALS_FIRST.fullmatch(value)
    if match is None:
        return value, ""
    return match["surname"].strip(), match["initials"].strip()
