# Validation Strategy

## Compliance Boundary

The validator enforces syntax, metadata, structure, references, source order,
and layout-related rules that are deterministic before rendering. Conservative
warnings flag prose patterns with plausible legitimate exceptions.

The program does not judge claims, novelty, terminology, grammar, or other
semantic writing requirements. Those remain human-review items.

## Diagnostics

Errors stop a build. Implemented error families cover unknown syntax, math
commands outside math, unsafe or cyclic `\input`, missing assets, metadata,
structural order, heading form, duplicate or unresolved references, object
labels and first references, table headers and empty cells, appendix order,
symbol-explanation placement, and kind-specific structured bibliography fields.

Warnings cover abstract length, unused sources, and conservative prose patterns:
detached signs, numeric minus, digits one through nine without a unit, breakable
number-unit spaces, and decimal points in Russian prose. `--strict` promotes
warnings to errors. `% tex2sto: ignore=CODE[,CODE]` suppresses listed warnings
only on the next non-comment content line.

`T2S-W401` flags multiplication written with `\cdot`, literal `·`, `⋅`, `∙`,
`*`, or `•` in supported math spans, including abstract math. The project
convention permits juxtaposition or `\times` (`×`). Detection skips comments
and verbatim content, reports the
operator's line once per line even in nested math, and honors next-line warning
suppression. Decimal points and ellipsis commands do not trigger this warning.

Document diagnostics are English and carry stable `T2S-E...` or `T2S-W...`
identifiers. The separate CLI update notice is informational and has no
effect on strict mode, exit codes, or stdout.

## Automated Checks

Run from the repository root:

```sh
uv run ruff check .
uv run pytest
uv run tex2sto check examples/master-thesis/main.tex --strict --no-update-check
uv run tex2sto check examples/lab-report/main.tex --strict --no-update-check
uv run tex2sto build examples/master-thesis/main.tex -o build/example --no-update-check
uv run tex2sto build examples/lab-report/main.tex -o build/lab-report --no-update-check
uv build
docker build --platform linux/amd64 -t tex2sto:ci .
git diff --check
```

The pytest suite includes positive and negative dialect fixtures, numbering and
transformation checks, real DOCX construction, OOXML assertions, and preliminary
PDF construction checks. Tests requiring an external renderer skip when that
renderer is absent. Mandatory PDF renderer coverage in CI is deferred beyond release 2.0;
the CI release gate must build the Docker image successfully.

Update-check fixtures replace the HTTPS request with controlled responses and
verify numeric stable version comparison, malformed data, connectivity and
HTTP failures, the startup deadline, and a fresh check for each working CLI
command. They exercise opt-out flags before and after the subcommand and verify
that informational invocations never make a request. The CI example checks
and builds opt out of update checking to stay independent of GitHub.

MCP tests check tool and resource discovery, the full dialect resource against
`docs/dialect.md`, stdio startup, a real DOCX build with numbering overrides,
warning delivery, strict validation failure, and absence of output after a
validation error. Distribution inspection must confirm the dialect resource is
present in the wheel.

Laboratory fixtures cover the required and optional `\labtitle` fields,
comments and escaped literal text, unknown/duplicate/empty/malformed values,
placement, duplicate declarations, mixed thesis metadata, and optional
introduction/conclusion ordering. DOCX checks cover covers with and without
a variant, editable participant paragraphs, the city/year first-page footer,
the ordinary page-number footer, and absence of thesis front matter and extra
leading page breaks. The PDF lowering must escape normalized plain-text fields
and select the laboratory cover without thesis front matter.

## Structural Output Gates

DOCX tests inspect selected OOXML rather than snapshotting the binary:

- A4 portrait page size and 30/15/20/20 mm margins;
- explicit `Tex2Sto ...` styles and editable body structures;
- real paragraphs for title details and assignment fields, with soft line breaks
  limited to intentionally single-paragraph structures;
- native OMML equations with profile numbering;
- symbol explanations with a non-indented first line, 1.25 cm indents on all
  subsequent lines, and preserved inline OMML;
- bookmarks, `NUMPAGES`, and one native `TOC` enclosing the cached entries and
  their nested `PAGEREF` fields in practice and thesis DOCX files;
- fully inflected quantities in the `nir-master` abstract and a `NUMPAGES`
  field with a nonnumeric placeholder and explicit refresh after layout;
- equal signature name positions on both `nir-master` forms, with native
  paragraph borders and a centered caption beneath each assignment line;
- the supplied `nir-master` article and book bibliography formats, including
  an editable DOI hyperlink with its original target;
- outline levels and styles for numbered and structural contents entries,
  including the appendix label and the separate title paragraph;
- Russian list formats;
- media relationships;
- content-weighted table-grid widths;
- separate longtable segments, explicit page breaks, repeating headers, and
  visible continuation labels without renderer markers.

Existing PDF tests verify a real PDF header, A4 dimensions, selected structural
content, appendices, and longtable continuation text. They exercise the preview
implementation but are not a v1 release gate.

## Visual and Manual Gates

After DOCX renderer changes, render DOCX with the workspace `render_docx.py`
helper. Inspect all pages of the representative example, with special attention
to title and assignment pages, contents, section page breaks, float order,
equations, split tables, bibliography, and appendices.
Also inspect both pages of the laboratory example and a cover without a
variant, checking course/name wrapping, the bottom city/year, and the first
body page's number. Long-field examples must not collide with the footer.

Build and render both practice forms. Compare the `nir-master` cover and assignment
with the department template. Check a multipage matrix for repeated headings,
separate paragraphs within cells, readable wrapping with long supervisor
details, signature captions, and the transition to the abstract. Compare the
initials and signing lines for a short and a long surname on both forms.

Before claiming a release compatible with Word, open the representative DOCX
in a current Microsoft Word for macOS build, update all fields, and verify
styles, editability, contents, equation layout, explicit table continuations,
and pagination. The V1 representative document passed this gate after replacing
the non-working repeated-row conditional field with explicit table segments.
On copies of the practice and thesis examples, add a heading using a supported
outline level, rename another, and remove a third. Use Word's **Update entire
table** command. Confirm that the changed entries, hyperlinks, and page numbers
are correct and that front matter and the appendix title are excluded. Update
again if the new contents changes pagination.
Match the research abstract's updated page count to the repaginated document
in Word. Configuration tests verify that the former alias is rejected in 2.2.0 and
that the `nir-master` name is accepted, including in strict mode.

## Dependency Upgrade Gate

Pandoc, TeX Live, Python, uv, and Python dependencies are pinned. A v1 dependency
upgrade must update version records and lock material, pass every automated
command, regenerate and inspect the DOCX, receive Word field verification when
DOCX changes, and record intentional output differences. PDF visual and CI
upgrade gates remain deferred beyond version 2.0.

## Version 2.0 additions

Run strict checks and builds for `examples/practice-report/main.tex` in addition
to the established examples. Configuration fixtures cover empty/absent files,
unknown keys, invalid types/ranges/dates, override precedence, explicit files,
terminology placement, and practice form selection. Practice fixtures cover
missing/mixed/misplaced metadata, required assignment rows, plain-text cell
paragraphs, both covers, repeated headers, styles, and page footers. Check
numbered equations following unnumbered
ones, immediate symbol explanations, generated punctuation, list geometry,
table spacing, and continuation borders. Check page limits on actual rendered
PDFs, both boundaries, absent limits, failure to parse a PDF, and strict mode.
MCP must share settings, expose both dialect and configuration references, and
report post-render warnings through `check_pages`.

The release remains DOCX-focused. Existing PDF preview tests are retained; the
previous roadmap's v2 PDF conformance gate is deferred beyond release 2.0.

## Version 2.1 release verification

CI also installs the frozen development dependencies inside the pinned image
and runs the DOCX tests there. Only the optional PDF construction test is
deselected. The wheel, source distribution, and three strict DOCX example
builds are retained as a commit-scoped GitHub Actions artifact for release QA.
See [release-2.1.md](release-2.1.md) for scope and acceptance evidence.
