# Benchmarks for md-chunk-lite

These results come from our benchmark: https://github.com/tidybytetools/benchmarks. Last run: 2026-12-16 00:42 UTC. Every number here comes from results/results.json in that repo.

- **Markdown chunking for RAG:** Chunking: never cuts a table or a code block (0 broken), and 0.0% of chunks go over 512 tokens. LangChain breaks 20 table pieces and 10 code pieces.

![chunk-quality](benchmarks/chunk-quality.svg)

![chunk-speed](benchmarks/chunk-speed.svg)

![chunk-memory](benchmarks/chunk-memory.svg)

## Where we lose

- Nothing in this run.

## Numbers

### Markdown chunking for RAG

| Tool | Chunks | Mean tok | Max tok | Over 512 % | Tiny % | Tables w/o col names | Broken code | Heading kept % | Token ratio | Cold start s | Peak MB | Install MB | Version |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **md-chunk-lite (TBT)** | 89 | 323.6 | 507 | 0 | 0 | 0 | 0 | 100 | 1.03 | 0.156 | 60.9 | 0.1 | 1.2.0 |
| LangChain header+recursive (tiktoken) | 111 | 247.1 | 505 | 0 | 19.8 | 20 | 10 | 100 | 0.98 | 0.354 | 87.8 | 51.2 | 1.2.0 |
| LlamaIndex Markdown+Sentence | 111 | 251.9 | 493 | 0 | 18.9 | 20 | 22 | 66.7 | 0.999 | 2.08 | 239.9 | 173.4 | 0.14.26 |
| Docling HybridChunker | 146 | 291 | 512 | 0 | 11.6 | 2 | 22 | 100 | 1.52 | 3.92 | 468.5 | 1,461.9 | 2.158.0 |
| Unstructured chunk_by_title | 55 | 470.8 | 863 | 38.2 | 3.6 | 0 | 20 | 60 | 0.927 | 3.25 | 454.1 | 2,027.6 | 0.27.39 |

## Run it yourself

```bash
git clone https://github.com/tidybytetools/benchmarks && cd benchmarks
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.lock.txt
.venv/bin/python -m bench.run && .venv/bin/python -m bench.report
```
