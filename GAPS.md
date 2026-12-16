# GAPS: every place we lose, and how we plan to fix it

From the run on 2026-12-15 (see [RESULTS.md](RESULTS.md)). Each item names the tool, the number, who beats us and a concrete fix. Ordered by how much it matters to users.

## PDF (doc2md-lite, pdf-table-pull-lite)

1. **Scanned pages come out empty.** doc2md-lite finds 0% of the words on an image-only page. pymupdf4llm, Docling and Unstructured hi_res find 100%.
   *Fix:* per-page triage. If a page has no text layer, or almost all of it is one image, send only that page to OCR (optional extra: `pip install doc2md-lite[ocr]` with RapidOCR or Tesseract). Clean pages keep the fast path. Report `ocr_pages` in the output.
   *Partly fixed in doc2md-lite 1.3.0:* with an OCR engine (the [ocr] extra, or tesseract on the machine) the scanned page scores 1.0. Without any OCR engine it still scores 0: the page is skipped and listed as scanned. See 'Scanned pages: with and without OCR' in RESULTS.md.
2. **Two-column pages are read across the columns.** Reading-order score 0.6. Every other tool that outputs Markdown (pdfplumber, pymupdf4llm, MarkItDown, Unstructured fast and hi_res) also gets 0.6; only Docling gets 1.0.
   *Fix:* recursive XY-cut on word boxes. Find a vertical gutter (a tall empty strip) and read left column then right column. Keep full-width titles first. Test: L1-two-column.pdf.
   *Fixed in doc2md-lite 1.3.0:* reading order is now 1.0.
3. **Borderless tables are missed.** pdf-table-pull-lite scores 92.1% of cells in the right place, against 100% for PyMuPDF find_tables. Two files get 0%: 08-borderless-between-text and L3-borderless. doc2md-lite's default "lines" mode gets 78.2%, with 0% on all five borderless or rules-only files.
   *Fix:* (a) let doc2md-lite use the same `auto` table strategy as pdf-table-pull-lite. (b) Add a text-alignment detector: cluster word x-positions into column edges across 3 or more aligned rows, and require the block to be separated from paragraph text by line spacing. PyMuPDF's `find_tables(strategy="text")` approach is the reference.
   *Fixed in pdf-table-pull-lite 1.4.0 and doc2md-lite 1.3.0 (default tables=auto):* 100% of cells in the right place, and 100% on both borderless files. This holds in a core install without PyMuPDF.
4. **Running headers, footers and watermarks are kept.** doc2md-lite leaves 9 of 12 header, footer, page-number and "DRAFT" pieces in the Markdown (4 with `--tables text`). Docling leaves 3.
   *Fix:* drop lines that repeat in the top or bottom 8% of 2 or more pages after masking digits, drop `Page N` and `N of M` patterns, and drop large rotated or very light text (watermarks). Make it a default with `--keep-headers` to turn it off.
   *Fixed in doc2md-lite 1.3.0:* 0 of 12 header, footer and watermark pieces are left.
5. **`--tables text` loses body text.** It keeps only 62% of the words on the header/footer file and 67% on the two-column file, because paragraphs get read as tables.
   *Fix:* only accept a text-mode table if it has 3 or more rows and 2 or more columns with steady column edges. Otherwise give the lines back as paragraphs.
   *Fixed in doc2md-lite 1.3.0:* body recall with --tables text is now 1.0 on both files.
6. **Install size.** pdf-table-pull-lite pulls in 69 MB and 34 packages, against 55 MB and 7 for pdfplumber alone. Most of the extra is the `mcp` package.
   *Fix:* move `mcp` to an optional extra (`pip install pdf-table-pull-lite[mcp]`). The CLI and library then need only pdfplumber.
   *Fixed in 1.4.0 / 1.3.0:* mcp is optional. pdf-table-pull-lite is 55.3 MB with 8 dependencies, doc2md-lite 56.1 MB with 11.
7. **Speed against table-only tools.** Camelot stream does 60 files/s and pdf-table-pull-lite 18. We are still 40 to 75 times faster than Docling and Unstructured.
   *Fix:* open each page once and reuse its word list for both table strategies. Skip the text strategy on pages where the lines strategy already found tables.
8. **Unstructured hi_res comes back with empty table cells in our setup.** This is probably an environment issue, not a real result. *Fix (benchmark):* look into it and add a note or a fix before we use that number anywhere.

## Chunking (md-chunk-lite)

9. **No token budget.** 24.5% of chunks go over 512 tokens (largest 872), because md-chunk-lite counts characters, and tables and code use more tokens per character. LangChain, LlamaIndex and Docling all stay at or under 512.
   *Fix:* add `--max-tokens` with exact counts (tiktoken `cl100k_base` and `o200k_base` as an optional extra) and a no-dependency estimate as a fallback.
   *Fixed in md-chunk-lite 1.2.0:* with `max_tokens=512` (the setting the benchmark now uses) 0% of chunks go over 512 tokens (largest 507).
10. **Big tables and code blocks stay whole even when they are too big.** That is why we have 0 broken pieces, but it is also why we go over budget.
    *Fix:* when a table is over budget, split it by rows and repeat the header and separator rows in every piece. When code is over budget, split it at blank lines or function boundaries and re-open and close the fence (keeping the language tag) in every piece. Our 0-broken score must stay at 0.
   *Fixed in md-chunk-lite 1.2.0:* big tables are split by rows with the header repeated, and code is split with the fence reopened. Broken tables and broken code are still 0.
11. **Too many tiny chunks.** 21.6% are under 64 tokens. Unstructured has 3.6% and Docling 11.6%.
    *Fix:* merge a small section into the next one under the same parent heading until a minimum size (default 100 tokens) is reached. Keep the heading path of the first.
   *Fixed in md-chunk-lite 1.2.0:* 0% tiny chunks (Unstructured 3.6%). One cost: peak memory rose from 13 MB to 59 MB because exact token counting loads tiktoken.

## JSON (json-repair-lite)

12. **Silent data loss on NDJSON.** With default settings, 3 JSON lines come back as 1 object, the last one. json_repair does the same. With `--json-lines` all 3 come back.
    *Fix:* auto-detect JSON Lines (2 or more non-empty lines, each starting with `{` or `[`) and repair line by line. Always warn when the input held more than one top-level value but the output holds one.
   *Fixed in json-repair-lite 1.1.0:* the multi-document cases now pass (4/4), and JSON is 40/40 overall.
13. **Twice as slow as json_repair on a 2 MB file** (1.1 against 2.4 MB/s), because the wrapper parses, repairs, parses again and re-serialises.
    *Fix:* skip the second parse when json_repair returns objects, and stream large files. Longer term: our own state-machine repair (the dossier plan) so we can beat json_repair rather than tie it.
   *Fixed in json-repair-lite 1.1.0:* 7.94 MB/s on the 2 MB file, against 2.47 MB/s for json_repair.
14. **Install size.** 30.7 MB and 30 packages, against 0.2 MB for json_repair. It is all `mcp`.
    *Fix:* same as item 6. Make `mcp` an optional extra.
   *Fixed in json-repair-lite 1.1.0:* `mcp` is now optional. Install size is 0.2 MB with 1 dependency, the same as json_repair.
15. **A stream cut right after a key** (`{"a": 1, "b":`) gets `""` instead of `null`. json_repair does the same.
    *Fix:* fill a missing value with `null` and add `truncated: true` to the report, so agents know the output is incomplete.
   *Fixed in json-repair-lite 1.1.0:* truncation cases now pass 8/8.

## CSV de-duplication (dataset-merge-dedupe on Apify)

16. **Gmail dots and +tags are not matched, and shared inboxes merge different people.** 4 duplicates are left, and 6 different people are wrongly merged because they share an address like info@company.com. recordlinkage (email + name + phone) leaves 0 and wrongly merges 1. Today our published version gives the same answer as `pandas` with lowercased emails.
    *Fix:* ship the Gmail rule (remove dots and +tags on gmail.com and googlemail.com), phone matching to E.164, and a name check before merging on a role or shared inbox (info@, sales@, support@...). The code for most of this exists but is not released yet.
17. **There is no free local version of dedupe**, so the benchmark can only run it with an Apify token.
    *Fix:* publish a `dedupe-lite` CLI (stdlib only) with the same rules, as the free twin.

## Coverage gaps (we have no free tool to test)

18. **Dates and text encodings.** We have no free TBT tool for mixed date formats (pandas and dateutil both get 100%), or for CP-1252 and BOM files.
    *Fix:* add both to a `csv-clean-lite`.
19. **The plain-AI baseline has not been run.** No LLM API key was available.
    *Fix:* add an optional LLM runner (with a cost and token log) that runs when `OPENAI_API_KEY` or another key is set as a repo secret.

## Where we already lead (keep it that way)

- md-chunk-lite never cuts code or tables (0 broken, against 10 to 22 for LangChain, LlamaIndex, Docling and Unstructured). It starts in 0.02 s, against 0.36 to 3.9 s, and uses 13 MB at peak, against 86 to 443 MB.
- doc2md-lite on web pages keeps all of the article text, drops all the menus and cookie bars, and cuts tokens by 85.4% against the raw HTML. That is the best of all tools (Docling 82.3%, MarkItDown 78.3% with all clutter kept).
- html-table-lite gets 100% of cells in the right place with 0 dependencies, and starts in 0.05 s.
- On PDF tables we beat Docling (92.1% against 83.3% of cells in the right place) while starting about 80 times faster with about 30 times less memory.
- On the font with no character map (CID), pdfminer-based tools, ours included, recover 100% of the text. PyMuPDF, pymupdf4llm and Docling return garbled text.
