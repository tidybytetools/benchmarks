"""Make bar charts from results/results.json. Every number comes from that file; nothing is typed in.
Writes charts/*.svg (inline-friendly) and charts/*.png (for READMEs). Run: python -m bench.charts"""
import json, os, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(ROOT, 'results', 'results.json')))
S = R['sections']
OUT = os.path.join(ROOT, 'charts'); os.makedirs(OUT, exist_ok=True)
TBT_COLOR, OTHER_COLOR = '#2563eb', '#9ca3af'

def get(e, path):
    v = e
    for p in path.split('.'):
        if not isinstance(v, dict) or p not in v: return None
        v = v[p]
    return v

# (file, title, unit, section, value path, higher_is_better, note)
CHARTS = [
    ('json-accuracy', 'Broken JSON fixed exactly, with types kept', '%', 'json', 'score.exact_pct', True, '40 broken-JSON cases'),
    ('json-speed', 'Repairing a 2 MB JSON file', 'MB/s', 'json', 'score.big_2mb.mb_per_s', True, 'higher is faster'),
    ('json-memory', 'JSON repair: peak memory', 'MB', 'json', 'perf.peak_rss_mb', False, 'lower is better'),
    ('pdf-tables', 'PDF table cells in the right place', '%', 'pdf', 'score.grid_acc_pct', True, '11 table PDFs'),
    ('pdf-cold-start', 'PDF: cold start (fresh start to first file done)', 'seconds', 'pdf', 'perf.cold_start_s', False, 'lower is faster'),
    ('pdf-memory', 'PDF: peak memory', 'MB', 'pdf', 'perf.peak_rss_mb', False, 'lower is better. doc2md-lite peak includes OCR loaded for the scan'),
    ('pdf-speed', 'PDF: files per second', 'files/s', 'pdf', 'perf.items_per_s', True, 'higher is faster'),
    ('html-token-cut', 'Web pages: tokens saved vs the raw HTML', '%', 'html', 'score.token_reduction_pct', True, 'higher means fewer tokens sent to an AI'),
    ('html-tables', 'Web page tables: cells in the right place', '%', 'html', 'score.grid_acc_pct', True, 'HTML tables'),
    ('html-memory', 'Web pages: peak memory', 'MB', 'html', 'perf.peak_rss_mb', False, 'lower is better'),
    ('html-speed', 'Web pages per second', 'pages/s', 'html', 'perf.items_per_s', True, 'higher is faster'),
    ('chunk-quality', 'Chunking: chunks over the 512-token budget', '%', 'chunk', 'score.over_512_pct', False, 'lower is better'),
    ('chunk-cold-start', 'Chunking: cold start', 'seconds', 'chunk', 'perf.cold_start_s', False, 'lower is faster'),
    ('chunk-memory', 'Chunking: peak memory', 'MB', 'chunk', 'perf.peak_rss_mb', False, 'lower is better'),
    ('chunk-speed', 'Chunking: files per second', 'files/s', 'chunk', 'perf.items_per_s', True, 'higher is faster'),
    ('dedupe-memory', 'Contact list: peak memory', 'MB', 'dedupe', 'perf.peak_rss_mb', False, 'lower is better'),
    ('dedupe-left', 'Contact list: duplicates left', 'rows', 'dedupe', 'score.duplicates_left', False, 'lower is better; 292 rows, 160 real people'),
]
SKIP = ('--tables text',)
SKIP_CHART = {'dedupe-memory': ('Apify API',)}  # cloud actor: local memory is not its memory   # a second mode of our own tool; shown in tables, not in charts

def rows_for(sec, path, chart=None):
    out = []
    for name, e in S.get(sec, {}).items():
        if chart and any(k in name for k in SKIP_CHART.get(chart, ())): continue
        if e.get('status') != 'ran' or any(s in name for s in SKIP): continue
        v = get(e, path)
        if isinstance(v, (int, float)): out.append((name, float(v), '(TBT' in name))
    return out

def fmt(v):
    if v >= 100: return f'{v:,.0f}'
    if v >= 10: return f'{v:.1f}'.rstrip('0').rstrip('.')
    return f'{v:.3g}'

def svg(title, unit, rows, note):
    W, L, RH, TOP = 760, 290, 30, 58
    H = TOP + RH * len(rows) + 46
    mx = max([v for _, v, _ in rows] + [1e-9])
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{html.escape(title)}" font-family="system-ui,Segoe UI,Arial,sans-serif">',
             f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
             f'<text x="16" y="28" font-size="17" font-weight="600" fill="#111827">{html.escape(title)} ({html.escape(unit)})</text>',
             f'<text x="16" y="47" font-size="12" fill="#4b5563">{html.escape(note)}. Blue = Tidy Byte Tools. Source: results/results.json</text>']
    bw = W - L - 90
    for i, (name, v, tbt) in enumerate(rows):
        y = TOP + i * RH
        w = max(1.5, bw * v / mx)
        parts.append(f'<text x="{L - 8}" y="{y + 19}" font-size="13" text-anchor="end" fill="#111827"{" font-weight=\"600\"" if tbt else ""}>{html.escape(name)}</text>')
        parts.append(f'<rect x="{L}" y="{y + 6}" width="{w:.1f}" height="18" rx="3" fill="{TBT_COLOR if tbt else OTHER_COLOR}"/>')
        parts.append(f'<text x="{L + w + 6:.1f}" y="{y + 19}" font-size="12" fill="#111827">{fmt(v)}</text>')
    parts.append('</svg>')
    return '\n'.join(parts)

def png(path, title, unit, rows, note):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return False
    def font(sz, bold=False):
        for f in (f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-Bold" if bold else ""}.ttf',):
            if os.path.exists(f): return ImageFont.truetype(f, sz)
        return ImageFont.load_default()
    W, L, RH, TOP = 900, 340, 34, 66
    H = TOP + RH * len(rows) + 30
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    d.text((16, 12), f'{title} ({unit})', fill='#111827', font=font(20, True))
    d.text((16, 40), f'{note}. Blue = Tidy Byte Tools. Source: results/results.json', fill='#4b5563', font=font(13))
    mx = max([v for _, v, _ in rows] + [1e-9]); bw = W - L - 100
    for i, (name, v, tbt) in enumerate(rows):
        y = TOP + i * RH
        f = font(15, tbt); tw = d.textlength(name, font=f)
        d.text((L - 10 - tw, y + 8), name, fill='#111827', font=f)
        w = max(2, bw * v / mx)
        d.rectangle([L, y + 6, L + w, y + 27], fill=TBT_COLOR if tbt else OTHER_COLOR)
        d.text((L + w + 8, y + 8), fmt(v), fill='#111827', font=font(14))
    im.save(path)
    return True

def main():
    made = []
    for fn, title, unit, sec, path, hib, note in CHARTS:
        rows = rows_for(sec, path, fn)
        if not rows: continue
        rows.sort(key=lambda r: r[1], reverse=hib)
        open(os.path.join(OUT, fn + '.svg'), 'w').write(svg(title, unit, rows, note))
        png(os.path.join(OUT, fn + '.png'), title, unit, rows, note)
        made.append(fn)
    json.dump({'charts': made, 'results_date_utc': R['meta']['date_utc']}, open(os.path.join(OUT, 'index.json'), 'w'), indent=1)
    print('made', ', '.join(made))

if __name__ == '__main__':
    main()
