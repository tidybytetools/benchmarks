# Benchmarks for json-repair-lite

These results come from our benchmark: https://github.com/tidybytetools/benchmarks. Last run: 2026-12-21 17:01 UTC. Every number here comes from results/results.json in that repo.

- **Broken JSON repair:** Fixes 40/40 broken JSON cases exactly; json_repair fixes 37/40. 3.2 times faster on a 2 MB file.

![json-accuracy](benchmarks/json-accuracy.svg)

![json-speed](benchmarks/json-speed.svg)

![json-memory](benchmarks/json-memory.svg)

## Where we lose

- Broken JSON repair: Cold start, seconds: **0.048** (json-repair-lite (TBT)) vs 0.017 (demjson3 (non-strict))
- Broken JSON repair: Peak memory, MB: **45** (json-repair-lite (TBT)) vs 35.2 (demjson3 (non-strict))

## Numbers

### Broken JSON repair

| Tool | Exact % | By kind | 2 MB MB/s | Cold start s | Peak MB | Install MB | Version |
|---|---|---|---|---|---|---|---|
| **json-repair-lite (TBT)** | 100 | fences 4/4, comments 4/4, pythonisms 6/6, types 4/4, quotes 7/7, truncation 8/8, multi 4/4, valid 3/3 | 10.6 | 0.048 | 45 | 0.2 | 1.1.0 |
| json_repair | 92.5 | fences 4/4, comments 4/4, pythonisms 6/6, types 4/4, quotes 7/7, truncation 7/8, multi 2/4, valid 3/3 | 3.33 | 0.031 | 37.3 | 0.2 | 0.64.10 |
| demjson3 (non-strict) | 35 | fences 0/4, comments 3/4, pythonisms 3/6, types 2/4, quotes 3/7, truncation 0/8, multi 0/4, valid 3/3 | 0.55 | 0.017 | 35.2 | 0.3 | 3.0.6 |
| json.loads (no repair) | 10 | fences 0/4, comments 0/4, pythonisms 0/6, types 0/4, quotes 1/7, truncation 0/8, multi 0/4, valid 3/3 | 118.2 | 0.014 | 29 | - | - |

## Run it yourself

```bash
git clone https://github.com/tidybytetools/benchmarks && cd benchmarks
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.lock.txt
.venv/bin/python -m bench.run && .venv/bin/python -m bench.report
```
