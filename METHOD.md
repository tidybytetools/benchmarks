# How the benchmark works, and where it could be unfair

## Rules we follow
- **Known answers.** Every test file is made by a script in `gen/` with a fixed random seed. The right answer is written next to it (`truth*.json`, `cases.json`). No third-party documents are used.
- **Default settings.** Each tool runs with its documented default or recommended setup (see `bench/adapters.py`). Nothing is tuned per file. Where a tool has two common modes, both are listed (for example Camelot lattice and stream, Unstructured fast and hi_res).
- **Same scorer for everyone.** Scores come from `bench/scoring.py`. No tool scores another tool's output.
- **Fresh process per tool.** Each tool runs in its own Python process. One warm-up run happens first so model downloads and disk caches don't count. Then the measured run.
- **Everything is published**: the raw output of every tool on every file (`results/raw/`), losses included.
- **Pinned versions.** `requirements.lock.txt` pins every package. Versions are in the tables.

## Known limits (please open an issue if you see more)
- **Synthetic files.** The PDFs are made with ReportLab and PyMuPDF. Real scans and real reports are messier. Tools trained on real documents (Docling, Unstructured hi_res) may do better on real files than here.
- **Small corpus.** 11 PDFs with tables, 6 layout PDFs, 4 HTML pages, 3 long Markdown guides, 40 broken JSON cases, one 292-row contacts file. Small differences are noise; we call anything within 2% a tie.
- **Truth choices.** A JSON stream cut right after a key (`{"a": 1, "b":`) counts `null` as the right value. Merged table cells may be blank or repeated. NDJSON input is scored as a list of documents.
- **json-repair-lite uses json_repair inside.** Up to 1.0.3 its repair quality matched json_repair by design. From 1.1.0 it adds its own handling and scores higher (see RESULTS.md). What it adds is the CLI, MCP server, NDJSON mode and reports.
- **phone-format-lite uses phonenumbers inside**, so their accuracy matches.
- **dataset-merge-dedupe runs on Apify**, not locally. It needs an `APIFY_TOKEN`. Without one it shows "not run", or the last real result with its date. Its timing includes the network round trip.
- **Unstructured hi_res tables.** In our runs the table model finds the tables but the cells come back empty (unstructured 0.27.39, unstructured-inference 1.6.19, tesseract 5.5). This may be an environment problem. A fix PR is welcome.
- **Docling** is run with its default PDF pipeline (layout model, table model, OCR on bitmaps).
- **Plain-LLM baseline.** It runs only when an API key is set in the environment. It is marked "not run" otherwise.
- **Timings** depend on the machine. The CI runner is a shared 4-CPU GitHub VM. Compare tools within one run, not across runs.
