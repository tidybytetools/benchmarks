# Tidy Byte Tools benchmark

We run our free tools and the popular free alternatives on the same messy files, then score each one against the right answer.
Every file is made by the scripts in [gen/](gen/), so the right answer is known exactly. Nothing is hand-picked: every tool, every file and every score is here, including the ones we lose.

Last run: 2026-12-16 00:03 UTC, Python 3.12.16, 2 CPUs, Linux-7.0.0-1020-azure-x86_64-with-glibc2.43. Tokens are counted with tiktoken cl100k_base.

**Plain-AI baseline (asking an LLM to do the job):** not run: no LLM API key in the environment.

## Summary: 8 wins, 15 losses, 10 ties

Each line compares our best tool with the best other tool on one measure. Simple baselines (plain json.loads, BeautifulSoup text, a regex, exact-row pandas) are shown in the tables but not counted here.

### Where we win

- Web page (HTML) to Markdown and tables: Token cut vs raw HTML, %: **85.4** (doc2md-lite (TBT)) vs 82.3 (Docling)
- Web page (HTML) to Markdown and tables: Cold start, seconds: **0.054** (html-table-lite (TBT)) vs 0.229 (pandas.read_html)
- Web page (HTML) to Markdown and tables: Peak memory, MB: **23** (html-table-lite (TBT)) vs 76.9 (pandas.read_html)
- Web page (HTML) to Markdown and tables: Install size, MB: **0** (html-table-lite (TBT)) vs 97.1 (pandas.read_html)
- Markdown chunking for RAG: Code pieces cut without fences: **0** (md-chunk-lite (TBT)) vs 10 (LangChain header+recursive (tiktoken))
- Markdown chunking for RAG: Cold start, seconds: **0.024** (md-chunk-lite (TBT)) vs 0.357 (LangChain header+recursive (tiktoken))
- Markdown chunking for RAG: Peak memory, MB: **11.9** (md-chunk-lite (TBT)) vs 87.9 (LangChain header+recursive (tiktoken))
- Markdown chunking for RAG: Install size, MB: **30.5** (md-chunk-lite (TBT)) vs 51.2 (LangChain header+recursive (tiktoken))

### Where we lose

- Broken JSON repair: Cold start, seconds: **0.042** (json-repair-lite (TBT)) vs 0.024 (demjson3 (non-strict))
- Broken JSON repair: Peak memory, MB: **40.4** (json-repair-lite (TBT)) vs 35.2 (demjson3 (non-strict))
- Broken JSON repair: 2 MB file speed, MB/s: **1.02** (json-repair-lite (TBT)) vs 2.29 (json_repair)
- Broken JSON repair: Install size, MB: **30.7** (json-repair-lite (TBT)) vs 0.2 (json_repair)
- PDF to Markdown and tables: PDF table cells in the right place, %: **92.1** (pdf-table-pull-lite (TBT)) vs 100 (PyMuPDF find_tables)
- PDF to Markdown and tables: PDF table cell F1: **0.952** (pdf-table-pull-lite (TBT)) vs 1 (PyMuPDF find_tables)
- PDF to Markdown and tables: Two-column reading order (1 = perfect): **0.6** (doc2md-lite (TBT)) vs 1 (Docling)
- PDF to Markdown and tables: Scanned page text found (0-1): **0** (doc2md-lite (TBT)) vs 1 (pymupdf4llm)
- PDF to Markdown and tables: Running headers/footers/watermarks left in: **4** (doc2md-lite --tables text (TBT)) vs 3 (Docling)
- PDF to Markdown and tables: Files per second: **21.9** (doc2md-lite (TBT)) vs 50 (Camelot stream)
- PDF to Markdown and tables: Install size, MB: **69.3** (pdf-table-pull-lite (TBT)) vs 55.2 (pdfplumber)
- Markdown chunking for RAG: Chunks over the 512-token budget, %: **24.5** (md-chunk-lite (TBT)) vs 0 (LangChain header+recursive (tiktoken))
- Markdown chunking for RAG: Tiny chunks (<64 tokens), %: **21.6** (md-chunk-lite (TBT)) vs 3.6 (Unstructured chunk_by_title)
- CSV de-duplication (contacts): Duplicates left: **4** (dataset-merge-dedupe (TBT, Apify API)) vs 0 (recordlinkage (email+name+phone))
- CSV de-duplication (contacts): Different people wrongly merged: **6** (dataset-merge-dedupe (TBT, Apify API)) vs 1 (recordlinkage (email+name+phone))

### Ties (within 2%)

- Broken JSON repair: Broken-JSON cases fixed exactly (type-safe), %: 92.5 (json-repair-lite (TBT)) vs 92.5 (json_repair)
- PDF to Markdown and tables: Broken-font (CID) page text found (0-1): 1 (doc2md-lite (TBT)) vs 1 (pdfplumber)
- PDF to Markdown and tables: Cold start, seconds: 0.101 (doc2md-lite --tables text (TBT)) vs 0.102 (pdfplumber)
- PDF to Markdown and tables: Peak memory, MB: 62.7 (pdf-table-pull-lite (TBT)) vs 62.8 (pdfplumber)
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
- PDF to Markdown and tables: Cold start, seconds: 0.101 (doc2md-lite --tables text (TBT)) vs 3.67 (Unstructured fast): **better**
- PDF to Markdown and tables: Peak memory, MB: 62.7 (pdf-table-pull-lite (TBT)) vs 619.1 (Unstructured fast): **better**
- PDF to Markdown and tables: Files per second: 21.9 (doc2md-lite (TBT)) vs 6.19 (Unstructured fast): **better**
- PDF to Markdown and tables: Install size, MB: 69.3 (pdf-table-pull-lite (TBT)) vs 1,461.9 (Docling): **better**
- Web page (HTML) to Markdown and tables: HTML table cells in the right place, %: 100 (html-table-lite (TBT)) vs 99.3 (Unstructured): **better**
- Web page (HTML) to Markdown and tables: Article text kept (0-1): 1 (doc2md-lite (TBT)) vs 1 (Docling): **same**
- Web page (HTML) to Markdown and tables: Token cut vs raw HTML, %: 85.4 (doc2md-lite (TBT)) vs 82.3 (Docling): **better**
- Web page (HTML) to Markdown and tables: Page clutter kept (menus, cookie bar, footer): 0 (doc2md-lite (TBT)) vs 0 (Unstructured): **same**
- Web page (HTML) to Markdown and tables: Cold start, seconds: 0.054 (html-table-lite (TBT)) vs 2.58 (Docling): **better**
- Web page (HTML) to Markdown and tables: Peak memory, MB: 23 (html-table-lite (TBT)) vs 396.8 (Docling): **better**
- Web page (HTML) to Markdown and tables: Install size, MB: 0 (html-table-lite (TBT)) vs 1,461.9 (Docling): **better**
- Markdown chunking for RAG: Chunks over the 512-token budget, %: 24.5 (md-chunk-lite (TBT)) vs 0 (Docling HybridChunker): **worse**
- Markdown chunking for RAG: Table pieces that lost their column names: 0 (md-chunk-lite (TBT)) vs 0 (Unstructured chunk_by_title): **same**
- Markdown chunking for RAG: Code pieces cut without fences: 0 (md-chunk-lite (TBT)) vs 20 (Unstructured chunk_by_title): **better**
- Markdown chunking for RAG: Chunks that keep their heading, %: 100 (md-chunk-lite (TBT)) vs 100 (Docling HybridChunker): **same**
- Markdown chunking for RAG: Tiny chunks (<64 tokens), %: 21.6 (md-chunk-lite (TBT)) vs 3.6 (Unstructured chunk_by_title): **worse**
- Markdown chunking for RAG: Cold start, seconds: 0.024 (md-chunk-lite (TBT)) vs 3.29 (Unstructured chunk_by_title): **better**
- Markdown chunking for RAG: Peak memory, MB: 11.9 (md-chunk-lite (TBT)) vs 454.2 (Unstructured chunk_by_title): **better**
- Markdown chunking for RAG: Install size, MB: 30.5 (md-chunk-lite (TBT)) vs 1,461.9 (Docling HybridChunker): **better**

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
| **json-repair-lite (TBT)** | 92.5 | fences 4/4, comments 4/4, pythonisms 6/6, types 4/4, quotes 7/7, truncation 7/8, multi 2/4, valid 3/3 | 1.02 | 0.042 | 23.5 | 40.4 | 14.9 | 30.7 | 30 | 1.0.3 |
| json_repair | 92.5 | fences 4/4, comments 4/4, pythonisms 6/6, types 4/4, quotes 7/7, truncation 7/8, multi 2/4, valid 3/3 | 2.29 | 0.042 | 52.5 | 37.3 | 14.9 | 0.2 | 0 | 0.64.10 |
| demjson3 (non-strict) | 35 | fences 0/4, comments 3/4, pythonisms 3/6, types 2/4, quotes 3/7, truncation 0/8, multi 0/4, valid 3/3 | 0.42 | 0.024 | 9.58 | 35.2 | 12.3 | 0.3 | 0 | 3.0.6 |
| json.loads (no repair) | 10 | fences 0/4, comments 0/4, pythonisms 0/6, types 0/4, quotes 1/7, truncation 0/8, multi 0/4, valid 3/3 | 80.4 | 0.018 | 1,830.6 | 28.9 | 11 | - | - | - |

## PDF to Markdown and tables

| Tool | Table grid % | Cell F1 | Read order | Scan text | CID text | Header/footer left | Out tokens | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **doc2md-lite (TBT)** | 78.2 | 0.876 | 0.6 | 0 | 1 | 9 | 5814 | 0.105 | 21.9 | 63.9 | 37.1 | 69.9 | 36 | 1.2.5 |
| **doc2md-lite --tables text (TBT)** | 83 | 0.904 | 0.6 | 0 | 0.729 | 4 | 9086 | 0.101 | 15.1 | 63.6 | 37.1 | 69.9 | 36 | 1.2.5 |
| **pdf-table-pull-lite (TBT)** | 92.1 | 0.952 | - | - | - | - | - | 0.102 | 15.7 | 62.7 | 37.1 | 69.3 | 34 | 1.3.5 |
| pymupdf4llm | 98.7 | 0.994 | 0.6 | 1 | 0 | 9 | 6766 | 1.12 | 1.68 | 628.5 | 338.1 | 257.3 | 11 | 2.2 |
| PyMuPDF find_tables | 100 | 1 | - | - | - | - | - | 0.669 | 2.64 | 364 | 279.6 | 257.3 | 11 | 2.2 |
| pdfplumber | 78.2 | 0.876 | 0.6 | 0 | 1 | 9 | 5143 | 0.102 | 25.6 | 62.8 | 36.8 | 55.2 | 7 | 0.11.11 |
| Camelot lattice | 78.2 | 0.876 | - | - | - | - | - | 0.801 | 3.79 | 309.9 | 260.3 | 323.8 | 13 | 2.2.0 |
| Camelot stream | 84.7 | 0.994 | - | - | - | - | - | 0.584 | 50 | 153.9 | 146.6 | 323.8 | 13 | 2.2.0 |
| MarkItDown | 12.3 | 0.253 | 0.6 | 0 | 1 | 12 | 5655 | 0.582 | 13.3 | 162.6 | 156 | 235 | 25 | 0.1.10 |
| Docling | 83.3 | 0.922 | 1 | 1 | 0 | 3 | 6482 | 10.8 | 0.14 | 1,956.6 | 1,143.6 | 1,461.9 | 98 | 2.158.0 |
| Unstructured hi_res | 5.2 | 0.305 | 0.6 | 1 | 1 | 12 | 7473 | 12.8 | 0.14 | 1,872.9 | 1,646.1 | 2,027.6 | 125 | 0.27.39 |
| Unstructured fast | 0 | 0 | 0.6 | 0 | 1 | 12 | 5570 | 3.67 | 6.19 | 619.1 | 611.5 | 2,027.6 | 125 | 0.27.39 |

## Web page (HTML) to Markdown and tables

| Tool | Table grid % | Cell F1 | Text kept | Clutter kept | Token cut % | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **doc2md-lite (TBT)** | 99.4 | 1 | 1 | 0/20 | 85.4 | 0.141 | 21.4 | 38 | 35.3 | 69.9 | 36 | 1.2.5 |
| **html-table-lite (TBT)** | 100 | 1 | - | - | - | 0.054 | 212.8 | 23 | 22.7 | 0 | 0 | 1.0.0 |
| pandas.read_html | 96.9 | 0.974 | - | - | - | 0.229 | 202.9 | 76.9 | 74.9 | 97.1 | 3 | 3.1.2 |
| MarkItDown | 99.5 | 1 | 1 | 20/20 | 78.3 | 0.569 | 22.4 | 157.7 | 155.7 | 235 | 25 | 0.1.10 |
| Docling | 98.1 | 0.997 | 1 | 4/20 | 82.3 | 2.58 | 11.3 | 396.8 | 392 | 1,461.9 | 98 | 2.158.0 |
| Unstructured | 99.3 | 1 | 1 | 0/20 | 71.5 | 3.26 | 4.45 | 478.9 | 475.8 | 2,027.6 | 125 | 0.27.39 |
| BeautifulSoup get_text | 0 | 0 | 1 | 20/20 | 83.1 | 0.138 | 81.6 | 37.7 | 34.9 | 0.8 | 2 | 4.15.0 |

## Markdown chunking for RAG

| Tool | Chunks | Mean tok | Max tok | Over 512 % | Tiny % | Tables w/o col names | Broken code | Heading kept % | Token ratio | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **md-chunk-lite (TBT)** | 102 | 278.2 | 872 | 24.5 | 21.6 | 0 | 0 | 100 | 1.01 | 0.024 | 681 | 11.9 | 11.8 | 30.5 | 29 | 1.1.3 |
| LangChain header+recursive (tiktoken) | 111 | 247.1 | 505 | 0 | 19.8 | 20 | 10 | 100 | 0.98 | 0.357 | 74.2 | 87.9 | 87.7 | 51.2 | 33 | 1.2.0 |
| LlamaIndex Markdown+Sentence | 111 | 251.9 | 493 | 0 | 18.9 | 20 | 22 | 66.7 | 0.999 | 2.01 | 2.99 | 239.7 | 239.7 | 173.4 | 61 | 0.14.26 |
| Docling HybridChunker | 146 | 291 | 512 | 0 | 11.6 | 2 | 22 | 100 | 1.52 | 3.83 | 4.97 | 468.4 | 468 | 1,461.9 | 98 | 2.158.0 |
| Unstructured chunk_by_title | 55 | 470.8 | 863 | 38.2 | 3.6 | 0 | 20 | 60 | 0.927 | 3.29 | 1.98 | 454.2 | 453 | 2,027.6 | 125 | 0.27.39 |

## CSV de-duplication (contacts)

| Tool | Rows kept | True unique | Dupes left | People lost | Caught by kind | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **dataset-merge-dedupe (TBT, Apify API)** (from 2026-12-15 23:17) | 158 | 160 | 4 | 6 | case 38/39, gmail 2/4, name 30/30, phone 28/29, space 30/30 | 3.19 | 0.3 | 22.6 | 22.7 | - | - | - |
| pandas drop_duplicates (exact) | 292 | 160 | 132 | 0 | case 0/39, gmail 0/4, name 0/30, phone 0/29, space 0/30 | 0.226 | 482.4 | 71 | 71 | 97.1 | 3 | 3.1.2 |
| pandas + email normalize | 158 | 160 | 4 | 6 | case 38/39, gmail 2/4, name 30/30, phone 28/29, space 30/30 | 0.224 | 406.6 | 71.3 | 71.2 | 97.1 | 3 | 3.1.2 |
| recordlinkage (email+name+phone) | 159 | 160 | 0 | 1 | case 38/39, gmail 4/4, name 30/30, phone 28/29, space 30/30 | 1.22 | 4.43 | 173.5 | 173.6 | 250.2 | 11 | 0.14 |

## Phone number cleanup

| Tool | Right % | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|
| **phone-format-lite (TBT)** | 100 | 0.04 | 2,905.2 | 14.7 | 13.8 | 21.9 | 1 | 1.0.0 |
| phonenumbers | 100 | 0.035 | 7,143.4 | 12.7 | 12.5 | 21.9 | 0 | 9.0.45 |
| regex digits | 94.4 | 0.019 | 382,345.1 | 11 | 11 | - | - | - |

## Date cleanup

| Tool | Right % | Cold start s | Per sec | Peak MB | 1-file MB | Install MB | Deps | Version |
|---|---|---|---|---|---|---|---|---|
| pandas to_datetime(mixed) | 100 | 0.223 | 12,712.5 | 69.8 | 69.6 | 97.1 | 3 | 3.1.2 |
| dateutil.parser | 100 | 0.047 | 34,319.7 | 17.3 | 17.3 | 0.9 | 1 | 4.0.0 |

## Run it yourself

```bash
sudo apt-get install -y tesseract-ocr
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python --index-strategy unsafe-best-match \
  --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.lock.txt
.venv/bin/python -m bench.run && .venv/bin/python -m bench.report
```

Raw outputs of every tool are in [results/raw/](results/raw/). The GitHub Action re-runs everything every Monday and on demand.
