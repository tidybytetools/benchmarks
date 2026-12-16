# Tidy Byte Tools benchmarks

An open, re-runnable test of the [Tidy Byte Tools](https://tidybytetools.com) free tools against the popular free alternatives:
Docling, Unstructured, MarkItDown, pymupdf4llm, PyMuPDF, pdfplumber, Camelot, LangChain and LlamaIndex splitters, json_repair, demjson3, pandas, recordlinkage and phonenumbers.

- **Results:** [RESULTS.md](RESULTS.md) (plain summary, wins and losses, full tables) and [results/results.json](results/results.json)
- **What we are fixing:** [GAPS.md](GAPS.md)
- **How it works and its limits:** [METHOD.md](METHOD.md)

It covers six jobs, each with known right answers:

| Job | Test files |
|---|---|
| Repair broken LLM JSON | 40 cases: code fences, comments, Python literals, "123" vs 123, inner quotes, truncation, NDJSON, plus a 2 MB file |
| PDF to Markdown and tables | ruled, borderless, merged-cell and multi-page tables, two columns, running headers/footers/watermark, a scanned page, a font with no character map |
| Web page to Markdown and tables | pages full of menus, scripts and cookie bars, with rowspan/colspan tables |
| Markdown chunking for RAG | three long guides with big tables and long code blocks, 512-token budget |
| CSV de-duplication | 292 contact rows: case and spacing, Gmail dots and +tags, phone formats, shared inboxes |
| Phone and date cleanup | 89 phone strings, 70 dates in 7 formats |

Besides accuracy it measures cold start, speed, peak memory, install size, number of dependencies, and how many tokens the output costs.

## Run it

```bash
sudo apt-get install -y tesseract-ocr
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python --index-strategy unsafe-best-match \
  --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.lock.txt
.venv/bin/python -m bench.run            # all sections; --sections json,pdf to pick
.venv/bin/python -m bench.report         # writes RESULTS.md and site-page/index.html
```

The GitHub Action in `.github/workflows/benchmark.yml` re-runs everything every Monday and on demand, and commits the new results.

MIT license. Found a mistake or an unfair setup? Open an issue. We would rather fix the test than win it.

Charts and the page draft with inline SVG charts are rebuilt from results/results.json. See BENCHMARKS.md.
