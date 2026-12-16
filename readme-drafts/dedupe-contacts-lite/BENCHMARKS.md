# Benchmarks for dedupe-contacts-lite

These results come from our benchmark: https://github.com/tidybytetools/benchmarks. Last run: 2026-12-16 00:42 UTC. Every number here comes from results/results.json in that repo.

- **Contact list de-duplication:** No headline, because we do not beat the best other tool here. dedupe-contacts-lite: 0 duplicates left, 1 wrong merge. recordlinkage: 0 left, 1 wrong merge. A tie.

![dedupe-left](benchmarks/dedupe-left.svg)

![dedupe-memory](benchmarks/dedupe-memory.svg)

## Where we lose

- Nothing in this run.

## Numbers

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
