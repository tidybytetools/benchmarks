"""HTML pages, long Markdown docs and messy CSV/phone/date files, all generated here with a fixed seed."""
import json, os, random, csv, io
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', 'corpus')
rnd = random.Random(7)
WORDS = ('river stone maple copper lantern orbit meadow harbor cinder velvet quartz willow ember signal canyon falcon '
         'garden pixel ledger saddle thunder marble prairie anchor beacon cobalt dune glacier hazel island juniper '
         'kettle lemon mosaic nectar oyster pepper quiver raven summit timber umber violet walnut yarrow zephyr').split()
def sentence(n=12): return ' '.join(rnd.choice(WORDS) for _ in range(n)).capitalize() + '.'
def paragraph(k=4): return ' '.join(sentence() for _ in range(k))
DOLLAR = chr(36)

# ---------------- HTML ----------------
CHROME_HEAD = '<style>' + ' '.join(f'.c{i}{{margin:{i}px;padding:{i%7}px;color:#{i*9%999:03d};font-family:Inter,Arial,sans-serif}}' for i in range(220)) + '</style>'
SCRIPTS = '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag("js",new Date());' + 'var cfg=' + json.dumps({f'flag_{i}': i % 2 == 0 for i in range(120)}) + ';</script>'
NAV = '<nav class="c1"><ul>' + ''.join(f'<li><a href="/menu/{i}">Menu link {i}</a></li>' for i in range(30)) + '</ul></nav>'
COOKIE = '<div id="cookie" class="c2">We use cookies to improve your experience. Accept all cookies or manage preferences.</div>'
SIDEBAR = '<aside class="c3"><h3>Related posts</h3><ul>' + ''.join(f'<li><a href="/p/{i}">Popular post number {i}</a></li>' for i in range(15)) + '</ul></aside>'
FOOTER = '<footer class="c4"><p>Copyright Example Media Group. All rights reserved.</p>' + ''.join(f'<a href="/f/{i}">Footer link {i}</a> ' for i in range(25)) + '</footer>'
BOILER = ['Menu link', 'We use cookies', 'Popular post number', 'Footer link', 'All rights reserved']
def page(title, body_html):
    return f'<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>{CHROME_HEAD}{SCRIPTS}</head><body>{COOKIE}{NAV}<main><article><h1>{title}</h1>{body_html}</article></main>{SIDEBAR}{FOOTER}{SCRIPTS}</body></html>'
def tbl_html(rows, header=True):
    h = '<thead><tr>' + ''.join(f'<th>{c}</th>' for c in rows[0]) + '</tr></thead>' if header else ''
    b = '<tbody>' + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in (rows[1:] if header else rows)) + '</tbody>'
    return f'<table class="c5">{h}{b}</table>'
def make_html():
    out = os.path.join(ROOT, 'html'); os.makedirs(out, exist_ok=True); truth = {}
    paras = [paragraph() for _ in range(6)]
    t1 = [['Plan', 'Price', 'Seats', 'Support']] + [[p, DOLLAR + str(pr), str(s), sup] for p, pr, s, sup in [('Free', 0, 1, 'Forum'), ('Pro', 12, 5, 'Email'), ('Team', 40, 25, 'Chat'), ('Scale', 120, 100, 'Phone')]]
    body = ''.join(f'<p>{p}</p>' for p in paras[:3]) + tbl_html(t1) + ''.join(f'<p>{p}</p>' for p in paras[3:])
    open(os.path.join(out, 'H1-article-table.html'), 'w').write(page('Choosing a plan', body))
    truth['H1-article-table'] = {'body': ['Choosing a plan'] + paras, 'tables': [t1], 'span_cells': [], 'boilerplate': BOILER}
    span = ('<table><thead><tr><th rowspan="2">Region</th><th colspan="2">Sales</th><th rowspan="2">Staff</th></tr>'
            '<tr><th>2025</th><th>2026</th></tr></thead><tbody>'
            '<tr><th rowspan="2">North</th><td>120</td><td>135</td><td>14</td></tr>'
            '<tr><td>98</td><td>101</td><td>9</td></tr>'
            '<tr><th>West</th><td>77</td><td>90</td><td>11</td></tr>'
            '<tr><th>Total</th><td>1&nbsp;295</td><td colspan="2">n/a</td></tr></tbody></table>')
    paras2 = [paragraph() for _ in range(3)]
    open(os.path.join(out, 'H2-merged-cells.html'), 'w').write(page('Regional sales', f'<p>{paras2[0]}</p>{span}<p>{paras2[1]}</p><p>{paras2[2]}</p>'))
    truth['H2-merged-cells'] = {'body': ['Regional sales'] + paras2,
        'tables': [[['Region', 'Sales', 'Sales', 'Staff'], ['Region', '2025', '2026', 'Staff'], ['North', '120', '135', '14'], ['North', '98', '101', '9'], ['West', '77', '90', '11'], ['Total', '1 295', 'n/a', 'n/a']]],
        'span_cells': [[0, 2], [1, 0], [1, 3], [3, 0], [5, 3]], 'boilerplate': BOILER}
    t3 = [['Order', 'Customer', 'City', 'Total', 'Status']] + [[f'A-{10000+i}', f'Customer {i:03d}', rnd.choice(['Austin', 'Boston', 'Denver', 'Lagos', 'Lima']), f'{rnd.randint(5, 999)}.{rnd.randint(10, 99)}', rnd.choice(['paid', 'open', 'refunded'])] for i in range(300)]
    paras3 = [paragraph() for _ in range(2)]
    open(os.path.join(out, 'H3-long-table.html'), 'w').write(page('Order export', f'<p>{paras3[0]}</p>{tbl_html(t3)}<p>{paras3[1]}</p>'))
    truth['H3-long-table'] = {'body': ['Order export'] + paras3, 'tables': [t3], 'span_cells': [], 'boilerplate': BOILER}
    ta = [['Metric', 'Value'], ['Uptime', '99.95%'], ['Latency p95', '180 ms'], ['Errors', '0.02%']]
    tb = [['Mon', '12', '3'], ['Tue', '15', '1'], ['Wed', '9', '0']]
    paras4 = [paragraph() for _ in range(4)]
    body4 = f'<p>{paras4[0]}</p>{tbl_html(ta)}<p>{paras4[1]}</p><table><caption>Tickets per day</caption>' + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in tb) + f'</table><p>{paras4[2]}</p><p>{paras4[3]}</p>'
    open(os.path.join(out, 'H4-two-tables.html'), 'w').write(page('Status summary', body4))
    truth['H4-two-tables'] = {'body': ['Status summary'] + paras4, 'tables': [ta, tb], 'span_cells': [], 'boilerplate': BOILER}
    json.dump(truth, open(os.path.join(out, 'truth.json'), 'w'), indent=1)

# ---------------- Markdown for chunking ----------------
FENCE = '```'
def md_table(nrows, ncols):
    hdr = [f'Col {c}' for c in range(1, ncols + 1)]
    rows = [hdr, ['---'] * ncols] + [[f'r{r}c{c} ' + rnd.choice(WORDS) for c in range(1, ncols + 1)] for r in range(1, nrows + 1)]
    return '\n'.join('| ' + ' | '.join(r) + ' |' for r in rows)
def code(n):
    lines = ['def handler_%d(event):' % n] + [f'    value_{i} = compute("{rnd.choice(WORDS)}", {i})  # step {i}' for i in range(n)] + ['    return value_0']
    return FENCE + 'python\n' + '\n'.join(lines) + '\n' + FENCE
def make_md():
    out = os.path.join(ROOT, 'markdown'); os.makedirs(out, exist_ok=True); meta = {}
    for d in range(1, 4):
        parts = [f'# Guide {d}: {rnd.choice(WORDS).title()} {rnd.choice(WORDS).title()}', paragraph(3)]
        tables = codes = 0
        for s in range(1, 9):
            parts.append(f'## Part {d}.{s} {rnd.choice(WORDS).title()}')
            parts.append(paragraph(rnd.randint(2, 6)))
            for ss in range(1, rnd.randint(2, 4)):
                parts.append(f'### Step {d}.{s}.{ss} {rnd.choice(WORDS).title()}')
                parts.append(paragraph(rnd.randint(1, 5)))
                if rnd.random() < 0.4: parts.append('\n'.join(f'- {sentence(8)}' for _ in range(rnd.randint(3, 8))))
            if s in (2, 6): parts.append(md_table(rnd.choice([12, 80]), rnd.choice([4, 6]))); tables += 1
            if s in (3, 5, 7): parts.append(code(rnd.choice([12, 45, 140]))); codes += 1
        text = '\n\n'.join(parts) + '\n'
        open(os.path.join(out, f'M{d}-guide.md'), 'w').write(text)
        meta[f'M{d}-guide'] = {'tables': tables, 'code_blocks': codes, 'chars': len(text)}
    json.dump(meta, open(os.path.join(out, 'meta.json'), 'w'), indent=1)

# ---------------- CSV ----------------
FIRST = ['Ana', 'Ben', 'Chloe', 'Dev', 'Elif', 'Femi', 'Gus', 'Hana', 'Ivan', 'June', 'Kofi', 'Lena', 'Marco', 'Nia', 'Omar', 'Pia', 'Quinn', 'Rosa', 'Sam', 'Tara', 'Uma', 'Vik', 'Wen', 'Xavi', 'Yara', 'Zoe', 'René', 'Zoë', 'José', 'Søren']
LAST = ['Adams', 'Brown', 'Chen', 'Diaz', 'Evans', 'Fischer', 'Garcia', 'Hughes', 'Ito', 'Jones', 'Khan', 'Lopez', 'Moreau', 'Novak', 'Okafor', 'Patel', 'Quist', 'Rossi', 'Silva', 'Tanaka']
COMP = ['Acme Corp', 'Globex', 'Initech', 'Umbrella Labs', 'Stark Supply', 'Wayne Freight', 'Hooli', 'Vandelay Imports']
AREAS = ['212', '312', '415', '512', '617', '646', '718', '773', '808', '917']
def phone_digits(): return rnd.choice(AREAS) + str(rnd.randint(2, 9)) + f'{rnd.randint(0, 99):02d}' + f'{rnd.randint(0, 9999):04d}'
def phone_fmt(d, style):
    a, b, c = d[:3], d[3:6], d[6:]
    return [f'({a}) {b}-{c}', f'{a}.{b}.{c}', f'+1 {a} {b} {c}', f'1-{a}-{b}-{c}', f'{a}{b}{c}', f'+1{a}{b}{c}', f'{a}-{b}-{c} ext. 12'][style]
def date_fmt(y, m, d, style):
    import datetime
    dt = datetime.date(y, m, d)
    return [dt.isoformat(), f'{m:02d}/{d:02d}/{y}', dt.strftime('%b %d, %Y'), dt.strftime('%d %B %Y'), f'{m}/{d}/{y % 100:02d}', dt.strftime('%Y/%m/%d'), dt.strftime('%A, %B %d, %Y')][style]
def make_csv():
    out = os.path.join(ROOT, 'csv'); os.makedirs(out, exist_ok=True)
    ents = []
    for e in range(150):
        f, l = rnd.choice(FIRST), rnd.choice(LAST)
        gmail = rnd.random() < 0.4
        local = f'{f.lower()}.{l.lower()}'.encode('ascii', 'ignore').decode()
        email = f'{local}@gmail.com' if gmail else f'{local}@{rnd.choice(COMP).split()[0].lower()}.com'
        ents.append({'eid': e, 'first': f, 'last': l, 'email': email, 'phone': phone_digits(), 'company': rnd.choice(COMP), 'date': (2026, rnd.randint(1, 12), rnd.randint(1, 28))})
    for k in range(5):
        shared = f'info@{COMP[k].split()[0].lower()}.com'
        for _ in range(2):
            f, l = rnd.choice(FIRST), rnd.choice(LAST)
            ents.append({'eid': len(ents), 'first': f, 'last': l, 'email': shared, 'phone': phone_digits(), 'company': COMP[k], 'date': (2026, rnd.randint(1, 12), rnd.randint(1, 28))})
    rows = []
    for e in ents:
        rows.append(dict(e, variant='original'))
        if e['eid'] < 150 and rnd.random() < 0.6:
            for _ in range(rnd.randint(1, 2)):
                v = dict(e); kind = rnd.choice(['case', 'space', 'gmail', 'phone', 'name'] if e['email'].endswith('@gmail.com') else ['case', 'space', 'phone', 'name'])
                if kind == 'case': v['email'] = v['email'].upper() if rnd.random() < .5 else v['email'].title()
                elif kind == 'space': v['email'] = '  ' + v['email'] + ' '
                elif kind == 'gmail':
                    loc = v['email'].split('@')[0]
                    v['email'] = (loc.replace('.', '') if rnd.random() < .5 else loc + '+news') + '@gmail.com'
                elif kind == 'name': v['first'], v['last'] = v['first'].upper(), v['last'].upper()
                v['variant'] = kind; rows.append(v)
    rnd.shuffle(rows)
    header = ['rid', 'first_name', 'last_name', 'email', 'phone', 'company', 'signup_date']
    table, truth = [], {}
    for i, r in enumerate(rows):
        y, m, d = r['date']
        table.append([f'r{i:04d}', r['first'], r['last'], r['email'], phone_fmt(r['phone'], rnd.randint(0, 6)), r['company'], date_fmt(y, m, d, rnd.randint(0, 6))])
        truth[f'r{i:04d}'] = {'entity': r['eid'], 'variant': r['variant'], 'phone_e164': '+1' + r['phone'], 'date_iso': f'{y}-{m:02d}-{d:02d}'}
    def write(name, enc, bom=False):
        buf = io.StringIO(); w = csv.writer(buf); w.writerow(header); w.writerows(table)
        data = buf.getvalue().encode(enc, errors='replace')
        open(os.path.join(out, name), 'wb').write((b'\xef\xbb\xbf' if bom else b'') + data)
    write('contacts.csv', 'utf-8'); write('contacts-cp1252.csv', 'cp1252'); write('contacts-utf8-bom.csv', 'utf-8', bom=True)
    json.dump({'rows': truth, 'entities': len(ents)}, open(os.path.join(out, 'truth.json'), 'w'), indent=1)
    ph = []
    for i in range(80):
        dg = phone_digits(); ph.append({'input': phone_fmt(dg, i % 7), 'truth': '+1' + dg})
    for s in ['555-01', 'call me', '12345', '+1 (000) 000-0000', '']: ph.append({'input': s, 'truth': None})
    for s, t in [('+44 20 7946 0958', '+442079460958'), ('+49 30 901820', '+4930901820'), ('+33 1 42 68 53 00', '+33142685300'), ('+61 2 9374 4000', '+61293744000')]: ph.append({'input': s, 'truth': t})
    json.dump(ph, open(os.path.join(out, 'phones.json'), 'w'), indent=1)
    dates = []
    for i in range(70):
        y, m, d = 2026, rnd.randint(1, 12), rnd.randint(1, 28)
        dates.append({'input': date_fmt(y, m, d, i % 7), 'truth': f'{y}-{m:02d}-{d:02d}', 'note': 'US month/day order for numeric dates'})
    json.dump(dates, open(os.path.join(out, 'dates.json'), 'w'), indent=1)

if __name__ == '__main__':
    make_html(); make_md(); make_csv(); print('ok')
