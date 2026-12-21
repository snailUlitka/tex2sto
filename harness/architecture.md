# Current release scope

Version 2.1 retains the established DOCX pipeline with project configuration,
practice reports, layout corrections, and post-render checks. It adds the
user-selected formula conventions recorded in release-2.1.md. PDF remains
experimental in 2.1; its conformance work is deferred beyond this release.


## Design Principle

Use mature document technologies for conversion and custom code only for
dialect control, SSAU semantics, orchestration, validation, and narrow format
gaps. tex2sto is neither a general TeX engine nor a DOCX writer.

## Implemented Pipeline

```text
controlled .tex project
        |
        v
Python include expansion, metadata parsing, validation, and shared numbering
        |
        +--> Pandoc 3.11 --> Lua style filter --> reference.docx
        |                                      |
        |                                      v
        |                       focused python-docx OOXML patches --> DOCX
        |
        +--> SSAU LaTeX class --> LuaLaTeX / TeX Live 2026 --> experimental PDF
```

The renderers share source metadata, labels, citations, validation results, and
numbering decisions. DOCX is the supported release output. The PDF branch remains an
experimental preview until its independent conformance work is completed after release 2.0.

## Component Boundaries

### Python application

`src/tex2sto/cli.py` owns `check`, `build`, `check-pages`, exit codes, and CLI
options. After parsing a working command, it calls `src/tex2sto/updates.py` once
unless `--no-update-check` is set. The update module compares the installed
version with the latest stable GitHub release over an unauthenticated HTTPS
request. It uses no project data or persistent state. The CLI waits at most
one second for the result and silently skips failed checks. Update notices
go to stderr independently of document diagnostics and strict mode. Help,
version output, invalid arguments, and the MCP server do not check for updates.
`src/tex2sto/mcp_server.py` exposes a local stdio MCP server with a short dialect
guide, a full dialect resource, and a DOCX build tool. The build tool reuses the
same project loader, validator, `BuildOptions`, and renderer orchestration as the
CLI. The packaged dialect resource is kept identical to `docs/dialect.md` by a
test; MCP errors carry the existing diagnostic codes.
`dialect/` performs balanced-argument recognition and safe local `\input`
expansion without attempting to parse arbitrary LaTeX. `model/` stores the
document and builds deterministic object and citation indices. `validation/`
enforces the accepted syntax, metadata, structure, references, and conservative
prose warnings. `transform.py` lowers semantic commands into renderer input.

`\labtitle` is a single preamble declaration with a strict, balanced
`key={value}` grammar and plain-text values. It produces a separate `LabTitle`
model instead of overloading thesis metadata. The presence of that model
selects laboratory structural validation and front matter in both renderers.
`profiles/ssau/lab_title.py` owns the supplied laboratory cover's wording and
layout; common dialect code owns field parsing, multiplicity, and placement.

### DOCX path

Pandoc parses supported prose, headings, lists, tables, images, and math. The
`ssau.lua` filter assigns profile styles and the profile `reference.docx`
supplies A4 setup, margins, fonts, footer, and the `Tex2Sto ...` style family.

Focused Python post-processing adds the title and assignment pages with real
Word paragraphs for logically separate fields, abstract statistics, live
Word fields, bookmarks, editable equation rows with
symmetric side columns, Russian list numbering, repeating table rows, and
explicit continuation segments at validated `\tablebreak` points. Soft line
breaks are reserved for structures such as symbol explanations that must remain
within one paragraph. Table-grid widths are
balanced from visible cell content before a longtable is split. The processor
patches Pandoc output rather than constructing the package from scratch.

Practice and thesis DOCX files carry a single complex TOC field. The initial
result contains entries and nested page references formed from body headings at
outline levels 1–4. Word rebuilds the result from the heading styles and applies
its built-in TOC styles, which inherit the corresponding Tex2Sto styles.
Structural headings store sentence-case text and display uppercase through their
style. The appendix label carries outline level 1 and keeps its following title
paragraph with it. Front matter and the appendix title have no outline level.

The `Tex2Sto Symbols` style keeps the first line at the left margin and indents
all subsequent lines by 1.25 cm, including soft breaks and automatic wrapping.
It uses a 1.25 cm left indent with an equal hanging indent, preserving inline
OMML inside one editable paragraph. PDF lowering scopes the equivalent hanging
indent to the explanation paragraph.

The laboratory cover uses dedicated `Tex2Sto Lab ...` paragraph styles and
separate editable paragraphs for each participant field. Its city/year lives
in the first-page footer so wrapped names and course text do not move it.
The ordinary footer retains continuous page numbering from the second page.
A single break before the first body paragraph avoids an empty page between
the laboratory cover and a leading structural heading. Laboratory front matter
omits the thesis assignment, abstract, and contents.

### Experimental PDF path

LuaLaTeX receives lowered LaTeX directly. `tex2sto-ssau.cls` owns A4 geometry,
typography, structural pages, headings, lists, fixed object placement, longtable
continuations, equations, listings, and page numbering. The PDF path never
round-trips through DOCX or LibreOffice. Its current output is not part of the
v1 compatibility or conformance contract.

### QA-only rendering

LibreOffice is used only to render DOCX during visual QA. Poppler renders and
inspects PDF. Microsoft Word is the priority DOCX consumer and remains the
manual release gate for page and contents fields.

## Repository Shape

```text
src/tex2sto/
  cli.py
  updates.py
  mcp_server.py
  resources/dialect.md
  dialect/
  model/
  validation/
  renderers/
  profiles/ssau/
    pandoc/ssau.lua
    pandoc/reference.docx
    latex/tex2sto-ssau.cls
    toolchain.toml
tests/
examples/master-thesis/
docs/
harness/
Dockerfile
```

Package resources are shipped inside the Python wheel. Generated `build/` and
`dist/` artifacts are not source-controlled.

## Profile Boundary

`ssau` is the only V1 profile. Profile resources own university-specific page
layout and renderer behavior. The current Python validation rules are allowed
to be hardcoded while they are clearly SSAU-derived and covered by the profile
checklist. A general external university-profile schema remains deferred until a second
real standard exposes stable variation points. `tex2sto.toml` is a narrow project
configuration for the existing SSAU renderer, not an arbitrary layout schema.

### Project configuration and practice reports

`config.py` owns immutable validated settings and strict TOML loading. Discovery
uses the master source directory; explicit paths are supported. Defaults are
merged with TOML and then explicit CLI/MCP overrides. Relative configured output
paths use the master directory; explicit CLI/MCP output paths retain their
working-directory semantics. Unknown sections/keys and invalid values are errors.
Build overrides do not mutate a caller's project. Source validation and rendering
receive the same settings object.

The optional combined terminology block is written in the configured position:
before introduction by default, or after conclusion before sources/appendices.
Renderers preserve that position rather than moving source text implicitly.
Table spacing defaults to 1.5. Generated separators default to hyphens; ranges
use en dashes. Em-dash separators require explicit permission. List wrapping
returns to the left margin, while first lines retain the paragraph indent.

`\practicetitle` adds typed practice-specific metadata to the shared metadata.
Common author/institution/program fields remain existing commands. Repeated
`\practiceassignment` commands form a typed competency/outcome/task matrix
with plain-text paragraphs in each cell. The SSAU practice module owns wording
and editable front matter. Projects select the master's research DOCX form
through `layout.practice_template = "nir-master"`. Configuration normalizes
the deprecated `"6132-6133"` alias in 2.1.x and rejects it from 2.2.0.
The generic form is the default and also serves the PDF preview.
The department matrix uses the template's
column proportions fitted to the SSAU text width and single spacing. The matrix
repeats its header on later pages and is distinct from referenced body tables.
Fixed-width signature columns align names on the cover and assignment. Word
paragraph borders draw the signing lines across their cells. Assignment
captions are centered beneath them. Abbreviated names start with their initials.
The research abstract uses full Russian quantity nouns and a `NUMPAGES` field.
The DOCX requests explicit field refresh after pagination for this form.
Word can otherwise evaluate the field from the reference package's page cache
before layout and display an incorrect count.

The SSAU bibliography formatter applies the research form's article and book
conventions to named records in `nir-master` DOCX files. Source order still
comes from the shared citation index, and Pandoc turns structured HTTP(S)
addresses into editable Word links.

### Post-render page checks

`check-pages` and MCP `check_pages` consume an already rendered PDF using
Poppler `pdfinfo`. Optional inclusive minimum/maximum limits produce warnings;
strict mode promotes them. No limits apply by default. The checker neither
renders DOCX nor trusts cached DOCX page properties. The caller must supply a
current rendering and select/extract the desired page scope. LibreOffice stays
outside the production build path.

## Numbering Policy

Figures, tables, and equations choose numbering independently. The default
`auto` mode selects section-local numbering for a type when the document has at
least two sections, that type occurs in at least two sections, and its count is
at least the threshold of 10. Otherwise numbering is global. CLI overrides can
set the common mode, threshold, or per-type mode.

Appendix objects always use appendix-local identifiers. Appendix letters use
the STO-permitted sequence and exclude forbidden Cyrillic letters.

## Toolchain Contract

`src/tex2sto/profiles/ssau/toolchain.toml` pins Pandoc 3.11, TeX Live 2026,
and Python 3.12. Renderer startup rejects incompatible external versions.
`uv.lock` freezes Python dependencies. Docker installs the same pins on the
official TeX Live `medium` multi-architecture image, locked by manifest digest.
The CI gate builds the image, while DOCX construction and visual inspection
remain the release output gates. Native macOS uses the same runtime contract.
