<!-- DRAFT. Do not publish while tidybytetools/benchmarks is private: the link and the images would not load for readers. -->

## Why this one

PDF tables: 100.0% of cells in the right place, vs 83.3% for Docling. Ties the best tool tested (PyMuPDF find_tables, 100.0%). doc2md-lite starts in 0.078 s, vs 7.989 s for Docling.

Where it loses: peak memory vs pdfplumber, and files per second vs Camelot stream (see BENCHMARKS.md).

![pdf-tables](benchmarks/pdf-tables.png)

Full numbers, charts, losses and how to rerun it: [BENCHMARKS.md](BENCHMARKS.md). Benchmark run: 2026-12-21 17:01 UTC.
