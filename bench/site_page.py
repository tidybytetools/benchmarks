"""Build the live site page /benchmarks/ inside the site's own header and footer, from results/results.json.
Usage: python -m bench.site_page /workspace/benchmark-site-clone
Charts are inline SVG made by bench.charts from the same results file."""
import json, os, re, sys, html
from bench import charts as C, page as P
ROOT = C.ROOT; R = C.R; S = R['sections']
e = html.escape
SITE_LINK = 'https://tidybytetools.com/benchmarks/'

def cost_section():
    """Cost per 1,000 items. The benchmark does not measure money, so this uses the published Apify prices of our hosted
    versions (list price files in the actor folders) and says so. Other tools in the test are free local libraries."""
    rows = []
    for job, unit, price in [
        ('JSON repair (hosted)', 'JSON document saved', 0.001),
        ('Doc to Markdown (hosted)', 'file converted (PDF up to 20 pages)', 0.003),
        ('PDF tables (hosted)', 'PDF page with a table', 0.003),
        ('Markdown chunking (hosted)', 'chunk saved', 0.0001),
        ('HTML tables (hosted)', 'table row saved', 0.0005),
        ('Contact de-duplication (hosted)', 'unique row kept', 0.0002),
    ]:
        rows.append((job, unit, price, price * 1000))
    tr = ''.join('<tr><td>' + e(j) + '</td><td>' + e(u) + '</td><td>' + ('$%g' % p) + '</td><td>' + ('$%g' % c) + '</td></tr>' for j, u, p, c in rows)
    return ('<h2>Cost per 1,000 items</h2>'
            '<p>The benchmark runs local tools, so it does not measure money. Our free lite tools and the other free libraries in this test (Docling, Unstructured, MarkItDown, pymupdf4llm, LangChain, json_repair, pandas) cost <b>$0</b> to run on your own computer. You pay only for your own computer time.</p>'
            '<p>Our hosted Apify versions are paid per item. These are their list prices, from each actor\'s price file, not a benchmark result:</p>'
            '<table><tr><th>Hosted tool</th><th>What one item is</th><th>Price per item</th><th>Price per 1,000 items</th></tr>' + tr + '</table>'
            '<p>The plain-AI (LLM) baseline was <b>not run</b>: no AI API key was available. So we do not claim a cost or accuracy win against asking an AI model.</p>')

def build(site):
    about = open(os.path.join(site, 'about', 'index.html'), encoding='utf-8').read()
    i = about.find('<main'); j = about.find('</main>') + len('</main>')
    head, tail = about[:i], about[j:]
    title = 'Benchmark: our tools vs Docling, Unstructured and more | Tidy Byte Tools'
    desc = 'Open benchmark with charts: our free tools vs Docling, Unstructured, MarkItDown, pymupdf4llm, LangChain, json_repair and pandas. Wins and losses.'
    head = head.replace('<title>About — Tidy Byte Tools</title>', '<title>' + title + '</title>')
    head = head.replace('Who makes Tidy Byte Tools, how we build and test, how we make money, and our official profiles.', desc)
    head = head.replace('https://tidybytetools.com/about/', SITE_LINK)
    head = re.sub(r'<li><a href="/about/" lang="(\w+)" hreflang="([^"]+)" title="([^"]+)" aria-current="true">', r'<li><a href="/benchmarks/" lang="\1" hreflang="\2" title="\3" aria-current="true">', head)
    head = head.replace('<a href="/about/" aria-current="page">About</a>', '<a href="/about/">About</a>')
    head = re.sub(r'<link rel="alternate" hreflang[^>]*>\s*', '', head)
    def fix_ld(m):
        d = json.loads(m.group(1))
        for g in d.get('@graph', []):
            if g.get('@type') == 'AboutPage':
                g['@type'] = 'TechArticle'; g['headline'] = 'Tidy Byte Tools benchmark'; g['name'] = 'Benchmark'; g['description'] = desc
                g['dateModified'] = R['meta']['date_utc'][:10]
            if g.get('@type') == 'BreadcrumbList':
                g['itemListElement'][1] = {'@type': 'ListItem', 'position': 2, 'name': 'Benchmark', 'item': SITE_LINK}
        return '<script type="application/ld+json">' + json.dumps(d) + '</script>'
    head = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix_ld, head, flags=re.S)
    head = head.replace('</head>', '<style>.bench figure{margin:1.2rem 0}.bench svg{max-width:100%;height:auto;border:1px solid #d1d5db;border-radius:6px;background:#fff}.bench table{border-collapse:collapse;width:100%;font-size:.95rem}.bench td,.bench th{border:1px solid #d1d5db;padding:.35rem;text-align:left}.bench pre{overflow:auto;padding:.7rem}</style>\n</head>')

    hs = P.headlines(); ls, V = P.losses()
    wins = sum(1 for v in V if v['result'] == 'win'); ties = sum(1 for v in V if v['result'] == 'tie')
    m = R['meta']
    head_html = ''.join('<li><b>' + e(cat) + ':</b> ' + (e(h) if h else '<i>No win to claim here.</i> ' + e(note)) + '</li>' for cat, h, note in hs)
    loss_html = ''.join('<li>' + e(P.C_NICE.get(v["section"], v["section"])) + ': ' + e(v["metric"]) + ': <b>' + e(C.fmt(v["tbt"])) + '</b> (' + e(v["tbt_tool"]) + ') vs ' + e(C.fmt(v["best_other"])) + ' (' + e(v["best_other_tool"]) + ')</li>' for v in ls)
    tie_html = ''.join('<li>' + e(P.C_NICE.get(v["section"], v["section"])) + ': ' + e(v["metric"]) + ': ' + e(C.fmt(v["tbt"])) + ' (' + e(v["tbt_tool"]) + ') vs ' + e(C.fmt(v["best_other"])) + ' (' + e(v["best_other_tool"]) + ')</li>' for v in V if v['result'] == 'tie')
    charts_html, last = [], None
    for fn, t, unit, sec, path, hib, note in C.CHARTS:
        p = os.path.join(ROOT, 'charts', fn + '.svg')
        if not os.path.exists(p): continue
        if sec != last: charts_html.append('<h3>' + e(P.C_NICE.get(sec, sec)) + '</h3>'); last = sec
        charts_html.append('<figure>' + open(p).read() + '</figure>')
    core = ''
    cp = os.path.join(ROOT, 'results', 'core-install.json')
    if os.path.exists(cp):
        cr = json.load(open(cp))['results']
        core = ('<p><b>Scanned pages:</b> doc2md-lite reads scanned pages only if an OCR engine is installed (the optional <code>doc2md-lite[ocr]</code> extra, or tesseract). With OCR it finds <b>' + str(P.val("pdf", "doc2md-lite (TBT)", "score.text.scan_recall")) + '</b> of the words on our scanned page. '
                'In a plain install with no OCR it finds <b>' + str(cr["default (ocr=auto)"]["scan_recall"]) + '</b>: the page is skipped and listed as scanned.</p>')
    ver_html = ''.join('<tr><td>' + e(a) + '</td><td>' + e(b) + '</td><td>' + e(str(c)) + '</td><td>' + e(str(d)) + '</td></tr>' for a, b, c, d in P.versions())
    main = '''<main id="main">
  <section class="page-hero"><div class="wrap prose bench">
    <p class="crumb"><a href="/">Home</a> / Benchmark</p>
    <h1>Benchmark: where our tools win and where they lose</h1>
    <p class="lede">We run our free tools and popular free tools on the same messy files. Each file is made by a script, so we know the right answer. We show every result, wins and losses. Score: <b>WINS wins, LOSSES losses, TIES ties</b>. Last run: DATE UTC.</p>
    <h2>One line per job</h2><ul>HEADS</ul>
    CORE
    <h2>Where we lose</h2><p>We show these so you can pick the right tool, and so you can check us.</p><ul>LOSSL</ul>
    <h2>Ties</h2><p>Within 2% (timing: within 10%).</p><ul>TIEL</ul>
    <h2>Charts</h2>
    CHARTS
    COST
    <h2>How we tested</h2>
    <ul>
      <li><b>Files:</b> 40 broken-JSON cases plus a 2 MB file; 15 PDFs (ruled, borderless, merged-cell and multi-page tables, two columns, headers, footers and a watermark, one scanned page, one font with no character map); 4 web pages full of menus and scripts; 3 long Markdown guides; a 292-row contacts list; 89 phone numbers; 70 dates. All made by our own scripts, so the right answer is known and no one else's files are used.</li>
      <li><b>Settings:</b> each tool runs with its default or recommended settings. Nothing is tuned per file.</li>
      <li><b>Timing:</b> each tool runs in a fresh process. Cold start is the median of 3 runs, from start to the first result.</li>
      <li><b>Machine:</b> Python PYVER, CPUS CPUs, Linux. Date: DATE UTC.</li>
      <li><b>Scoring:</b> each line compares our best tool with the best other tool on one measure. Simple baselines (plain json.loads, BeautifulSoup text, a regex, exact-row pandas) are not counted.</li>
      <li><b>Limits:</b> the files are made by code, so real documents can be harder. Timings depend on the machine.</li>
    </ul>
    <h3>Versions</h3><table><tr><th>Job</th><th>Tool</th><th>Version</th><th>Status</th></tr>VERS</table>
    <h3>Run it yourself</h3>
    <p>Anyone can rerun the test with one command after the setup steps. The code, the test files and every tool's raw output are in our public benchmark repository (<a href="https://github.com/tidybytetools/benchmarks">github.com/tidybytetools/benchmarks</a>), and a GitHub Action reruns it every Monday.</p>
    <pre>git clone https://github.com/tidybytetools/benchmarks &amp;&amp; cd benchmarks
sudo apt-get install -y tesseract-ocr
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.lock.txt
.venv/bin/python -m bench.run &amp;&amp; .venv/bin/python -m bench.report &amp;&amp; .venv/bin/python -m bench.charts</pre>
    <p>Found a mistake or an unfair setup? Tell us at <a href="/contact/">our contact page</a>. We would rather fix the test than win it.</p>
  </div></section>
</main>'''
    for k, v in [('WINS', str(wins)), ('LOSSL', loss_html), ('LOSSES', str(len(ls))), ('TIES', str(ties)), ('DATE', e(m['date_utc'])), ('HEADS', head_html),
                 ('CORE', core), ('TIEL', tie_html), ('CHARTS', ''.join(charts_html)), ('COST', cost_section()), ('PYVER', e(m['python'])), ('CPUS', str(m['cpus'])), ('VERS', ver_html)]:
        main = main.replace(k, v)
    out = os.path.join(site, 'benchmarks', 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(head + main + tail)
    print('wrote', out, wins, 'wins,', len(ls), 'losses,', ties, 'ties')

if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else '/workspace/benchmark-site-clone')
