# Tidy Byte Tools benchmark

We run our free tools and the popular free alternatives on the same messy files, then score each one against the right answer.
Every file is made by the scripts in [gen/](gen/), so the right answer is known exactly. Nothing is hand-picked: every tool, every file and every score is here, including the ones we lose.

Last run: 2026-12-15 23:17 UTC, Python 3.12.16, 8 CPUs, Linux-6.12.115+-x86_64-with-glibc2.41. Tokens are counted with tiktoken cl100k_base.

**Plain-AI baseline (asking an LLM to do the job):** not run: no LLM API key in the environment.

## Summary: 8 wins, 15 losses, 10 ties

Each line compares our best tool with the best other tool on one measure. Simple baselines (plain json.loads, BeautifulSoup text, a regex, exact-row pandas) are shown in the tables but not counted here.

### Where we win

- Web page (HTML) to Markdown and tables: Token cut vs raw HTML, %: **85.4** (doc2md-lite (TBT)) vs 82.3 (Docling)
- Web page (HTML) to Markdown and tables: Cold start, seconds: **0.051** (html-table-lite (TBT)) vs 0.298 (pandas.read_html)
- Web page (HTML) to Markdown and tables: Peak memory, MB: **19.4** (html-table-lite (TBT)) vs 72.7 (pandas.read_html)
- Web page (HTML) to Markdown and tables: Install size, MB: **0** (html-table-lite (TBT)) vs 97.1 (pandas.read_html)
- Markdown chunking for RAG: Code pieces cut without fences: **0** (md-chunk-lite (TBT)) vs 10 (LangChain header+recursive (tiktoken))
- Markdown chunking for RAG: Cold start, seconds: **0.022** (md-chunk-lite (TBT)) vs 0.357 (LangChain header+recursive (tiktoken))
- Markdown chunking for RAG: Peak memory, MB: **13.1** (md-chunk-lite (TBT)) vs 86.3 (LangChain header+recursive (tiktoken))
- Markdown chunking for RAG: Install size, MB: **30.5** (md-chunk-lite (TBT)) vs 51.2 (LangChain header+recursive (tiktoken))

### Where we lose

- Broken JSON repair: Cold start, seconds: **0.038** (json-repair-lite (TBT)) vs 0.022 (demjson3 (non-strict))
- Broken JSON repair: Peak memory, MB: **42.3** (json-repair-lite (TBT)) vs 36.7 (demjson3 (non-strict))
- Broken JSON repair: 2 MB file speed, MB/s: **1.1** (json-repair-lite (TBT)) vs 2.42 (json_repair)
- Broken JSON repair: Install size, MB: **30.7** (json-repair-lite (TBT)) vs 0.2 (json_repair)
- PDF to Markdown and tables: PDF table cells in the right place, %: **92.1** (pdf-table-pull-lite (TBT)) vs 100 (PyMuPDF find_tables)
- PDF to Markdown and tables: PDF table cell F1: **0.952** (pdf-table-pull-lite (TBT)) vs 1 (PyMuPDF find_tables)
- PDF to Markdown and tables: Two-column reading order (1 = perfect): **0.6** (doc2md-lite (TBT)) vs 1 (Docling)
- PDF to Markdown and tables: Scanned page text found (0-1): **0** (doc2md-lite (TBT)) vs 1 (pymupdf4llm)
- PDF to Markdown and tables: Running headers/footers/watermarks left in: **4** (doc2md-lite --tables text (TBT)) vs 3 (Docling)
- PDF to Markdown and tables: Files per second: **24.5** (doc2md-lite (TBT)) vs 60.5 (Camelot stream)
- PDF to Markdown and tables: Install size, MB: **69.3** (pdf-table-pull-lite (TBT)) vs 55.2 (pdfplumber)
- Markdown chunking for RAG: Chunks over the 512-token budget, %: **24.5** (md-chunk-lite (TBT)) vs 0 (LangChain header+recursive (tiktoken))
- Markdown chunking for RAG: Tiny chunks (<64 tokens), %: **21.6** (md-chunk-lite (TBT)) vs 3.6 (Unstructured chunk_by_title)
- CSV de-duplication (contacts): Duplicates left: **4** (dataset-merge-dedupe (TBT, Apify API)) vs 0 (recordlinkage (email+name+phone))
- CSV de-duplication (contacts): Different people wrongly merged: **6** (dataset-merge-dedupe (TBT, Apify API)) vs 1 (recordlinkage (email+name+phone))

### Ties (within 2%)

- Broken JSON repair: Broken-JSON cases fixed exactly (type-safe), %: 92.5 (json-repair-lite (TBT)) vs 92.5 (json_repair)
- PDF to Markdown and tables: Broken-font (CID) page text found (0-1): 1 (doc2md-lite (TBT)) vs 1 (pdfplumber)
- PDF to Markdown and tables: Cold start, seconds: 0.094 (pdf-table-pull-lite (TBT)) vs 0.097 (pdfplumber)
- PDF to Markdown and tables: Peak memory, MB: 59.7 (pdf-table-pull-lite (TBT)) vs 60.6 (pdfplumber)
- Web page (HTML) to Markdown and tables: HTML table cells in the right place, %: 100 (html-table-lite (TBT)) vs 99.5 (MarkItDown)
- Web page (HTML) to Markdown and tables: Article text kept (0-1): 1 (doc2md-lite (TBT)) vs 1 (MarkItDown)
- Web page (HTML) to Markdown and tables: Page clutter kept (menus, cookie bar, footer): 0 (doc2md-lite (TBT)) vs 0 (Unstructured)
- Markdown chunking for RAG: Table pieces that lost their column names: 0 (md-chunk-lite (TBT)) vs 0 (Unstructured chunk_by_title)
- Markdown chunking for RAG: Chunks that keep their heading, %: 100 (md-chunk-lite (TBT)) vs 100 (LangChain header+recursive (tiktoken))
- Phone number cleanup: Phone numbers right (E.164), %: 100 (phone-format-lite (TBT)) vs 100 (phonenumbers)

### Against the big parsers (Docling and Unstructured)

Our tools are built to start fast and stay small, with no PyTorch. This compares our best tool with the better of Docling and Unstructured on each measure.

- PDF to Markdown and tables: PDF table cells in the right place, %: 92.1 (pdf-table-pull-lite (TBT)) vs 83.3 (Docling): **better**
- PDF to Markdown and tables: PDF table cell F1: 0.952 (pdf-table-pull-lite (TBT)) vs 0.922 (Docling): **better**
- PDF to Markdown and tables: Two-column reading order (1 = perfect): 0.6 (doc2md-lite (TBT)) vs 1 (Docling): **worse**
- PDF to Markdown and tables: Scanned page text found (0-1): 0 (doc2md-lite (TBT)) vs 1 (Docling): **worse**
- PDF to Markdown and tables: Broken-font (CID) page text found (0-1): 1 (doc2md-lite (TBT)) vs 1 (Unstructured hi_res): **same**
- PDF to Markdown and tables: Running headers/footers/watermarks left in: 4 (doc2md-lite --tables text (TBT)) vs 3 (Docling): **worse**
- PDF to Markdown and tables: Cold start, seconds: 0.094 (pdf-table-pull-lite (TBT)) vs 3.71 (Unstructured fast): **better**
- PDF to Markdown and tables: Peak memory, MB: 59.7 (pdf-table-pull-lite (TBT)) vs 570.4 (Unstructured fast): **better**
- PDF to Markdown and tables: Files per second: 24.5 (doc2md-lite (TBT)) vs 6.41 (Unstructured fast): **better**
- PDF to Markdown and tables: Install size, MB: 69.3 (pdf-table-pull-lite (TBT)) vs 1,461.6 (Docling): **better**
- Web page (HTML) to Markdown and tables: HTML table cells in the right place, %: 100 (html-table-lite (TBT)) vs 99.3 (Unstructured): **better**
- Web page (HTML) to Markdown and tables: Article text kept (0-1): 1 (doc2md-lite (TBT)) vs 1 (Docling): **same**
- Web page (HTML) to Markdown and tables: Token cut vs raw HTML, %: 85.4 (doc2md-lite (TBT)) vs 82.3 (Docling): **better**
- Web page (HTML) to Markdown and tables: Page clutter kept (menus, cookie bar, footer): 0 (doc2md-lite (TBT)) vs 0 (Unstructured): **same**
- Web page (HTML) to Markdown and tables: Cold start, seconds: 0.051 (html-table-lite (TBT)) vs 2.62 (Docling): **better**
- Web page (HTML) to Markdown and tables: Peak memory, MB: 19.4 (html-table-lite (TBT)) vs 371.3 (Docling): **better**
- Web page (HTML) to Markdown and tables: Install size, MB: 0 (html-table-lite (TBT)) vs 1,461.6 (Docling): **better**
- Markdown chunking for RAG: Chunks over the 512-token budget, %: 24.5 (md-chunk-lite (TBT)) vs 0 (Docling HybridChunker): **worse**
- Markdown chunking for RAG: Table pieces that lost their column names: 0 (md-chunk-lite (TBT)) vs 0 (Unstructured chunk_by_title): **same**
- Markdown chunking for RAG: Code pieces cut without fences: 0 (md-chunk-lite (TBT)) vs 20 (Unstructured chunk_by_title): **better**
- Markdown chunking for RAG: Chunks that keep their heading, %: 100 (md-chunk-lite (TBT)) vs 100 (Docling HybridChunker): **same**
- Markdown chunking for RAG: Tiny chunks (<64 tokens), %: 21.6 (md-chunk-lite (TBT)) vs 3.6 (Unstructured chunk_by_title): **worse**
- Markdown chunking for RAG: Cold start, seconds: 0.022 (md-chunk-lite (TBT)) vs 3.24 (Unstructured chunk_by_title): **better**
- Markdown chunking for RAG: Peak memory, MB: 13.1 (md-chunk-lite (TBT)) vs 442.2 (Docling HybridChunker): **better**
- Markdown chunking for RAG: Install size, MB: 30.5 (md-chunk-lite (TBT)) vs 1,461.6 (Docling HybridChunker): **better**

What we plan to fix is in [GAPS.md](GAPS.md). Notes on fairness are in [METHOD.md](METHOD.md).

## How to read the numbers

- **Cold start**: a fresh process, from start until the first file is done (imports included). Model downloads happen in a warm-up run first and are not counted.
- **Cold start** is the median of 3 fresh runs. **Peak MB**: the most memory the process used on the whole test set (VmHWM); **1-file MB** is the same for one small file. **Install MB / Deps**: size on disk of the package and everything it pulls in, and how many packages that is.
- **Table grid %**: table cells with the right text in the right row and column. Merged cells may be blank or repeated. **Cell F1** checks cell text only, not position.
- **Read order**: a two-column page; 1.0 means every paragraph came out in reading order.
- **Scan text / CID text**: share of words found on an image-only page, and on a page whose font has no character map.
- **Chunking**: 512-token budget (cl100k). Character-based tools get 2,000 characters. A table piece "without column names" holds table cells but not the header.
- **Exact %** for JSON: the repaired value equals the expected value with the same types ("123" stays a string, 123 stays a number).

## Broken JSON repair

| Tool | Exact % | By kind | 2 MB MB/s | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|---|---|
| **json-repair-lite (TBT)** | 92.5 | fences 4/4, comments 4/4, pythonisms 6/6, types 4/4, quotes 7/7, truncation 7/8, multi 2/4, valid 3/3 | 1.1 | 0.038 | 25.1 | 42.3 | 16.5 | 30.7 | 30 | 1.0.3 |
| json_repair | 92.5 | fences 4/4, comments 4/4, pythonisms 6/6, types 4/4, quotes 7/7, truncation 7/8, multi 2/4, valid 3/3 | 2.42 | 0.038 | 55.5 | 38.9 | 16.5 | 0.2 | 0 | 0.64.10 |
| demjson3 (non-strict) | 35 | fences 0/4, comments 3/4, pythonisms 3/6, types 2/4, quotes 3/7, truncation 0/8, multi 0/4, valid 3/3 | 0.41 | 0.022 | 9.42 | 36.7 | 13.7 | 0.3 | 0 | 3.0.6 |
| json.loads (no repair) | 10 | fences 0/4, comments 0/4, pythonisms 0/6, types 0/4, quotes 1/7, truncation 0/8, multi 0/4, valid 3/3 | 96.3 | 0.017 | 2,191.9 | 30.2 | 12.3 | - | - | - |

## PDF to Markdown and tables

| Tool | Table grid % | Cell F1 | Read order | Scan text | CID text | Header/footer left | Out tokens | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **doc2md-lite (TBT)** | 78.2 | 0.876 | 0.6 | 0 | 1 | 9 | 5814 | 0.099 | 24.5 | 60.8 | 34 | 69.9 | 36 | 1.2.5 |
| **doc2md-lite --tables text (TBT)** | 83 | 0.904 | 0.6 | 0 | 0.729 | 4 | 9086 | 0.099 | 18.1 | 60.6 | 33.9 | 69.9 | 36 | 1.2.5 |
| **pdf-table-pull-lite (TBT)** | 92.1 | 0.952 | - | - | - | - | - | 0.094 | 18.4 | 59.7 | 34.1 | 69.3 | 34 | 1.3.5 |
| pymupdf4llm | 98.7 | 0.994 | 0.6 | 1 | 0 | 9 | 6766 | 1.39 | 1.8 | 579 | 325 | 257.3 | 11 | 2.2 |
| PyMuPDF find_tables | 100 | 1 | - | - | - | - | - | 0.714 | 2.44 | 366 | 283 | 257.3 | 11 | 2.2 |
| pdfplumber | 78.2 | 0.876 | 0.6 | 0 | 1 | 9 | 5143 | 0.097 | 30.2 | 60.6 | 33.7 | 55.2 | 7 | 0.11.11 |
| Camelot lattice | 78.2 | 0.876 | - | - | - | - | - | 0.868 | 3.81 | 287.6 | 244.8 | 323.6 | 13 | 2.2.0 |
| Camelot stream | 84.7 | 0.994 | - | - | - | - | - | 0.689 | 60.5 | 137.5 | 130.3 | 323.6 | 13 | 2.2.0 |
| MarkItDown | 12.3 | 0.253 | 0.6 | 0 | 1 | 12 | 5655 | 0.621 | 16.7 | 157.8 | 151.6 | 235 | 25 | 0.1.10 |
| Docling | 83.3 | 0.922 | 1 | 1 | 0 | 3 | 6482 | 7.49 | 0.42 | 1,799.8 | 1,137.9 | 1,461.6 | 98 | 2.158.0 |
| Unstructured hi_res | 5.2 | 0.305 | 0.6 | 1 | 1 | 12 | 7473 | 10.3 | 0.24 | 1,856 | 1,593.3 | 2,027.3 | 125 | 0.27.39 |
| Unstructured fast | 0 | 0 | 0.6 | 0 | 1 | 12 | 5570 | 3.71 | 6.41 | 570.4 | 562.6 | 2,027.3 | 125 | 0.27.39 |

## Web page (HTML) to Markdown and tables

| Tool | Table grid % | Cell F1 | Text kept | Clutter kept | Token cut % | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **doc2md-lite (TBT)** | 99.4 | 1 | 1 | 0/20 | 85.4 | 0.127 | 24.9 | 35.1 | 32.5 | 69.9 | 36 | 1.2.5 |
| **html-table-lite (TBT)** | 100 | 1 | - | - | - | 0.051 | 259.2 | 19.4 | 18.9 | 0 | 0 | 1.0.0 |
| pandas.read_html | 96.9 | 0.974 | - | - | - | 0.298 | 182.9 | 72.7 | 70.9 | 97.1 | 3 | 3.1.2 |
| MarkItDown | 99.5 | 1 | 1 | 20/20 | 78.3 | 0.574 | 25.7 | 153.4 | 151.4 | 235 | 25 | 0.1.10 |
| Docling | 98.1 | 0.997 | 1 | 4/20 | 82.3 | 2.62 | 11.4 | 371.3 | 366.5 | 1,461.6 | 98 | 2.158.0 |
| Unstructured | 99.3 | 1 | 1 | 0/20 | 71.5 | 3.04 | 4.45 | 467.7 | 464.2 | 2,027.3 | 125 | 0.27.39 |
| BeautifulSoup get_text | 0 | 0 | 1 | 20/20 | 83.1 | 0.122 | 94.9 | 34.9 | 32 | 0.8 | 2 | 4.15.0 |

## Markdown chunking for RAG

| Tool | Chunks | Mean tok | Max tok | Over 512 % | Tiny % | Tables w/o col names | Broken code | Heading kept % | Token ratio | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **md-chunk-lite (TBT)** | 102 | 278.2 | 872 | 24.5 | 21.6 | 0 | 0 | 100 | 1.01 | 0.022 | 789.1 | 13.1 | 13 | 30.5 | 29 | 1.1.3 |
| LangChain header+recursive (tiktoken) | 111 | 247.1 | 505 | 0 | 19.8 | 20 | 10 | 100 | 0.98 | 0.357 | 75.4 | 86.3 | 86.2 | 51.2 | 33 | 1.2.0 |
| LlamaIndex Markdown+Sentence | 111 | 251.9 | 493 | 0 | 18.9 | 20 | 22 | 66.7 | 0.999 | 1.98 | 2.91 | 233.2 | 232.9 | 173.4 | 61 | 0.14.26 |
| Docling HybridChunker | 146 | 291 | 512 | 0 | 11.6 | 2 | 22 | 100 | 1.52 | 3.87 | 5.23 | 442.2 | 442.1 | 1,461.6 | 98 | 2.158.0 |
| Unstructured chunk_by_title | 55 | 470.8 | 863 | 38.2 | 3.6 | 0 | 20 | 60 | 0.927 | 3.24 | 2.06 | 443.4 | 443.2 | 2,027.3 | 125 | 0.27.39 |

## CSV de-duplication (contacts)

| Tool | Rows kept | True unique | Dupes left | People lost | Caught by kind | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **dataset-merge-dedupe (TBT, Apify API)** | 158 | 160 | 4 | 6 | case 38/39, gmail 2/4, name 30/30, phone 28/29, space 30/30 | 3.19 | 0.3 | 22.6 | 22.7 | - | - | - |
| pandas drop_duplicates (exact) | 292 | 160 | 132 | 0 | case 0/39, gmail 0/4, name 0/30, phone 0/29, space 0/30 | 0.237 | 408.7 | 66.8 | 67 | 97.1 | 3 | 3.1.2 |
| pandas + email normalize | 158 | 160 | 4 | 6 | case 38/39, gmail 2/4, name 30/30, phone 28/29, space 30/30 | 0.229 | 269.5 | 67.1 | 67.2 | 97.1 | 3 | 3.1.2 |
| recordlinkage (email+name+phone) | 159 | 160 | 0 | 1 | case 38/39, gmail 4/4, name 30/30, phone 28/29, space 30/30 | 1.26 | 4.56 | 166.2 | 166.2 | 250.2 | 11 | 0.14 |

## Phone number cleanup

| Tool | Right % | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|
| **phone-format-lite (TBT)** | 100 | 0.038 | 6,153.6 | 15.4 | 15.1 | 21.9 | 1 | 1.0.0 |
| phonenumbers | 100 | 0.033 | 7,878.8 | 13.9 | 13.8 | 21.9 | 0 | 9.0.45 |
| regex digits | 94.4 | 0.018 | 455,741.9 | 12.2 | 12.2 | - | - | - |

## Date cleanup

| Tool | Right % | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|
| pandas to_datetime(mixed) | 100 | 0.224 | 11,561.5 | 65.6 | 65.4 | 97.1 | 3 | 3.1.2 |
| dateutil.parser | 100 | 0.049 | 36,844.2 | 17.6 | 17.6 | 0.9 | 1 | 4.0.0 |

## Run it yourself

```bash
sudo apt-get install -y tesseract-ocr
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python --index-strategy unsafe-best-match \
  --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.lock.txt
.venv/bin/python -m bench.run && .venv/bin/python -m bench.report
```

Raw outputs of every tool are in [results/raw/](results/raw/). The GitHub Action re-runs everything every Monday and on demand.
