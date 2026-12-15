"""Scoring helpers. Pure functions; no tool is used to score another tool."""
import re, json
from collections import Counter
_enc = None
def tokens(s):
    global _enc
    if _enc is None:
        import tiktoken; _enc = tiktoken.get_encoding('cl100k_base')
    return len(_enc.encode(s or '', disallowed_special=()))

# ---------- JSON ----------
def strict_eq(a, b):
    """Equal values AND equal types (1 != 1.0, "1" != 1, True != 1)."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(strict_eq(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(strict_eq(x, y) for x, y in zip(a, b))
    return a == b

# ---------- tables ----------
def norm_cell(c):
    s = '' if c is None else str(c)
    s = s.replace('\u00a0', ' ').replace('<br>', ' ').replace('**', '')
    s = re.sub(r'\s+', ' ', s).strip()
    return '' if s.lower() in ('nan', 'none') else s
def md_tables(md):
    """Pipe tables in Markdown -> list of row lists (separator rows removed)."""
    out, cur = [], []
    for line in (md or '').splitlines() + ['']:
        t = line.strip()
        if t.startswith('|') and t.count('|') >= 2:
            cells = [c.strip() for c in re.split(r'(?<!\\)\|', t.strip('|'))]
            if all(re.fullmatch(r':?-{2,}:?', c) for c in cells if c) and any(cells):
                continue
            cur.append(cells)
        else:
            if cur: out.append(cur); cur = []
    if '<table' in (md or ''):
        out += html_tables(md)
    return out
def html_tables(html):
    """<table> -> grid; rowspan/colspan values are repeated into covered cells."""
    from bs4 import BeautifulSoup
    out = []
    for t in BeautifulSoup(html, 'html.parser').find_all('table'):
        grid, spans = [], {}
        for r, tr in enumerate(t.find_all('tr')):
            row, c = [], 0
            cells = tr.find_all(['td', 'th'])
            while cells or (r, c) in spans:
                if (r, c) in spans:
                    row.append(spans.pop((r, c))); c += 1; continue
                cell = cells.pop(0); txt = cell.get_text(' ', strip=True)
                rs, cs = int(cell.get('rowspan', 1) or 1), int(cell.get('colspan', 1) or 1)
                for dc in range(cs):
                    row.append(txt)
                    for dr in range(1, rs): spans[(r + dr, c + dc)] = txt
                    c += 1
            grid.append(row)
        out.append(grid)
    return out
def _merge_multipage(truth_t, got):
    """For a table that runs over pages: join predicted tables with the same column count, dropping repeated headers."""
    ncol = len(truth_t[0]); hdr = [norm_cell(c) for c in truth_t[0]]; rows = []
    for g in got:
        if g and len(g[0]) == ncol:
            for r in g:
                if [norm_cell(c) for c in r] == hdr and rows: continue
                rows.append(r)
    return [rows] if rows else []
def table_scores(truth_t, got, span_cells=()):
    """Best predicted table for this truth table. Returns grid hits, content F1 parts."""
    spans = {tuple(x) for x in span_cells}
    T = [[norm_cell(c) for c in r] for r in truth_t]
    total = sum(len(r) for r in T)
    tc = Counter(c for i, r in enumerate(T) for j, c in enumerate(r) if c and (i, j) not in spans)
    span_vals = Counter(T[i][j] for i, j in spans if i < len(T) and j < len(T[i]))
    best = {'grid_ok': 0, 'grid_total': total, 'tp': 0, 'fp': 0, 'fn': sum(tc.values()), 'found': False}
    for g in got or []:
        G = [[norm_cell(c) for c in r] for r in g]
        ok = 0
        for i, r in enumerate(T):
            for j, c in enumerate(r):
                v = G[i][j] if i < len(G) and j < len(G[i]) else None
                if v == c or ((i, j) in spans and v == ''): ok += 1
        pc = Counter(c for r in G for c in r if c)
        for v, n in span_vals.items():  # repeated span values are fine
            pc[v] = max(tc.get(v, 0), pc[v] - n) if pc[v] else 0
        tp = sum((pc & tc).values()); fp = sum(pc.values()) - tp; fn = sum(tc.values()) - tp
        f1 = 2 * tp / (2 * tp + fp + fn) if tp else 0
        bf1 = 2 * best['tp'] / (2 * best['tp'] + best['fp'] + best['fn']) if best['tp'] else 0
        if (ok, f1) > (best['grid_ok'], bf1):
            best = {'grid_ok': ok, 'grid_total': total, 'tp': tp, 'fp': fp, 'fn': fn, 'found': True}
    return best
def score_tables(truth_tables, got, span_cells=(), multipage=False):
    agg = {'grid_ok': 0, 'grid_total': 0, 'tp': 0, 'fp': 0, 'fn': 0, 'tables_expected': len(truth_tables), 'tables_found': len(got or [])}
    for t in truth_tables:
        g = _merge_multipage(t, got or []) if multipage else got
        s = table_scores(t, g, span_cells)
        for k in ('grid_ok', 'grid_total', 'tp', 'fp', 'fn'): agg[k] += s[k]
    return agg

# ---------- text ----------
def words(s):
    s = (s or '').lower().replace('\u00a0', ' ')
    return re.findall(r'[a-z0-9]+', s)
def word_recall(truth_texts, out):
    t = Counter(w for x in truth_texts for w in words(x)); o = Counter(words(out))
    return sum((t & o).values()) / max(1, sum(t.values()))
def order_score(markers, out):
    """Longest run of section markers in the right order / all markers (1.0 = perfect reading order)."""
    ws = words(out); pos = []
    for m in markers:
        m = m.lower()
        pos.append(ws.index(m) if m in ws else None)
    seq = [p for p in pos if p is not None]
    import bisect
    tails = []
    for p in seq:
        i = bisect.bisect_left(tails, p)
        tails[i:i + 1] = [p]
    return len(tails) / len(markers)
def boilerplate_hits(patterns, out):
    low = (out or '').lower(); n = 0
    for p in patterns:
        if re.fullmatch(r'Page \d+', p):
            n += len(re.findall(r'\bpage\s*' + p.split()[1] + r'\b', low))
        else:
            n += low.count(p.lower())
    return n
def garbage_chars(out):
    return sum(1 for ch in (out or '') if ch == '\ufffd' or (ord(ch) < 32 and ch not in '\n\r\t'))

# ---------- chunks ----------
FENCE = chr(96) * 3
HEAD_RE = re.compile(r'^(#{1,6})\s+(.*)$')
def chunk_metrics(source, chunks, budget):
    heads = []  # (offset, title)
    off = 0
    for line in source.splitlines(keepends=True):
        m = HEAD_RE.match(line.rstrip('\n'))
        if m: heads.append((off, m.group(2).strip()))
        off += len(line)
    ntok = [tokens(c['text']) for c in chunks]
    broken_tables = broken_code = located = with_heading = 0
    for c in chunks:
        lines = c['text'].splitlines()
        # tables: a chunk that holds table cells (rNcM) must also carry the column header ("Col 2"), in any format
        low = c['text'].lower()
        if re.search(r'\br\d+c\d+\b', low) and 'col 2' not in low: broken_tables += 1
        fences = sum(1 for l in lines if l.strip().startswith(FENCE))
        has_code = any(l.startswith('    value_') for l in lines)
        if fences % 2 == 1 or (has_code and fences == 0): broken_code += 1
        # heading context: find where the chunk sits in the source, then check its nearest heading is carried along
        cand = sorted((l for l in lines if len(l.strip()) >= 20 and not HEAD_RE.match(l)), key=len, reverse=True)
        pos = None
        for l in cand[:5]:
            if source.count(l) == 1: pos = source.index(l); break
        if pos is not None:
            located += 1
            title = None
            for o, t in heads:
                if o <= pos: title = t
            if title is None or title.lower() in (c['text'] + ' ' + c.get('meta', '')).lower(): with_heading += 1
    import statistics
    src_tok = tokens(source)
    return {'chunks': len(chunks), 'tok_mean': round(statistics.mean(ntok), 1) if ntok else 0, 'tok_max': max(ntok) if ntok else 0,
            'tok_std': round(statistics.pstdev(ntok), 1) if ntok else 0, 'over_budget': sum(1 for n in ntok if n > budget),
            'tiny': sum(1 for n in ntok if n < 64), 'broken_tables': broken_tables, 'broken_code': broken_code,
            'located': located, 'with_heading': with_heading, 'coverage': round(word_recall([source], '\n'.join(c['text'] for c in chunks)), 4),
            'token_ratio': round(sum(ntok) / max(1, src_tok), 3)}
