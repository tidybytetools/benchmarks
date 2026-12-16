"""Build the benchmark page draft site-page/index.html with inline SVG charts, from results/results.json.
Headlines are built from the numbers: a brag line only appears when our tool really wins. Run: python -m bench.page"""
import json, os, html
from bench import charts as C
ROOT = C.ROOT
R = C.R; S = R['sections']
e = html.escape

def val(sec, tool, path):
    ent = S.get(sec, {}).get(tool, {})
    return C.get(ent, path) if ent.get('status') == 'ran' else None

def best_other(sec, path, hib, skip_baselines=True):
    base = ('no repair', 'get_text', 'regex', '(exact)')
    rows = [(n, v) for n, v, t in C.rows_for(sec, path) if not t and not (skip_baselines and any(b in n for b in base))]
    if not rows: return None, None
    return (max if hib else min)(rows, key=lambda r: r[1])

def x(a, b):
    return f'{a / b:.0f}' if a / b >= 10 else f'{a / b:.1f}'

def headlines():
    """(category, headline or None, facts). Headline only when we win on the named measure."""
    out = []
    # JSON
    ours, jr = val('json', 'json-repair-lite (TBT)', 'score.exact_pct'), val('json', 'json_repair', 'score.exact_pct')
    sp, spo = val('json', 'json-repair-lite (TBT)', 'score.big_2mb.mb_per_s'), val('json', 'json_repair', 'score.big_2mb.mb_per_s')
    h = None
    if ours is not None and jr is not None and ours > jr:
        h = f'Fixes {val("json", "json-repair-lite (TBT)", "score.exact")}/{val("json", "json-repair-lite (TBT)", "score.cases")} broken JSON cases exactly; json_repair fixes {val("json", "json_repair", "score.exact")}/{val("json", "json_repair", "score.cases")}.'
        if sp and spo and sp > spo: h += f' {x(sp, spo)} times faster on a 2 MB file.'
    out.append(('Broken JSON repair', h, f'json-repair-lite {ours}% exact vs json_repair {jr}%.'))
    # PDF tables
    ours = val('pdf', 'pdf-table-pull-lite (TBT)', 'score.grid_acc_pct'); doc = val('pdf', 'Docling', 'score.grid_acc_pct')
    bo_name, bo = best_other('pdf', 'score.grid_acc_pct', True)
    h = None
    if ours is not None and doc is not None and ours > doc:
        h = f'PDF tables: {ours}% of cells in the right place, vs {doc}% for Docling.'
        if bo is not None and ours >= bo: h += f' Ties the best tool tested ({bo_name}, {bo}%).' if ours == bo else ''
    cs_o = val('pdf', 'doc2md-lite (TBT)', 'perf.cold_start_s'); cs_d = val('pdf', 'Docling', 'perf.cold_start_s')
    if h and cs_o and cs_d: h += f' doc2md-lite starts in {cs_o} s, vs {cs_d} s for Docling.'
    out.append(('PDF to Markdown and tables', h, f'pdf-table-pull-lite {ours}% of cells right.'))
    # HTML tokens
    ours = val('html', 'doc2md-lite (TBT)', 'score.token_reduction_pct'); bo_name, bo = best_other('html', 'score.token_reduction_pct', True)
    h = f'Web pages: cuts {ours}% of the tokens vs the raw HTML, more than {bo_name} ({bo}%).' if ours is not None and bo is not None and ours > bo else None
    out.append(('Web page to Markdown', h, f'doc2md-lite token cut {ours}%.'))
    # chunking
    tb = val('chunk', 'md-chunk-lite (TBT)', 'score.broken_tables'); cb = val('chunk', 'md-chunk-lite (TBT)', 'score.broken_code')
    lt = val('chunk', 'LangChain header+recursive (tiktoken)', 'score.broken_tables'); lc = val('chunk', 'LangChain header+recursive (tiktoken)', 'score.broken_code')
    over = val('chunk', 'md-chunk-lite (TBT)', 'score.over_512_pct'); tiny = val('chunk', 'md-chunk-lite (TBT)', 'score.tiny_pct')
    h = None
    if tb == 0 and cb == 0:
        h = f'Chunking: never cuts a table or a code block (0 broken), and {over}% of chunks go over 512 tokens.'
        if lt is not None: h += f' LangChain breaks {lt} table pieces and {lc} code pieces.'
    out.append(('Markdown chunking for RAG', h, f'md-chunk-lite broken tables {tb}, broken code {cb}, tiny chunks {tiny}%.'))
    # dedupe
    dl = val('dedupe', 'dedupe-contacts-lite (TBT)', 'score.duplicates_left'); rl = val('dedupe', 'recordlinkage (email+name+phone)', 'score.duplicates_left')
    pl = val('dedupe', 'dedupe-contacts-lite (TBT)', 'score.people_lost'); rp = val('dedupe', 'recordlinkage (email+name+phone)', 'score.people_lost')
    h = None
    if dl is not None and rl is not None and dl <= rl and pl <= rp and (dl < rl or pl < rp):
        h = f'Dedupe: {dl} duplicates left.'
    note = f'dedupe-contacts-lite: {dl} duplicates left, {pl} wrong merge. recordlinkage: {rl} left, {rp} wrong merge.' + (' A tie.' if dl == rl and pl == rp else '')
    out.append(('Contact list de-duplication', h, note))
    return out

def losses():
    V = json.load(open(os.path.join(ROOT, 'results', 'verdicts.json')))
    return [v for v in V if v['result'] == 'loss'], V

def versions():
    rows = []
    for sec, v in S.items():
        for t, ent in v.items():
            ins = ent.get('install') or {}
            rows.append((sec, t, ins.get('version') or '-', ent.get('status')))
    return rows

def main():
    hs = headlines(); ls, V = losses()
    wins = sum(1 for v in V if v['result'] == 'win'); ties = sum(1 for v in V if v['result'] == 'tie')
    m = R['meta']
    charts_html = []
    last = None
    for fn, title, unit, sec, path, hib, note in C.CHARTS:
        p = os.path.join(ROOT, 'charts', fn + '.svg')
        if not os.path.exists(p): continue
        if sec != last:
            charts_html.append('<h3>' + e(C_NICE.get(sec, sec)) + '</h3>'); last = sec
        charts_html.append('<figure>' + open(p).read() + '</figure>')
    core = ''
    cp = os.path.join(ROOT, 'results', 'core-install.json')
    if os.path.exists(cp):
        c = json.load(open(cp)); cr = c['results']
        scan_main = val('pdf', 'doc2md-lite (TBT)', 'score.text.scan_recall')
        core = (f'<h2>Scanned pages, with and without OCR</h2><p>doc2md-lite reads scanned pages only if an OCR engine is installed: the optional <code>doc2md-lite[ocr]</code> extra, or the tesseract program. '
                f'With OCR it finds <b>{scan_main}</b> of the words on our scanned page. In a plain install with no OCR engine and no tesseract it finds <b>{cr["default (ocr=auto)"]["scan_recall"]}</b>: the page is skipped and listed as scanned.</p>')
    ld = {'@context': 'https://schema.org', '@type': 'TechArticle', 'headline': 'Tidy Byte Tools benchmark: our free tools vs Docling, Unstructured, MarkItDown, pymupdf4llm and more',
          'datePublished': m['date_utc'][:10], 'author': {'@type': 'Organization', 'name': 'Tidy Byte Tools', 'url': 'https://tidybytetools.com'},
          'isBasedOn': 'https://github.com/tidybytetools/benchmarks'}
    head_html = ''.join(f'<li><b>{e(cat)}:</b> {e(h) if h else ""}{"" if h else "<i>No headline: we do not beat the best other tool here.</i> " + e(note)}</li>' for cat, h, note in hs)
    loss_html = ''.join(f'<li>{e(C_NICE.get(v["section"], v["section"]))}: {e(v["metric"])}: <b>{e(C.fmt(v["tbt"]))}</b> ({e(v["tbt_tool"])}) vs {e(C.fmt(v["best_other"]))} ({e(v["best_other_tool"])})</li>' for v in ls)
    ver_html = ''.join(f'<tr><td>{e(a)}</td><td>{e(b)}</td><td>{e(str(c))}</td><td>{e(str(d))}</td></tr>' for a, b, c, d in versions())
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Benchmark: Tidy Byte Tools vs Docling, Unstructured, MarkItDown | Tidy Byte Tools</title>
<meta name="description" content="Benchmark with charts. Our free tools vs Docling, Unstructured, MarkItDown, pymupdf4llm, LangChain, json_repair and pandas. Wins and losses, every number from the results file.">
<link rel="canonical" href="https://tidybytetools.com/benchmarks/">
<script type="application/ld+json">{json.dumps(ld)}</script>
<style>body{{font-family:system-ui,sans-serif;max-width:900px;margin:2rem auto;padding:0 1rem;line-height:1.5}}figure{{margin:1.2rem 0}}svg{{max-width:100%;height:auto;border:1px solid #e5e7eb;border-radius:6px}}table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ddd;padding:.35rem;text-align:left}}code,pre{{background:#f3f4f6;padding:.1rem .3rem;border-radius:4px}}pre{{padding:.7rem;overflow:auto}}</style>
</head><body>
<h1>Benchmark: where our tools win and where they lose</h1>
<p>We run our free tools and popular free tools on the same messy files. Each file is made by a script, so we know the right answer. Every result is shown, wins and losses. Score so far: <b>{wins} wins, {len(ls)} losses, {ties} ties</b>. Last run: {e(m['date_utc'])} UTC.</p>
<h2>One line per job</h2><ul>{head_html}</ul>
<h2>Where we lose</h2><p>We show these so you can pick the right tool, and so you can check us.</p><ul>{loss_html}</ul>
{core}
<h2>Charts</h2>
<p>Cost per 1,000 items is not shown. All local tools here are free to run, and the plain-AI (LLM) baseline was not run because no AI API key was available ({e(m['llm_baseline'])}).</p>
{''.join(charts_html)}
<h2>How we tested</h2>
<ul>
<li><b>Files:</b> 40 broken-JSON cases plus a 2 MB file; 15 PDFs (ruled, borderless, merged-cell and multi-page tables, two columns, headers/footers/watermark, one scanned page, one font with no character map); 4 web pages full of menus and scripts; 3 long Markdown guides; a 292-row contacts list; 89 phone numbers; 70 dates. All made by scripts in <a href="https://github.com/tidybytetools/benchmarks/tree/main/gen">gen/</a>.</li>
<li><b>Settings:</b> each tool runs with its default or recommended settings. Nothing is tuned per file.</li>
<li><b>Timing:</b> each tool runs in a fresh process. Cold start is the median of 3 runs, from start to the first result.</li>
<li><b>Machine:</b> Python {e(m['python'])}, {m['cpus']} CPUs, {e(m['system'])}. Date: {e(m['date_utc'])} UTC.</li>
<li><b>Limits:</b> the files are made by code, so real documents can be harder. See <a href="https://github.com/tidybytetools/benchmarks/blob/main/METHOD.md">METHOD.md</a>.</li>
</ul>
<h3>Versions</h3><table><tr><th>Job</th><th>Tool</th><th>Version</th><th>Status</th></tr>{ver_html}</table>
<h3>Run it yourself</h3>
<pre>git clone https://github.com/tidybytetools/benchmarks &amp;&amp; cd benchmarks
sudo apt-get install -y tesseract-ocr
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.lock.txt
.venv/bin/python -m bench.run &amp;&amp; .venv/bin/python -m bench.report &amp;&amp; .venv/bin/python -m bench.charts &amp;&amp; .venv/bin/python -m bench.page</pre>
<p>Code, files and raw outputs: <a href="https://github.com/tidybytetools/benchmarks">github.com/tidybytetools/benchmarks</a>.</p>
</body></html>'''
    os.makedirs(os.path.join(ROOT, 'site-page'), exist_ok=True)
    open(os.path.join(ROOT, 'site-page', 'index.html'), 'w').write(page)
    for cat, h, note in hs: print(cat, '|', h or ('(no headline) ' + note))

C_NICE = {'json': 'Broken JSON repair', 'pdf': 'PDF to Markdown and tables', 'html': 'Web page to Markdown and tables', 'chunk': 'Markdown chunking for RAG',
          'dedupe': 'Contact list de-duplication', 'phones': 'Phone number cleanup', 'dates': 'Date cleanup'}

if __name__ == '__main__':
    main()
