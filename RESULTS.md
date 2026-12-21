# Tidy Byte Tools benchmark

We run our free tools and the popular free alternatives on the same messy files, then score each one against the right answer.
Every file is made by the scripts in [gen/](gen/), so the right answer is known exactly. Nothing is hand-picked: every tool, every file and every score is here, including the ones we lose.

Last run: 2026-12-21 17:01 UTC, Python 3.12.16, 2 CPUs, Linux-7.0.0-1024-azure-x86_64-with-glibc2.43. Tokens are counted with tiktoken cl100k_base.

**Plain-AI baseline (asking an LLM to do the job):** not run: no LLM API key in the environment.

## Summary: 12 wins, 4 losses, 17 ties

Each line compares our best tool with the best other tool on one measure. Simple baselines (plain json.loads, BeautifulSoup text, a regex, exact-row pandas) are shown in the tables but not counted here.

### Where we win

- Broken JSON repair: Broken-JSON cases fixed exactly (type-safe), %: **100** (json-repair-lite (TBT)) vs 92.5 (json_repair)
- Broken JSON repair: 2 MB file speed, MB/s: **10.6** (json-repair-lite (TBT)) vs 3.33 (json_repair)
- PDF to Markdown and tables: Running headers/footers/watermarks left in: **0** (doc2md-lite (TBT)) vs 3 (Docling)
- Web page (HTML) to Markdown and tables: Token cut vs raw HTML, %: **85.4** (doc2md-lite (TBT)) vs 82.3 (Docling)
- Web page (HTML) to Markdown and tables: Cold start, seconds: **0.041** (html-table-lite (TBT)) vs 0.179 (pandas.read_html)
- Web page (HTML) to Markdown and tables: Peak memory, MB: **23** (html-table-lite (TBT)) vs 76.6 (pandas.read_html)
- Web page (HTML) to Markdown and tables: Install size, MB: **0** (html-table-lite (TBT)) vs 97.1 (pandas.read_html)
- Markdown chunking for RAG: Code pieces cut without fences: **0** (md-chunk-lite (TBT)) vs 10 (LangChain header+recursive (tiktoken))
- Markdown chunking for RAG: Tiny chunks (<64 tokens), %: **0** (md-chunk-lite (TBT)) vs 3.6 (Unstructured chunk_by_title)
- Markdown chunking for RAG: Cold start, seconds: **0.119** (md-chunk-lite (TBT)) vs 0.275 (LangChain header+recursive (tiktoken))
- Markdown chunking for RAG: Peak memory, MB: **60.8** (md-chunk-lite (TBT)) vs 87.8 (LangChain header+recursive (tiktoken))
- Markdown chunking for RAG: Install size, MB: **0.1** (md-chunk-lite (TBT)) vs 51.2 (LangChain header+recursive (tiktoken))

### Where we lose

- Broken JSON repair: Cold start, seconds: **0.048** (json-repair-lite (TBT)) vs 0.017 (demjson3 (non-strict))
- Broken JSON repair: Peak memory, MB: **45** (json-repair-lite (TBT)) vs 35.2 (demjson3 (non-strict))
- PDF to Markdown and tables: Peak memory, MB: **66.1** (pdf-table-pull-lite (TBT)) vs 62.7 (pdfplumber)
- PDF to Markdown and tables: Files per second: **31.7** (pdf-table-pull-lite (TBT)) vs 72.3 (Camelot stream)

### Ties (within 2%)

- Broken JSON repair: Install size, MB: 0.2 (json-repair-lite (TBT)) vs 0.2 (json_repair)
- PDF to Markdown and tables: PDF table cells in the right place, %: 100 (doc2md-lite (TBT)) vs 100 (PyMuPDF find_tables)
- PDF to Markdown and tables: PDF table cell F1: 1 (doc2md-lite (TBT)) vs 1 (PyMuPDF find_tables)
- PDF to Markdown and tables: Two-column reading order (1 = perfect): 1 (doc2md-lite (TBT)) vs 1 (Docling)
- PDF to Markdown and tables: Scanned page text found (0-1): 1 (doc2md-lite (TBT)) vs 1 (pymupdf4llm)
- PDF to Markdown and tables: Broken-font (CID) page text found (0-1): 1 (doc2md-lite (TBT)) vs 1 (pdfplumber)
- PDF to Markdown and tables: Cold start, seconds: 0.075 (pdf-table-pull-lite (TBT)) vs 0.076 (pdfplumber)
- PDF to Markdown and tables: Install size, MB: 55.3 (pdf-table-pull-lite (TBT)) vs 55.2 (pdfplumber)
- Web page (HTML) to Markdown and tables: HTML table cells in the right place, %: 100 (html-table-lite (TBT)) vs 99.5 (MarkItDown)
- Web page (HTML) to Markdown and tables: Article text kept (0-1): 1 (doc2md-lite (TBT)) vs 1 (MarkItDown)
- Web page (HTML) to Markdown and tables: Page clutter kept (menus, cookie bar, footer): 0 (doc2md-lite (TBT)) vs 0 (Unstructured)
- Markdown chunking for RAG: Chunks over the 512-token budget, %: 0 (md-chunk-lite (TBT)) vs 0 (LangChain header+recursive (tiktoken))
- Markdown chunking for RAG: Table pieces that lost their column names: 0 (md-chunk-lite (TBT)) vs 0 (Unstructured chunk_by_title)
- Markdown chunking for RAG: Chunks that keep their heading, %: 100 (md-chunk-lite (TBT)) vs 100 (LangChain header+recursive (tiktoken))
- CSV de-duplication (contacts): Duplicates left: 0 (dataset-merge-dedupe (TBT, Apify API)) vs 0 (recordlinkage (email+name+phone))
- CSV de-duplication (contacts): Different people wrongly merged: 1 (dataset-merge-dedupe (TBT, Apify API)) vs 1 (recordlinkage (email+name+phone))
- Phone number cleanup: Phone numbers right (E.164), %: 100 (phone-format-lite (TBT)) vs 100 (phonenumbers)

### Against the big parsers (Docling and Unstructured)

Our tools are built to start fast and stay small, with no PyTorch. This compares our best tool with the better of Docling and Unstructured on each measure.

- PDF to Markdown and tables: PDF table cells in the right place, %: 100 (doc2md-lite (TBT)) vs 83.3 (Docling): **better**
- PDF to Markdown and tables: PDF table cell F1: 1 (doc2md-lite (TBT)) vs 0.922 (Docling): **better**
- PDF to Markdown and tables: Two-column reading order (1 = perfect): 1 (doc2md-lite (TBT)) vs 1 (Docling): **same**
- PDF to Markdown and tables: Scanned page text found (0-1): 1 (doc2md-lite (TBT)) vs 1 (Docling): **same**
- PDF to Markdown and tables: Broken-font (CID) page text found (0-1): 1 (doc2md-lite (TBT)) vs 1 (Unstructured hi_res): **same**
- PDF to Markdown and tables: Running headers/footers/watermarks left in: 0 (doc2md-lite (TBT)) vs 3 (Docling): **better**
- PDF to Markdown and tables: Cold start, seconds: 0.075 (pdf-table-pull-lite (TBT)) vs 2.82 (Unstructured fast): **better**
- PDF to Markdown and tables: Peak memory, MB: 66.1 (pdf-table-pull-lite (TBT)) vs 614.1 (Unstructured fast): **better**
- PDF to Markdown and tables: Files per second: 31.7 (pdf-table-pull-lite (TBT)) vs 7.47 (Unstructured fast): **better**
- PDF to Markdown and tables: Install size, MB: 55.3 (pdf-table-pull-lite (TBT)) vs 1,461.9 (Docling): **better**
- Web page (HTML) to Markdown and tables: HTML table cells in the right place, %: 100 (html-table-lite (TBT)) vs 99.3 (Unstructured): **better**
- Web page (HTML) to Markdown and tables: Article text kept (0-1): 1 (doc2md-lite (TBT)) vs 1 (Docling): **same**
- Web page (HTML) to Markdown and tables: Token cut vs raw HTML, %: 85.4 (doc2md-lite (TBT)) vs 82.3 (Docling): **better**
- Web page (HTML) to Markdown and tables: Page clutter kept (menus, cookie bar, footer): 0 (doc2md-lite (TBT)) vs 0 (Unstructured): **same**
- Web page (HTML) to Markdown and tables: Cold start, seconds: 0.041 (html-table-lite (TBT)) vs 2 (Docling): **better**
- Web page (HTML) to Markdown and tables: Peak memory, MB: 23 (html-table-lite (TBT)) vs 396.7 (Docling): **better**
- Web page (HTML) to Markdown and tables: Install size, MB: 0 (html-table-lite (TBT)) vs 1,461.9 (Docling): **better**
- Markdown chunking for RAG: Chunks over the 512-token budget, %: 0 (md-chunk-lite (TBT)) vs 0 (Docling HybridChunker): **same**
- Markdown chunking for RAG: Table pieces that lost their column names: 0 (md-chunk-lite (TBT)) vs 0 (Unstructured chunk_by_title): **same**
- Markdown chunking for RAG: Code pieces cut without fences: 0 (md-chunk-lite (TBT)) vs 20 (Unstructured chunk_by_title): **better**
- Markdown chunking for RAG: Chunks that keep their heading, %: 100 (md-chunk-lite (TBT)) vs 100 (Docling HybridChunker): **same**
- Markdown chunking for RAG: Tiny chunks (<64 tokens), %: 0 (md-chunk-lite (TBT)) vs 3.6 (Unstructured chunk_by_title): **better**
- Markdown chunking for RAG: Cold start, seconds: 0.119 (md-chunk-lite (TBT)) vs 2.49 (Unstructured chunk_by_title): **better**
- Markdown chunking for RAG: Peak memory, MB: 60.8 (md-chunk-lite (TBT)) vs 457.2 (Unstructured chunk_by_title): **better**
- Markdown chunking for RAG: Install size, MB: 0.1 (md-chunk-lite (TBT)) vs 1,461.9 (Docling HybridChunker): **better**

### Scanned pages: with and without OCR

doc2md-lite 1.3.0 reads scanned pages only when an OCR engine is there: the optional `doc2md-lite[ocr]` extra (RapidOCR), or the tesseract program. The main run above shares an environment with Docling and Unstructured, which install RapidOCR, so its scanned-page score includes OCR.

| Setup | Scanned page text found (0-1) | Reading order | Header/footer left | PDF table cells right |
|---|---|---|---|---|
| Main run (RapidOCR present, so OCR is used) | 1 | 1 | 0 of 12 | 100% |
| Core install, no OCR engine, no tesseract (doc2md-lite 1.3.0, pdf-table-pull-lite 1.4.0) | 0.0 (page skipped and listed as scanned) | 1.0 | 0 of 12 | 100.0% |

Core check: OCR packages present = none; tesseract on PATH = False. Details in [results/core-install.json](results/core-install.json). Re-run with `python -m bench.core_check`.


What we plan to fix is in [GAPS.md](GAPS.md). Notes on fairness are in [METHOD.md](METHOD.md).

## How to read the numbers

- **Cold start**: a fresh process, from start until the first file is done (imports included). Model downloads happen in a warm-up run first and are not counted.
- **Cold start** is the median of 3 fresh runs. **Peak MB**: the most memory the process used on the whole test set (VmHWM); **1-file MB** is the same for one small file. **Install MB / Deps**: size on disk of the package and everything it pulls in, and how many packages that is.
- **Table grid %**: table cells with the right text in the right row and column. Merged cells may be blank or repeated. **Cell F1** checks cell text only, not position.
- **Read order**: a two-column page; 1.0 means every paragraph came out in reading order.
- **Scan text / CID text**: share of words found on an image-only page, and on a page whose font has no character map.
- **Chunking**: 512-token budget (cl100k). Until Dec 15, 2026 md-chunk-lite counted characters and got 2,000 characters; from md-chunk-lite 1.2.0 it gets the same 512-token budget. A table piece "without column names" holds table cells but not the header.
- **Exact %** for JSON: the repaired value equals the expected value with the same types ("123" stays a string, 123 stays a number).

## Broken JSON repair

| Tool | Exact % | By kind | 2 MB MB/s | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|---|---|
| **json-repair-lite (TBT)** | 100 | fences 4/4, comments 4/4, pythonisms 6/6, types 4/4, quotes 7/7, truncation 8/8, multi 4/4, valid 3/3 | 10.6 | 0.048 | 240.9 | 45 | 14.9 | 0.2 | 1 | 1.1.0 |
| json_repair | 92.5 | fences 4/4, comments 4/4, pythonisms 6/6, types 4/4, quotes 7/7, truncation 7/8, multi 2/4, valid 3/3 | 3.33 | 0.031 | 76.4 | 37.3 | 14.9 | 0.2 | 0 | 0.64.10 |
| demjson3 (non-strict) | 35 | fences 0/4, comments 3/4, pythonisms 3/6, types 2/4, quotes 3/7, truncation 0/8, multi 0/4, valid 3/3 | 0.55 | 0.017 | 12.7 | 35.2 | 12.4 | 0.3 | 0 | 3.0.6 |
| json.loads (no repair) | 10 | fences 0/4, comments 0/4, pythonisms 0/6, types 0/4, quotes 1/7, truncation 0/8, multi 0/4, valid 3/3 | 118.2 | 0.014 | 2,690 | 29 | 11 | - | - | - |

## PDF to Markdown and tables

| Tool | Table grid % | Cell F1 | Read order | Scan text | CID text | Header/footer left | Out tokens | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **doc2md-lite (TBT)** | 100 | 1 | 1 | 1 | 1 | 0 | 6164 | 0.078 | 3.38 | 617.3 | 37.2 | 56.1 | 11 | 1.3.0 |
| **doc2md-lite --tables text (TBT)** | 100 | 1 | 1 | 1 | 1 | 0 | 6164 | 0.076 | 4 | 617.2 | 37.2 | 56.1 | 11 | 1.3.0 |
| **pdf-table-pull-lite (TBT)** | 100 | 1 | - | - | - | - | - | 0.075 | 31.7 | 66.1 | 37.2 | 55.3 | 8 | 1.4.0 |
| pymupdf4llm | 98.7 | 0.994 | 0.6 | 1 | 0 | 9 | 6766 | 0.753 | 2.66 | 590.9 | 335.4 | 257.3 | 11 | 2.2 |
| PyMuPDF find_tables | 100 | 1 | - | - | - | - | - | 0.412 | 4.4 | 363.4 | 278.1 | 257.3 | 11 | 2.2 |
| pdfplumber | 78.2 | 0.876 | 0.6 | 0 | 1 | 9 | 5143 | 0.076 | 35.6 | 62.7 | 36.8 | 55.2 | 7 | 0.11.11 |
| Camelot lattice | 78.2 | 0.876 | - | - | - | - | - | 0.627 | 4.77 | 302.3 | 260.2 | 323.8 | 13 | 2.2.0 |
| Camelot stream | 84.7 | 0.994 | - | - | - | - | - | 0.445 | 72.3 | 154 | 146.6 | 323.8 | 13 | 2.2.0 |
| MarkItDown | 12.3 | 0.253 | 0.6 | 0 | 1 | 12 | 5655 | 0.436 | 21.9 | 162.1 | 155.8 | 235 | 25 | 0.1.10 |
| Docling | 83.3 | 0.922 | 1 | 1 | 0 | 3 | 6482 | 7.99 | 0.21 | 1,819.4 | 1,148.5 | 1,461.9 | 98 | 2.158.0 |
| Unstructured hi_res | 5.2 | 0.305 | 0.6 | 1 | 1 | 12 | 7473 | 8.86 | 0.23 | 1,935.8 | 1,641.1 | 2,027.6 | 125 | 0.27.39 |
| Unstructured fast | 0 | 0 | 0.6 | 0 | 1 | 12 | 5570 | 2.82 | 7.47 | 614.1 | 605.5 | 2,027.6 | 125 | 0.27.39 |

## Web page (HTML) to Markdown and tables

| Tool | Table grid % | Cell F1 | Text kept | Clutter kept | Token cut % | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **doc2md-lite (TBT)** | 99.4 | 1 | 1 | 0/20 | 85.4 | 0.099 | 30.9 | 38 | 35.3 | 56.1 | 11 | 1.3.0 |
| **html-table-lite (TBT)** | 100 | 1 | - | - | - | 0.041 | 297.8 | 23 | 22.7 | 0 | 0 | 1.0.0 |
| pandas.read_html | 96.9 | 0.974 | - | - | - | 0.179 | 233.3 | 76.6 | 74.8 | 97.1 | 3 | 3.1.2 |
| MarkItDown | 99.5 | 1 | 1 | 20/20 | 78.3 | 0.426 | 35.1 | 157.8 | 155.8 | 235 | 25 | 0.1.10 |
| Docling | 98.1 | 0.997 | 1 | 4/20 | 82.3 | 2 | 13.3 | 396.7 | 392 | 1,461.9 | 98 | 2.158.0 |
| Unstructured | 99.3 | 1 | 1 | 0/20 | 71.5 | 2.33 | 5.28 | 478.2 | 475 | 2,027.6 | 125 | 0.27.39 |
| BeautifulSoup get_text | 0 | 0 | 1 | 20/20 | 83.1 | 0.101 | 113.9 | 37.7 | 34.8 | 0.8 | 2 | 4.15.0 |

## Markdown chunking for RAG

| Tool | Chunks | Mean tok | Max tok | Over 512 % | Tiny % | Tables w/o col names | Broken code | Heading kept % | Token ratio | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **md-chunk-lite (TBT)** | 89 | 323.6 | 507 | 0 | 0 | 0 | 0 | 100 | 1.03 | 0.119 | 24.4 | 60.8 | 60.8 | 0.1 | 0 | 1.2.0 |
| LangChain header+recursive (tiktoken) | 111 | 247.1 | 505 | 0 | 19.8 | 20 | 10 | 100 | 0.98 | 0.275 | 98.7 | 87.8 | 87.8 | 51.2 | 33 | 1.2.0 |
| LlamaIndex Markdown+Sentence | 111 | 251.9 | 493 | 0 | 18.9 | 20 | 22 | 66.7 | 0.999 | 1.56 | 3.91 | 239.3 | 238.9 | 173.4 | 61 | 0.14.26 |
| Docling HybridChunker | 146 | 291 | 512 | 0 | 11.6 | 2 | 22 | 100 | 1.52 | 3.04 | 7.28 | 468.3 | 467.8 | 1,461.9 | 98 | 2.158.0 |
| Unstructured chunk_by_title | 55 | 470.8 | 863 | 38.2 | 3.6 | 0 | 20 | 60 | 0.927 | 2.49 | 2.71 | 457.2 | 452.6 | 2,027.6 | 125 | 0.27.39 |

## CSV de-duplication (contacts)

| Tool | Rows kept | True unique | Dupes left | People lost | Caught by kind | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **dataset-merge-dedupe (TBT, Apify API)** (from 2026-12-16 00:18) | 159 | 160 | 0 | 1 | case 38/39, gmail 4/4, name 30/30, phone 28/29, space 30/30 | 5.38 | 0.18 | 22.3 | 22.3 | - | - | - |
| **dedupe-contacts-lite (TBT)** | 159 | 160 | 0 | 1 | case 38/39, gmail 4/4, name 30/30, phone 28/29, space 30/30 | 0.036 | 75.5 | 15.2 | 15.3 | 0 | 0 | 1.0.0 |
| pandas drop_duplicates (exact) | 292 | 160 | 132 | 0 | case 0/39, gmail 0/4, name 0/30, phone 0/29, space 0/30 | 0.18 | 592.8 | 70.9 | 70.9 | 97.1 | 3 | 3.1.2 |
| pandas + email normalize | 158 | 160 | 4 | 6 | case 38/39, gmail 2/4, name 30/30, phone 28/29, space 30/30 | 0.176 | 530.8 | 70.8 | 70.8 | 97.1 | 3 | 3.1.2 |
| recordlinkage (email+name+phone) | 159 | 160 | 0 | 1 | case 38/39, gmail 4/4, name 30/30, phone 28/29, space 30/30 | 0.93 | 6.2 | 172.5 | 172.7 | 250.2 | 11 | 0.14 |

## Phone number cleanup

| Tool | Right % | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|
| **phone-format-lite (TBT)** | 100 | 0.03 | 3,858.8 | 14.7 | 13.8 | 21.9 | 1 | 1.0.0 |
| phonenumbers | 100 | 0.026 | 10,080.8 | 12.7 | 12.5 | 21.9 | 0 | 9.0.45 |
| regex digits | 94.4 | 0.013 | 531,302.1 | 11 | 11.1 | - | - | - |

## Date cleanup

| Tool | Right % | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|
| pandas to_datetime(mixed) | 100 | 0.179 | 19,716.2 | 69.7 | 69.5 | 97.1 | 3 | 3.1.2 |
| dateutil.parser | 100 | 0.034 | 45,526.5 | 17.4 | 17.3 | 0.9 | 1 | 4.0.0 |

## Run it yourself

```bash
sudo apt-get install -y tesseract-ocr
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python --index-strategy unsafe-best-match \
  --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.lock.txt
.venv/bin/python -m bench.run && .venv/bin/python -m bench.report
```

Raw outputs of every tool are in [results/raw/](results/raw/). The GitHub Action re-runs everything every Monday and on demand.
