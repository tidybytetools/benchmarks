import os, json, shutil
from bench import charts as C
from bench.page import headlines
ROOT = C.ROOT
DATE = C.R['meta']['date_utc']
H = {c: h for c, h, n in headlines()}
N = {c: n for c, h, n in headlines()}
# tool -> (chart png, headline category or None, extra honest line)
TOOLS = {
  'json-repair-lite': ('json-accuracy', 'Broken JSON repair', 'Where it loses: cold start and peak memory, vs demjson3 (see BENCHMARKS.md).'),
  'md-chunk-lite': ('chunk-quality', 'Markdown chunking for RAG', ''),
  'pdf-table-pull-lite': ('pdf-tables', 'PDF to Markdown and tables', 'Where it loses: peak memory vs pdfplumber, and files per second vs Camelot stream (see BENCHMARKS.md).'),
  'doc2md-lite': ('pdf-cold-start', 'PDF to Markdown and tables', 'Scanned pages need an OCR engine (the [ocr] extra or tesseract). Without one, scanned pages are skipped.'),
  'html-table-lite': ('html-memory', None, ''),
  'dedupe-contacts-lite': ('dedupe-left', 'Contact list de-duplication', ''),
  'dataset-merge-dedupe': ('dedupe-left', 'Contact list de-duplication', 'This actor runs in the cloud, so its speed and memory are not compared with local tools.'),
}
NOTE = ('<!-- DRAFT. Do not publish while tidybytetools/benchmarks is private: the link and the images would not load for readers. -->')
for tool, (png, cat, extra) in TOOLS.items():
    d = os.path.join(ROOT, 'readme-drafts', tool); os.makedirs(d, exist_ok=True)
    os.makedirs(os.path.join(d, 'benchmarks'), exist_ok=True)
    shutil.copy(os.path.join(ROOT, 'charts', png + '.png'), os.path.join(d, 'benchmarks', png + '.png'))
    if cat:
        h = H.get(cat)
        line = h if h else N.get(cat, '')
    else:
        line = [l for l in open(os.path.join(ROOT, 'readme-drafts', 'html-table-lite', 'BENCHMARKS.md')) if l.startswith('- **HTML tables:**')][0][len('- **HTML tables:** '):].strip()
    md = [NOTE, '', '## Why this one', '', line, '']
    if extra: md += [extra, '']
    md += [f'![{png}](benchmarks/{png}.png)', '', f'Full numbers, charts, losses and how to rerun it: [BENCHMARKS.md](BENCHMARKS.md). Benchmark run: {DATE} UTC.', '']
    open(os.path.join(d, 'README-why-this-one-snippet.md'), 'w').write('\n'.join(md))
print('snippets written')
