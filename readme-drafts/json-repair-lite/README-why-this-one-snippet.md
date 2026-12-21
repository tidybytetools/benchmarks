<!-- DRAFT. Do not publish while tidybytetools/benchmarks is private: the link and the images would not load for readers. -->

## Why this one

Fixes 40/40 broken JSON cases exactly; json_repair fixes 37/40. 3.2 times faster on a 2 MB file.

Where it loses: cold start and peak memory, vs demjson3 (see BENCHMARKS.md).

![json-accuracy](benchmarks/json-accuracy.png)

Full numbers, charts, losses and how to rerun it: [BENCHMARKS.md](BENCHMARKS.md). Benchmark run: 2026-12-21 17:01 UTC.
