# ebook-workshop

- The builder (`ebook_workshop/`) is stdlib-only Python 3.11+. Keep it that way unless there's a strong reason. Importers may use lxml/BeautifulSoup later as optional extras.
- Run: `python -m ebook_workshop build --check`; tests: `python -m unittest`.
- Every poem needs `published` (first publication year) and `source`. Never add a poem without a public-domain basis (see `docs/anthology-plan.md`, "Copyright rules").
- Never copy editorial apparatus (notes, headnotes, glosses) from other anthologies or from RPO. Headnotes must be original.
- Output target is EPUB 3 + NCX. Kindle conversion happens downstream (Send to Kindle, KDP, or Calibre AZW3).
