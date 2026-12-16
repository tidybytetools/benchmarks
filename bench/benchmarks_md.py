
"""Write BENCHMARKS.md (with charts) from results/results.json, for this repo and for each tool repo.
Every number is read from results. Run: python -m bench.benchmarks_md"""
import json, os
from bench import charts as C
from bench.page import headlines, C_NICE
ROOT = C.ROOT; S = C.R['sections']
TICKS = chr(96) * 3

TOOLS = {
    'json-repair-lite': (['json'], ['json-accuracy', 'json-speed', 'json-memory']),
    'md-chunk-lite': (['chunk'], ['chunk-quality', 'chunk-speed', 'chunk-memory']),
    'pdf-table-pull-lite': (['pdf'], ['pdf-tables', 'pdf-speed', 'pdf-memory']),
    'doc2md-lite': (['pdf', 'html'], ['pdf-tables', 'pdf-cold-start', 'html-token-cut']),
    'html-table-lite': (['html'], ['html-tables', 'html-memory']),
    'dedupe-contacts-lite': (['dedupe'], ['dedupe-left', 'dedupe-memory']),
    'dataset-merge-dedupe': (['dedupe'], ['dedupe-left']),
}

def block(sec):
    from bench.report import COLS, PERF, get, fmt
    cols = COLS[sec] + [p for p in PERF if p[0] in ('Cold start s', 'Peak MB', 'Install MB', 'Version')]
    out = ['| Tool | ' + ' | '.join(c for c, _ in cols) + ' |', '|' + '---|' * (len(cols) + 1)]
    for name, e in S[sec].items():
        if e.get('status') != 'ran':
            out.append(f'| {name} | ' + ' | '.join([e.get('status')] + [''] * (len(cols) - 1)) + ' |'); continue
        cells = []
        for _, p in cols:
            v = get(e, p)
            if isinstance(v, dict): v = ', '.join(f'{k} {x}' for k, x in v.items() if k != 'docs')
            cells.append(fmt(v))
        out.append(f"| {'**' + name + '**' if '(TBT' in name else name} | " + ' | '.join(cells) + ' |')
    return '\n'.join(out)

def write(path, secs, chart_files, title, chart_prefix):
    m = C.R['meta']
    names = {C_NICE.get(s) for s in secs} | ({'Web page to Markdown'} if 'html' in secs else set())
    hs = [h for h in headlines() if h[0] in names]
    if title.endswith('html-table-lite'):
        # the page headline for web pages is about doc2md-lite; html-table-lite gets its own line from the verdicts
        VV = json.load(open(os.path.join(ROOT, 'results', 'verdicts.json')))
        mine = {v['metric']: v for v in VV if v['tbt_tool'] == 'html-table-lite (TBT)'}
        acc, mem, cold = mine.get('HTML table cells in the right place, %'), mine.get('Peak memory, MB'), mine.get('Cold start, seconds')
        parts = []
        if acc: parts.append(f"Puts {acc['tbt']}% of HTML table cells in the right place; the best other tool tested, {acc['best_other_tool']}, gets {acc['best_other']}%.")
        if mem and mem['result'] == 'win': parts.append(f"Uses {mem['tbt']} MB of memory, vs {mem['best_other']} MB for {mem['best_other_tool']}.")
        if cold and cold['result'] == 'win': parts.append(f"Starts in {cold['tbt']} s, vs {cold['best_other']} s for {cold['best_other_tool']}.")
        hs = [('HTML tables', ' '.join(parts), '')]
    md = [f'# {title}', '', f'These results come from our benchmark: https://github.com/tidybytetools/benchmarks. Last run: {m["date_utc"]} UTC. Every number here comes from results/results.json in that repo.', '']
    for cat, h, note in hs:
        md.append(f'- **{cat}:** {h if h else "No headline, because we do not beat the best other tool here. " + note}')
    md.append('')
    for fn in chart_files:
        if os.path.exists(os.path.join(ROOT, 'charts', fn + '.svg')):
            md += [f'![{fn}]({chart_prefix}{fn}.svg)', '']
    V = json.load(open(os.path.join(ROOT, 'results', 'verdicts.json')))
    ls = [v for v in V if v['result'] == 'loss' and v['section'] in secs]
    md += ['## Where we lose', '']
    md += [f'- {C_NICE.get(v["section"], v["section"])}: {v["metric"]}: **{C.fmt(v["tbt"])}** ({v["tbt_tool"]}) vs {C.fmt(v["best_other"])} ({v["best_other_tool"]})' for v in ls] or ['- Nothing in this run.']
    cp = os.path.join(ROOT, 'results', 'core-install.json')
    if 'pdf' in secs and os.path.exists(cp):
        c = json.load(open(cp))
        md += ['', f'Scanned pages: doc2md-lite finds {S["pdf"]["doc2md-lite (TBT)"]["score"]["text"]["scan_recall"]} of the words when an OCR engine is installed (the [ocr] extra or tesseract), and {c["results"]["default (ocr=auto)"]["scan_recall"]} in a plain install with no OCR engine.']
    md += ['', '## Numbers', '']
    for sec in secs:
        md += [f'### {C_NICE.get(sec, sec)}', '', block(sec), '']
    md += ['## Run it yourself', '', TICKS + 'bash', 'git clone https://github.com/tidybytetools/benchmarks && cd benchmarks',
           'uv venv .venv --python 3.12', 'uv pip install --python .venv/bin/python --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.lock.txt',
           '.venv/bin/python -m bench.run && .venv/bin/python -m bench.report', TICKS, '']
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write('\n'.join(md))

def main():
    write(os.path.join(ROOT, 'BENCHMARKS.md'), ['json', 'pdf', 'html', 'chunk', 'dedupe'], [c[0] for c in C.CHARTS], 'Benchmarks: Tidy Byte Tools vs other free tools', 'charts/')
    for repo, (secs, ch) in TOOLS.items():
        write(os.path.join(ROOT, 'readme-drafts', repo, 'BENCHMARKS.md'), secs, ch, f'Benchmarks for {repo}', 'benchmarks/')
    print('wrote BENCHMARKS.md and readme-drafts/*/BENCHMARKS.md')

if __name__ == '__main__':
    main()
