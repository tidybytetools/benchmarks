<!-- DRAFT. Do not publish while tidybytetools/benchmarks is private: the link and the images would not load for readers. -->

## Why this one

PDF tables: 100.0% of cells in the right place, vs 83.3% for Docling. Ties the best tool tested (PyMuPDF find_tables, 100.0%). doc2md-lite starts in 0.102 s, vs 9.578 s for Docling.

Scanned pages need an OCR engine (the [ocr] extra or tesseract). Without one, scanned pages are skipped.

![pdf-cold-start](benchmarks/pdf-cold-start.png)

Full numbers, charts, losses and how to rerun it: [BENCHMARKS.md](BENCHMARKS.md). Benchmark run: 2026-12-16 00:42 UTC.
