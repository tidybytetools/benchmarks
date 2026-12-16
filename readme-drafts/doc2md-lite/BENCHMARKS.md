# Benchmarks for doc2md-lite

These results come from our benchmark: https://github.com/tidybytetools/benchmarks. Last run: 2026-12-16 00:42 UTC. Every number here comes from results/results.json in that repo.

- **PDF to Markdown and tables:** PDF tables: 100.0% of cells in the right place, vs 83.3% for Docling. Ties the best tool tested (PyMuPDF find_tables, 100.0%). doc2md-lite starts in 0.102 s, vs 9.578 s for Docling.
- **Web page to Markdown:** Web pages: cuts 85.4% of the tokens vs the raw HTML, more than Docling (82.3%).

![pdf-tables](benchmarks/pdf-tables.svg)

![pdf-cold-start](benchmarks/pdf-cold-start.svg)

![html-token-cut](benchmarks/html-token-cut.svg)

## Where we lose

- PDF to Markdown and tables: Peak memory, MB: **66.1** (pdf-table-pull-lite (TBT)) vs 62.8 (pdfplumber)
- PDF to Markdown and tables: Files per second: **24.8** (pdf-table-pull-lite (TBT)) vs 59.7 (Camelot stream)

Scanned pages: doc2md-lite finds 1.0 of the words when an OCR engine is installed (the [ocr] extra or tesseract), and 0.0 in a plain install with no OCR engine.

## Numbers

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

## Run it yourself

```bash
git clone https://github.com/tidybytetools/benchmarks && cd benchmarks
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.lock.txt
.venv/bin/python -m bench.run && .venv/bin/python -m bench.report
```
