# Benchmarks: Tidy Byte Tools vs other free tools

These results come from our benchmark: https://github.com/tidybytetools/benchmarks. Last run: 2026-12-16 00:42 UTC. Every number here comes from results/results.json in that repo.

- **Broken JSON repair:** Fixes 40/40 broken JSON cases exactly; json_repair fixes 37/40. 3.3 times faster on a 2 MB file.
- **PDF to Markdown and tables:** PDF tables: 100.0% of cells in the right place, vs 83.3% for Docling. Ties the best tool tested (PyMuPDF find_tables, 100.0%). doc2md-lite starts in 0.102 s, vs 9.578 s for Docling.
- **Web page to Markdown:** Web pages: cuts 85.4% of the tokens vs the raw HTML, more than Docling (82.3%).
- **Markdown chunking for RAG:** Chunking: never cuts a table or a code block (0 broken), and 0.0% of chunks go over 512 tokens. LangChain breaks 20 table pieces and 10 code pieces.
- **Contact list de-duplication:** No headline, because we do not beat the best other tool here. dedupe-contacts-lite: 0 duplicates left, 1 wrong merge. recordlinkage: 0 left, 1 wrong merge. A tie.

![json-accuracy](charts/json-accuracy.svg)

![json-speed](charts/json-speed.svg)

![json-memory](charts/json-memory.svg)

![pdf-tables](charts/pdf-tables.svg)

![pdf-cold-start](charts/pdf-cold-start.svg)

![pdf-memory](charts/pdf-memory.svg)

![pdf-speed](charts/pdf-speed.svg)

![html-token-cut](charts/html-token-cut.svg)

![html-tables](charts/html-tables.svg)

![html-memory](charts/html-memory.svg)

![html-speed](charts/html-speed.svg)

![chunk-quality](charts/chunk-quality.svg)

![chunk-cold-start](charts/chunk-cold-start.svg)

![chunk-memory](charts/chunk-memory.svg)

![chunk-speed](charts/chunk-speed.svg)

![dedupe-memory](charts/dedupe-memory.svg)

![dedupe-left](charts/dedupe-left.svg)

## Where we lose

- Broken JSON repair: Cold start, seconds: **0.051** (json-repair-lite (TBT)) vs 0.021 (demjson3 (non-strict))
- Broken JSON repair: Peak memory, MB: **44.9** (json-repair-lite (TBT)) vs 35.2 (demjson3 (non-strict))
- PDF to Markdown and tables: Peak memory, MB: **66.1** (pdf-table-pull-lite (TBT)) vs 62.8 (pdfplumber)
- PDF to Markdown and tables: Files per second: **24.8** (pdf-table-pull-lite (TBT)) vs 59.7 (Camelot stream)

Scanned pages: doc2md-lite finds 1.0 of the words when an OCR engine is installed (the [ocr] extra or tesseract), and 0.0 in a plain install with no OCR engine.

## Numbers

### Broken JSON repair

| Tool | Exact % | By kind | 2 MB MB/s | Cold start s | Peak MB | Install MB | Version |
|---|---|---|---|---|---|---|---|
| **json-repair-lite (TBT)** | 100 | fences 4/4, comments 4/4, pythonisms 6/6, types 4/4, quotes 7/7, truncation 8/8, multi 4/4, valid 3/3 | 9.03 | 0.051 | 44.9 | 0.2 | 1.1.0 |
| json_repair | 92.5 | fences 4/4, comments 4/4, pythonisms 6/6, types 4/4, quotes 7/7, truncation 7/8, multi 2/4, valid 3/3 | 2.74 | 0.037 | 37.3 | 0.2 | 0.64.10 |
| demjson3 (non-strict) | 35 | fences 0/4, comments 3/4, pythonisms 3/6, types 2/4, quotes 3/7, truncation 0/8, multi 0/4, valid 3/3 | 0.46 | 0.021 | 35.2 | 0.3 | 3.0.6 |
| json.loads (no repair) | 10 | fences 0/4, comments 0/4, pythonisms 0/6, types 0/4, quotes 1/7, truncation 0/8, multi 0/4, valid 3/3 | 85.3 | 0.016 | 28.9 | - | - |

### PDF to Markdown and tables

| Tool | Table grid % | Cell F1 | Read order | Scan text | CID text | Header/footer left | Out tokens | Cold start s | Peak MB | Install MB | Version |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **doc2md-lite (TBT)** | 100 | 1 | 1 | 1 | 1 | 0 | 6164 | 0.102 | 618.2 | 56.1 | 1.3.0 |
| **doc2md-lite --tables text (TBT)** | 100 | 1 | 1 | 1 | 1 | 0 | 6164 | 0.103 | 618.3 | 56.1 | 1.3.0 |
| **pdf-table-pull-lite (TBT)** | 100 | 1 | - | - | - | - | - | 0.093 | 66.1 | 55.3 | 1.4.0 |
| pymupdf4llm | 98.7 | 0.994 | 0.6 | 1 | 0 | 9 | 6766 | 0.955 | 620.1 | 257.3 | 2.2 |
| PyMuPDF find_tables | 100 | 1 | - | - | - | - | - | 0.523 | 363.4 | 257.3 | 2.2 |
| pdfplumber | 78.2 | 0.876 | 0.6 | 0 | 1 | 9 | 5143 | 0.094 | 62.8 | 55.2 | 0.11.11 |
| Camelot lattice | 78.2 | 0.876 | - | - | - | - | - | 0.776 | 302.7 | 323.8 | 2.2.0 |
| Camelot stream | 84.7 | 0.994 | - | - | - | - | - | 0.551 | 154.1 | 323.8 | 2.2.0 |
| MarkItDown | 12.3 | 0.253 | 0.6 | 0 | 1 | 12 | 5655 | 0.534 | 162.1 | 235 | 0.1.10 |
| Docling | 83.3 | 0.922 | 1 | 1 | 0 | 3 | 6482 | 9.58 | 1,879.4 | 1,461.9 | 2.158.0 |
| Unstructured hi_res | 5.2 | 0.305 | 0.6 | 1 | 1 | 12 | 7473 | 11.1 | 1,882.4 | 2,027.6 | 0.27.39 |
| Unstructured fast | 0 | 0 | 0.6 | 0 | 1 | 12 | 5570 | 3.63 | 619.2 | 2,027.6 | 0.27.39 |

### Web page to Markdown and tables

| Tool | Table grid % | Cell F1 | Text kept | Clutter kept | Token cut % | Cold start s | Peak MB | Install MB | Version |
|---|---|---|---|---|---|---|---|---|---|
| **doc2md-lite (TBT)** | 99.4 | 1 | 1 | 0/20 | 85.4 | 0.13 | 38.1 | 56.1 | 1.3.0 |
| **html-table-lite (TBT)** | 100 | 1 | - | - | - | 0.05 | 23 | 0 | 1.0.0 |
| pandas.read_html | 96.9 | 0.974 | - | - | - | 0.245 | 76.8 | 97.1 | 3.1.2 |
| MarkItDown | 99.5 | 1 | 1 | 20/20 | 78.3 | 0.552 | 157.9 | 235 | 0.1.10 |
| Docling | 98.1 | 0.997 | 1 | 4/20 | 82.3 | 2.63 | 397 | 1,461.9 | 2.158.0 |
| Unstructured | 99.3 | 1 | 1 | 0/20 | 71.5 | 3.15 | 478.7 | 2,027.6 | 0.27.39 |
| BeautifulSoup get_text | 0 | 0 | 1 | 20/20 | 83.1 | 0.132 | 37.7 | 0.8 | 4.15.0 |

### Markdown chunking for RAG

| Tool | Chunks | Mean tok | Max tok | Over 512 % | Tiny % | Tables w/o col names | Broken code | Heading kept % | Token ratio | Cold start s | Peak MB | Install MB | Version |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **md-chunk-lite (TBT)** | 89 | 323.6 | 507 | 0 | 0 | 0 | 0 | 100 | 1.03 | 0.156 | 60.9 | 0.1 | 1.2.0 |
| LangChain header+recursive (tiktoken) | 111 | 247.1 | 505 | 0 | 19.8 | 20 | 10 | 100 | 0.98 | 0.354 | 87.8 | 51.2 | 1.2.0 |
| LlamaIndex Markdown+Sentence | 111 | 251.9 | 493 | 0 | 18.9 | 20 | 22 | 66.7 | 0.999 | 2.08 | 239.9 | 173.4 | 0.14.26 |
| Docling HybridChunker | 146 | 291 | 512 | 0 | 11.6 | 2 | 22 | 100 | 1.52 | 3.92 | 468.5 | 1,461.9 | 2.158.0 |
| Unstructured chunk_by_title | 55 | 470.8 | 863 | 38.2 | 3.6 | 0 | 20 | 60 | 0.927 | 3.25 | 454.1 | 2,027.6 | 0.27.39 |

### Contact list de-duplication

| Tool | Rows kept | True unique | Dupes left | People lost | Caught by kind | Cold start s | Peak MB | Install MB | Version |
|---|---|---|---|---|---|---|---|---|---|
| **dataset-merge-dedupe (TBT, Apify API)** | 159 | 160 | 0 | 1 | case 38/39, gmail 4/4, name 30/30, phone 28/29, space 30/30 | 5.38 | 22.3 | - | - |
| **dedupe-contacts-lite (TBT)** | 159 | 160 | 0 | 1 | case 38/39, gmail 4/4, name 30/30, phone 28/29, space 30/30 | 0.049 | 15.3 | 0 | 1.0.0 |
| pandas drop_duplicates (exact) | 292 | 160 | 132 | 0 | case 0/39, gmail 0/4, name 0/30, phone 0/29, space 0/30 | 0.229 | 70.8 | 97.1 | 3.1.2 |
| pandas + email normalize | 158 | 160 | 4 | 6 | case 38/39, gmail 2/4, name 30/30, phone 28/29, space 30/30 | 0.23 | 71.2 | 97.1 | 3.1.2 |
| recordlinkage (email+name+phone) | 159 | 160 | 0 | 1 | case 38/39, gmail 4/4, name 30/30, phone 28/29, space 30/30 | 1.18 | 173.8 | 250.2 | 0.14 |

## Run it yourself

```bash
git clone https://github.com/tidybytetools/benchmarks && cd benchmarks
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.lock.txt
.venv/bin/python -m bench.run && .venv/bin/python -m bench.report
```
