<!-- DRAFT. Do not publish while tidybytetools/benchmarks is private: the link and the images would not load for readers. -->

## Why this one

Puts 100.0% of HTML table cells in the right place; the best other tool tested, MarkItDown, gets 99.5%. Uses 23.0 MB of memory, vs 76.6 MB for pandas.read_html. Starts in 0.041 s, vs 0.179 s for pandas.read_html.

![html-memory](benchmarks/html-memory.png)

Full numbers, charts, losses and how to rerun it: [BENCHMARKS.md](BENCHMARKS.md). Benchmark run: 2026-12-21 17:01 UTC.
