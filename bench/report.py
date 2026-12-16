"""results/results.json -> RESULTS.md (plain summary + tables) and site-page/index.html (draft page for tidybytetools.com)."""
import json, os, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(ROOT, 'results', 'results.json')))
S = R['sections']
TICKS = chr(96) * 3
def tbt(name): return '(TBT' in name
def get(e, path):
    v = e
    for p in path.split('.'):
        if not isinstance(v, dict) or p not in v: return None
        v = v[p]
    return v
def num(v):
    if isinstance(v, str) and '/' in v:
        a, b = v.split('/'); return float(a) / float(b) if float(b) else None
    return v if isinstance(v, (int, float)) else None

METRICS = [
    ('json', 'Broken-JSON cases fixed exactly (type-safe), %', 'score.exact_pct', True),
    ('json', 'Cold start, seconds', 'perf.cold_start_s', False),
    ('json', 'Peak memory, MB', 'perf.peak_rss_mb', False),
    ('json', '2 MB file speed, MB/s', 'score.big_2mb.mb_per_s', True),
    ('json', 'Install size, MB', 'install.install_mb', False),
    ('pdf', 'PDF table cells in the right place, %', 'score.grid_acc_pct', True),
    ('pdf', 'PDF table cell F1', 'score.cell_f1', True),
    ('pdf', 'Two-column reading order (1 = perfect)', 'score.text.order', True),
    ('pdf', 'Scanned page text found (0-1)', 'score.text.scan_recall', True),
    ('pdf', 'Broken-font (CID) page text found (0-1)', 'score.text.cid_recall', True),
    ('pdf', 'Running headers/footers/watermarks left in', 'score.text.boiler_hits', False),
    ('pdf', 'Cold start, seconds', 'perf.cold_start_s', False),
    ('pdf', 'Peak memory, MB', 'perf.peak_rss_mb', False),
    ('pdf', 'Files per second', 'perf.items_per_s', True),
    ('pdf', 'Install size, MB', 'install.install_mb', False),
    ('html', 'HTML table cells in the right place, %', 'score.grid_acc_pct', True),
    ('html', 'Article text kept (0-1)', 'score.body_recall', True),
    ('html', 'Token cut vs raw HTML, %', 'score.token_reduction_pct', True),
    ('html', 'Page clutter kept (menus, cookie bar, footer)', 'score.boilerplate_kinds_kept', False),
    ('html', 'Cold start, seconds', 'perf.cold_start_s', False),
    ('html', 'Peak memory, MB', 'perf.peak_rss_mb', False),
    ('html', 'Install size, MB', 'install.install_mb', False),
    ('chunk', 'Chunks over the 512-token budget, %', 'score.over_512_pct', False),
    ('chunk', 'Table pieces that lost their column names', 'score.broken_tables', False),
    ('chunk', 'Code pieces cut without fences', 'score.broken_code', False),
    ('chunk', 'Chunks that keep their heading, %', 'score.heading_kept_pct', True),
    ('chunk', 'Tiny chunks (<64 tokens), %', 'score.tiny_pct', False),
    ('chunk', 'Cold start, seconds', 'perf.cold_start_s', False),
    ('chunk', 'Peak memory, MB', 'perf.peak_rss_mb', False),
    ('chunk', 'Install size, MB', 'install.install_mb', False),
    ('dedupe', 'Duplicates left', 'score.duplicates_left', False),
    ('dedupe', 'Different people wrongly merged', 'score.people_lost', False),
    ('phones', 'Phone numbers right (E.164), %', 'score.accuracy_pct', True),
]
NICE = {'json': 'Broken JSON repair', 'pdf': 'PDF to Markdown and tables', 'html': 'Web page (HTML) to Markdown and tables', 'chunk': 'Markdown chunking for RAG',
        'dedupe': 'CSV de-duplication (contacts)', 'phones': 'Phone number cleanup', 'dates': 'Date cleanup'}
BASELINES = ('no repair', 'get_text', 'regex', '(exact)')

def verdicts():
    out = []
    for sec, label, path, hib in METRICS:
        ents = S.get(sec, {})
        ran = {k: v for k, v in ents.items() if v.get('status') == 'ran' and num(get(v, path)) is not None}
        t = {k: num(get(v, path)) for k, v in ran.items() if tbt(k)}
        c = {k: num(get(v, path)) for k, v in ran.items() if not tbt(k) and not any(b in k for b in BASELINES)}
        if not t or not c: continue
        pick = max if hib else min
        tk = pick(t, key=t.get); ck = pick(c, key=c.get); tv, cv = t[tk], c[ck]
        timing = 'seconds' in label or 'per second' in label or 'MB/s' in label
        tol = max(0.01, 0.10 * max(abs(tv), abs(cv))) if timing else max(1e-9, 0.02 * max(abs(tv), abs(cv)))
        same = abs(tv - cv) <= tol
        res = 'tie' if same else ('win' if (tv > cv) == hib else 'loss')
        out.append({'section': sec, 'metric': label, 'result': res, 'tbt_tool': tk, 'tbt': tv, 'best_other_tool': ck, 'best_other': cv})
    return out

def fmt(v):
    if v is None: return '-'
    if isinstance(v, float): return f'{v:.3g}' if abs(v) < 10 else f'{v:,.1f}'.rstrip('0').rstrip('.')
    return str(v)

COLS = {
    'json': [('Exact %', 'score.exact_pct'), ('By kind', 'score.by_category'), ('2 MB MB/s', 'score.big_2mb.mb_per_s')],
    'pdf': [('Table grid %', 'score.grid_acc_pct'), ('Cell F1', 'score.cell_f1'), ('Read order', 'score.text.order'), ('Scan text', 'score.text.scan_recall'),
            ('CID text', 'score.text.cid_recall'), ('Header/footer left', 'score.text.boiler_hits'), ('Out tokens', 'score.output_tokens')],
    'html': [('Table grid %', 'score.grid_acc_pct'), ('Cell F1', 'score.cell_f1'), ('Text kept', 'score.body_recall'), ('Clutter kept', 'score.boilerplate_kinds_kept'),
             ('Token cut %', 'score.token_reduction_pct')],
    'chunk': [('Chunks', 'score.chunks'), ('Mean tok', 'score.tok_mean'), ('Max tok', 'score.tok_max'), ('Over 512 %', 'score.over_512_pct'), ('Tiny %', 'score.tiny_pct'),
              ('Tables w/o col names', 'score.broken_tables'), ('Broken code', 'score.broken_code'), ('Heading kept %', 'score.heading_kept_pct'), ('Token ratio', 'score.token_ratio')],
    'dedupe': [('Rows kept', 'score.rows_kept'), ('True unique', 'score.true_unique'), ('Dupes left', 'score.duplicates_left'), ('People lost', 'score.people_lost'), ('Caught by kind', 'score.caught_by_kind')],
    'phones': [('Right %', 'score.accuracy_pct')], 'dates': [('Right %', 'score.accuracy_pct')],
}
PERF = [('Cold start s', 'perf.cold_start_s'), ('Per sec', 'perf.items_per_s'), ('Peak MB', 'perf.peak_rss_mb'), ('1-file MB', 'perf.one_file_peak_mb'), ('Install MB', 'install.install_mb'), ('Deps', 'install.deps'), ('Version', 'install.version')]

def table_md(sec):
    cols = COLS[sec] + PERF
    lines = ['| Tool | ' + ' | '.join(c for c, _ in cols) + ' |', '|' + '---|' * (len(cols) + 1)]
    for name, e in S[sec].items():
        if e.get('status') != 'ran':
            lines.append(f'| {name} | ' + ' | '.join([f"{e.get('status')}: {str(e.get('error', ''))[:80]}"] + [''] * (len(cols) - 1)) + ' |'); continue
        cells = []
        for _, p in cols:
            v = get(e, p)
            if isinstance(v, dict): v = ', '.join(f'{k} {x}' for k, x in v.items())
            cells.append(fmt(v))
        note = f" (from {e['carried_over_from']})" if e.get('carried_over_from') else ''
        lines.append(f"| {'**' + name + '**' if tbt(name) else name}{note} | " + ' | '.join(cells) + ' |')
    return '\n'.join(lines)

def main():
    V = verdicts(); json.dump(V, open(os.path.join(ROOT, 'results', 'verdicts.json'), 'w'), indent=1)
    wins = [v for v in V if v['result'] == 'win']; losses = [v for v in V if v['result'] == 'loss']; ties = [v for v in V if v['result'] == 'tie']
    m = R['meta']
    md = ['# Tidy Byte Tools benchmark', '',
          'We run our free tools and the popular free alternatives on the same messy files, then score each one against the right answer.',
          'Every file is made by the scripts in [gen/](gen/), so the right answer is known exactly. Nothing is hand-picked: every tool, every file and every score is here, including the ones we lose.', '',
          f"Last run: {m['date_utc']} UTC, Python {m['python']}, {m['cpus']} CPUs, {m['system']}. Tokens are counted with {m['tokenizer']}.", '',
          f"**Plain-AI baseline (asking an LLM to do the job):** {m['llm_baseline']}.", '',
          f'## Summary: {len(wins)} wins, {len(losses)} losses, {len(ties)} ties', '',
          'Each line compares our best tool with the best other tool on one measure. Simple baselines (plain json.loads, BeautifulSoup text, a regex, exact-row pandas) are shown in the tables but not counted here.', '',
          '### Where we win', '']
    for v in wins: md.append(f"- {NICE[v['section']]}: {v['metric']}: **{fmt(v['tbt'])}** ({v['tbt_tool']}) vs {fmt(v['best_other'])} ({v['best_other_tool']})")
    md += ['', '### Where we lose', '']
    for v in losses: md.append(f"- {NICE[v['section']]}: {v['metric']}: **{fmt(v['tbt'])}** ({v['tbt_tool']}) vs {fmt(v['best_other'])} ({v['best_other_tool']})")
    md += ['', '### Ties (within 2%)', '']
    for v in ties: md.append(f"- {NICE[v['section']]}: {v['metric']}: {fmt(v['tbt'])} ({v['tbt_tool']}) vs {fmt(v['best_other'])} ({v['best_other_tool']})")
    md += ['', '### Against the big parsers (Docling and Unstructured)', '', 'Our tools are built to start fast and stay small, with no PyTorch. This compares our best tool with the better of Docling and Unstructured on each measure.', '']
    for sec, label, path, hib in METRICS:
        if sec not in ('pdf', 'html', 'chunk'): continue
        ents = S.get(sec, {})
        t = {k: num(get(v, path)) for k, v in ents.items() if tbt(k) and v.get('status') == 'ran' and num(get(v, path)) is not None}
        h = {k: num(get(v, path)) for k, v in ents.items() if ('Docling' in k or 'Unstructured' in k) and v.get('status') == 'ran' and num(get(v, path)) is not None}
        if not t or not h: continue
        pick = max if hib else min
        tk = pick(t, key=t.get); hk = pick(h, key=h.get)
        better = t[tk] == h[hk] and 'same' or (('better' if (t[tk] > h[hk]) == hib else 'worse'))
        md.append(f"- {NICE[sec]}: {label}: {fmt(t[tk])} ({tk}) vs {fmt(h[hk])} ({hk}): **{better}**")
    core_p = os.path.join(ROOT, 'results', 'core-install.json')
    if os.path.exists(core_p):
        c = json.load(open(core_p)); cr = c['results']
        md += ['', '### Scanned pages: with and without OCR', '',
               'doc2md-lite 1.3.0 reads scanned pages only when an OCR engine is there: the optional `doc2md-lite[ocr]` extra (RapidOCR), or the tesseract program. The main run above shares an environment with Docling and Unstructured, which install RapidOCR, so its scanned-page score includes OCR.', '',
               '| Setup | Scanned page text found (0-1) | Reading order | Header/footer left | PDF table cells right |', '|---|---|---|---|---|',
               f"| Main run (RapidOCR present, so OCR is used) | {fmt(get(S['pdf'].get('doc2md-lite (TBT)', {}), 'score.text.scan_recall'))} | {fmt(get(S['pdf'].get('doc2md-lite (TBT)', {}), 'score.text.order'))} | {fmt(get(S['pdf'].get('doc2md-lite (TBT)', {}), 'score.text.boiler_hits'))} of 12 | {fmt(get(S['pdf'].get('doc2md-lite (TBT)', {}), 'score.grid_acc_pct'))}% |",
               f"| Core install, no OCR engine, no tesseract ({', '.join(c['versions'][k] and k + ' ' + c['versions'][k] for k in c['versions'])}) | {cr['default (ocr=auto)']['scan_recall']} (page skipped and listed as scanned) | {cr['default (ocr=auto)']['order']} | {cr['default (ocr=auto)']['boiler_hits']} of 12 | {cr['doc2md-lite (auto)']['grid_acc_pct']}% |",
               '', f"Core check: OCR packages present = {c['ocr_packages_present'] or 'none'}; tesseract on PATH = {c['tesseract_on_path']}. Details in [results/core-install.json](results/core-install.json). Re-run with `python -m bench.core_check`.", '']
    md += ['', 'What we plan to fix is in [GAPS.md](GAPS.md). Notes on fairness are in [METHOD.md](METHOD.md).', '', '## How to read the numbers', '',
           '- **Cold start**: a fresh process, from start until the first file is done (imports included). Model downloads happen in a warm-up run first and are not counted.',
           '- **Cold start** is the median of 3 fresh runs. **Peak MB**: the most memory the process used on the whole test set (VmHWM); **1-file MB** is the same for one small file. **Install MB / Deps**: size on disk of the package and everything it pulls in, and how many packages that is.',
           '- **Table grid %**: table cells with the right text in the right row and column. Merged cells may be blank or repeated. **Cell F1** checks cell text only, not position.',
           '- **Read order**: a two-column page; 1.0 means every paragraph came out in reading order.',
           '- **Scan text / CID text**: share of words found on an image-only page, and on a page whose font has no character map.',
           '- **Chunking**: 512-token budget (cl100k). Until Dec 15, 2026 md-chunk-lite counted characters and got 2,000 characters; from md-chunk-lite 1.2.0 it gets the same 512-token budget. A table piece "without column names" holds table cells but not the header.',
           '- **Exact %** for JSON: the repaired value equals the expected value with the same types ("123" stays a string, 123 stays a number).', '']
    for sec in S:
        md += [f'## {NICE.get(sec, sec)}', '', table_md(sec), '']
    md += ['## Run it yourself', '', TICKS + 'bash', 'sudo apt-get install -y tesseract-ocr', 'uv venv .venv --python 3.12',
           'uv pip install --python .venv/bin/python --index-strategy unsafe-best-match \\', '  --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.lock.txt',
           '.venv/bin/python -m bench.run && .venv/bin/python -m bench.report', TICKS, '',
           'Raw outputs of every tool are in [results/raw/](results/raw/). The GitHub Action re-runs everything every Monday and on demand.', '']
    open(os.path.join(ROOT, 'RESULTS.md'), 'w').write('\n'.join(md))
    site(V, wins, losses, ties)
    print(f'{len(wins)} wins, {len(losses)} losses, {len(ties)} ties')

def site(V, wins, losses, ties):
    e = html.escape
    def rows(vs): return ''.join(f"<tr><td>{e(NICE[v['section']])}</td><td>{e(v['metric'])}</td><td><b>{e(fmt(v['tbt']))}</b> <small>{e(v['tbt_tool'])}</small></td><td>{e(fmt(v['best_other']))} <small>{e(v['best_other_tool'])}</small></td></tr>" for v in vs)
    head = '<tr><th>Job</th><th>Measure</th><th>Tidy Byte Tools</th><th>Best other free tool</th></tr>'
    ld = {'@context': 'https://schema.org', '@type': 'TechArticle', 'headline': 'Tidy Byte Tools benchmark: our free tools vs Docling, Unstructured, MarkItDown, pymupdf4llm and more',
          'datePublished': R['meta']['date_utc'][:10], 'author': {'@type': 'Organization', 'name': 'Tidy Byte Tools', 'url': 'https://tidybytetools.com'},
          'isBasedOn': 'https://github.com/tidybytetools/benchmarks', 'about': ['PDF parsing', 'JSON repair', 'RAG chunking', 'HTML to Markdown']}
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Benchmark: Tidy Byte Tools vs Docling, Unstructured, MarkItDown | Tidy Byte Tools</title>
<meta name="description" content="Open, re-runnable benchmark. Our free tools vs Docling, Unstructured, MarkItDown, pymupdf4llm, LangChain and json_repair on PDFs, HTML, broken JSON, chunking and CSVs. Wins and losses.">
<link rel="canonical" href="https://tidybytetools.com/benchmarks/">
<script type="application/ld+json">{json.dumps(ld)}</script>
<style>body{{font-family:system-ui,sans-serif;max-width:960px;margin:2rem auto;padding:0 1rem;line-height:1.5}}table{{border-collapse:collapse;width:100%;margin:1rem 0}}td,th{{border:1px solid #ddd;padding:.4rem;text-align:left;vertical-align:top}}small{{color:#666}}</style>
</head><body>
<h1>Benchmark: where our tools win and where they lose</h1>
<p>We run our free tools and the popular free ones on the same messy files and score each against the right answer. Every file is made by a script, so the right answer is known. Every result is shown, including our losses. Last run: {e(R['meta']['date_utc'])} UTC.</p>
<p><b>{len(wins)} wins, {len(losses)} losses, {len(ties)} ties.</b> Code, files and raw outputs: <a href="https://github.com/tidybytetools/benchmarks">github.com/tidybytetools/benchmarks</a>. It re-runs every week.</p>
<h2>Where we win</h2><table>{head}{rows(wins)}</table>
<h2>Where we lose</h2><table>{head}{rows(losses)}</table>
<h2>Ties</h2><table>{head}{rows(ties)}</table>
<p>Asking an LLM to do the same jobs: {e(R['meta']['llm_baseline'])}.</p>
<p>Full tables: <a href="https://github.com/tidybytetools/benchmarks/blob/main/RESULTS.md">RESULTS.md</a>. What we are fixing: <a href="https://github.com/tidybytetools/benchmarks/blob/main/GAPS.md">GAPS.md</a>.</p>
</body></html>'''
    os.makedirs(os.path.join(ROOT, 'site-page'), exist_ok=True)
    open(os.path.join(ROOT, 'site-page', 'index.html'), 'w').write(page)
    from bench import page as visual_page   # the page with inline SVG charts replaces the plain table page
    visual_page.main()

if __name__ == '__main__':
    main()
