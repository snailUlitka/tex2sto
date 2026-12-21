# Version 2.2 release record

## Scope

Version 2.2.0 adds best-effort CLI update notifications for published stable
GitHub releases. The `--no-update-check` flag skips the request; failed checks
and the one-second startup deadline preserve command behavior. The update
notice is independent of strict document validation.

The release also completes the `"6132-6133"` practice-template alias removal
announced in 2.1.2. Existing projects must select `"nir-master"` explicitly.
The dialect and configuration MCP resource URIs remain at `v2`. The release
is based on 2.1.4 and retains its DOCX rendering behavior, toolchain pins, and
locked third-party dependencies. PDF remains an experimental preview.

## Validation and release assets

On 2026-12-21, the complete macOS suite passed 207 tests using Python 3.12.11,
Pandoc 3.11, and LuaLaTeX from TeX Live 2026. Ruff, the lockfile consistency
check, the three strict example checks and DOCX builds, and local package
construction passed. The release changes neither the DOCX renderer nor Word
fields. This validation does not establish a new Word compatibility claim.

The release CI verifies the pinned Linux image and produces the wheel and
source archive. Use the commit-scoped CI distribution and accompany its two
archives with `SHA256SUMS` for GitHub publication.
