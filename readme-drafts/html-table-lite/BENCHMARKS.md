# Benchmarks for html-table-lite

These results come from our benchmark: https://github.com/tidybytetools/benchmarks. Last run: 2026-12-21 17:01 UTC. Every number here comes from results/results.json in that repo.

- **HTML tables:** Puts 100.0% of HTML table cells in the right place; the best other tool tested, MarkItDown, gets 99.5%. Uses 23.0 MB of memory, vs 76.6 MB for pandas.read_html. Starts in 0.041 s, vs 0.179 s for pandas.read_html.

![html-tables](benchmarks/html-tables.svg)

![html-memory](benchmarks/html-memory.svg)

## Where we lose

- Nothing in this run.

## Numbers

### Web page to Markdown and tables

| Tool | Table grid % | Cell F1 | Text kept | Clutter kept | Token cut % | Cold start s | Peak MB | Install MB | Version |
|---|---|---|---|---|---|---|---|---|---|
| **doc2md-lite (TBT)** | 99.4 | 1 | 1 | 0/20 | 85.4 | 0.099 | 38 | 56.1 | 1.3.0 |
| **html-table-lite (TBT)** | 100 | 1 | - | - | - | 0.041 | 23 | 0 | 1.0.0 |
| pandas.read_html | 96.9 | 0.974 | - | - | - | 0.179 | 76.6 | 97.1 | 3.1.2 |
| MarkItDown | 99.5 | 1 | 1 | 20/20 | 78.3 | 0.426 | 157.8 | 235 | 0.1.10 |
| Docling | 98.1 | 0.997 | 1 | 4/20 | 82.3 | 2 | 396.7 | 1,461.9 | 2.158.0 |
| Unstructured | 99.3 | 1 | 1 | 0/20 | 71.5 | 2.33 | 478.2 | 2,027.6 | 0.27.39 |
| BeautifulSoup get_text | 0 | 0 | 1 | 20/20 | 83.1 | 0.101 | 37.7 | 0.8 | 4.15.0 |

## Run it yourself

```bash
git clone https://github.com/tidybytetools/benchmarks && cd benchmarks
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.lock.txt
.venv/bin/python -m bench.run && .venv/bin/python -m bench.report
```
