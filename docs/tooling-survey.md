# Open-source tooling for Kindle ebooks (survey, December 2026)

## What Kindle actually wants now

| Path | Accepted formats | Notes |
|---|---|---|
| **KDP (publishing)** | EPUB 2/3, DOCX, KPF | MOBI no longer accepted at all (reflowable MOBI ended Aug 2021; all MOBI ended 18 Mar 2025). Amazon converts uploads to its own KF8/KFX internally. |
| **Send to Kindle (personal)** | EPUB, PDF, DOCX, … | EPUB supported since 2022; MOBI dropped. Amazon converts on its side. |
| **USB sideload** | AZW3 (KF8), KFX, old MOBI | AZW3 via Calibre is the reliable open-source route. |

**Result:** the master format should be a clean, valid **EPUB 3** (with an EPUB 2 NCX for older readers).
Everything Kindle-specific is either a conversion (Calibre to AZW3) or a preview check (Kindle Previewer).
KindleGen is discontinued, so don't build around it.

## Tools

### Authoring and building

| Tool | License | What it's good for | Fit here |
|---|---|---|---|
| **Calibre** (`ebook-convert`, editor) | GPL-3 | Library manager, CLI converter (EPUB to AZW3/KFX via plugin), built-in EPUB editor | **Install.** Sideload conversion and a second QA renderer |
| **Sigil** | GPL-3 | WYSIWYG and code EPUB editor with a validator plugin (FlightCrew/EPUBCheck) | Good for hand-fixing generated EPUBs |
| **Pandoc** | GPL-2+ | Markdown/DOCX/LaTeX to EPUB 3; poetry via line blocks (`|`) | Fine for prose; weak control over verse indentation and indexes |
| **Standard Ebooks toolset (`se`)** | GPL-3 | Python CLI that builds EPUB/AZW3/Kobo from SE's source format; typography fixers, lint, and a detailed style manual covering poetry markup | **Borrow its conventions** (verse markup, typography). Its repo format is one-book-per-author, so it doesn't suit a 1,000-poem anthology directly |
| **Asciidoctor EPUB3** | MIT | AsciiDoc to EPUB 3, good for technical books | Not ideal for verse |
| **Pressbooks** | GPL-3 | WordPress-based book CMS used for open textbooks; exports EPUB/PDF | Overkill locally; useful if collaborative editing is ever needed |
| **ebooklib** (Python) | AGPL-3 | Read and write EPUB from Python | Useful for *reading* source EPUBs; avoid shipping it inside the build because of the AGPL |
| **lxml / BeautifulSoup** | BSD / MIT | Parsing Gutenberg and Wikisource HTML during ingestion | Use for importers |
| **KindleUnpack** | GPL-3 | Unpacks AZW3/MOBI to inspect what Amazon did | Debugging only |

Not open source but free and needed: **Kindle Previewer 3**, Amazon's reference renderer for Windows and Mac. It shows exactly how KF8/KFX will look and flags conversion problems.
Also free and proprietary: **Kindle Create**. It's a GUI for KPF output and adds nothing for a generated book.
Commercial options that aren't needed: Vellum, Atticus.

### Validation and QA

| Tool | License | Notes |
|---|---|---|
| **EPUBCheck** (W3C) | BSD-3 | The standard validator. KDP and other stores reject what it rejects. Needs Java. |
| **DAISY Ace** | MIT | Accessibility checker (Node). Good to have for a reference work. |
| **Kindle Previewer 3** | Free, proprietary | Final visual check on device profiles (Paperwhite, Scribe, phone). |

## Text sources for public-domain poetry

| Source | Quality | Rights notes |
|---|---|---|
| **Project Gutenberg** | Variable OCR and proofing; many period anthologies | Texts are PD in the US. Removing all "Project Gutenberg" branding takes you out of PG's trademark license. |
| **Standard Ebooks** | Best-proofread, modernized typography | Their output is released CC0. Coverage is per-poet collections (Keats, Dickinson, Eliot, …), not anthologies. |
| **Wikisource** | Proofread against page scans (the scans let you verify) | PD texts stay PD. Good for exact editions. |
| **Internet Archive / HathiTrust** | Page scans | The ground truth for verifying a text against its source edition. |
| **Gutenberg Poetry Corpus** (Allison Parrish) | About 3M lines, line-level, from PG | CC0. Useful for discovery and statistics, not as an edition text. |
| **PoetryDB** (`poetrydb.org`) | API of classic poems | Handy for lookups; still verify against a source edition. |
| **Representative Poetry Online** (U of Toronto) | Curated, annotated, Norton-like in scope | Poems mostly PD, but **annotations are © the editors and U of T**. Use as a *checklist* only; don't copy its notes. |

## Recommended toolchain for this project

```
plain-text poem files  ->  ebook_workshop (Python, stdlib only)  ->  EPUB 3
                                                                    |-> EPUBCheck           (must pass)
                                                                    |-> Kindle Previewer 3  (visual QA)
                                                                    |-> Calibre ebook-convert -> AZW3 (USB sideload)
                                                                    '-> Send to Kindle / KDP upload (EPUB directly)
```

Installed on this machine (December 2026). See the README for install commands.

1. **Java (Temurin JRE 17+)** and **EPUBCheck** (`EPUBCHECK_JAR` env var pointing at `epubcheck.jar`)
2. **Calibre** (adds `ebook-convert`)
3. **Kindle Previewer 3**
4. Optional: **Sigil**, **Pandoc**
