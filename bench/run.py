"""Run every tool on the corpus, score it against ground truth and write results/results.json.
python -m bench.run [--sections json,pdf,...] [--timeout 1800]"""
import argparse, json, os, sys, time, subprocess, tempfile, platform, glob, statistics
from collections import Counter, defaultdict
from bench.adapters import ADAPTERS, DISTS
from bench import scoring as S
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = os.path.join(ROOT, 'corpus')

def items_for(section):
    if section == 'json': return json.load(open(f'{C}/json/cases.json', encoding='utf-8'))
    if section == 'pdf': return sorted(glob.glob(f'{C}/pdf/tables/*.pdf')) + sorted(glob.glob(f'{C}/pdf/L*.pdf'))
    if section == 'html': return sorted(glob.glob(f'{C}/html/*.html'))
    if section == 'chunk': return sorted(glob.glob(f'{C}/markdown/*.md'))
    if section == 'dedupe': return [f'{C}/csv/contacts.csv']
    if section == 'phones': return [x['input'] for x in json.load(open(f'{C}/csv/phones.json'))]
    if section == 'dates': return [x['input'] for x in json.load(open(f'{C}/csv/dates.json'))]

def run_worker(section, tool, items, timeout):
    with tempfile.TemporaryDirectory() as d:
        ip, op = os.path.join(d, 'in.json'), os.path.join(d, 'out.json')
        json.dump(items, open(ip, 'w', encoding='utf-8'), ensure_ascii=False)
        env = dict(os.environ, PYTHONWARNINGS='ignore', TOKENIZERS_PARALLELISM='false')
        t = time.time()
        try:
            p = subprocess.run([sys.executable, '-m', 'bench.worker', section, tool, ip, op, repr(t)], cwd=ROOT, env=env,
                               capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {'crash': f'timed out after {timeout}s'}
        if not os.path.exists(op):
            return {'crash': (p.stderr or '')[-600:]}
        r = json.load(open(op, encoding='utf-8')); r['wall_s'] = time.time() - t
        return r

def dist_stats(dist):
    """Installed size (MB) and number of packages pulled in, from the metadata of this environment."""
    if not dist: return None
    import importlib.metadata as md
    from packaging.requirements import Requirement
    EXTRAS = {'unstructured': {'pdf'}, 'markitdown': {'pdf'}}
    seen, stack = set(), [(dist, EXTRAS.get(dist, set()))]
    while stack:
        name, extras = stack.pop(); key = name.lower().replace('_', '-')
        if key in seen: continue
        try: d = md.distribution(name)
        except md.PackageNotFoundError: continue
        seen.add(key)
        for req in d.requires or []:
            r = Requirement(req)
            ok = r.marker is None or any(r.marker.evaluate({'extra': e}) for e in (extras or {''})) if r.marker else True
            if r.marker and not extras: ok = r.marker.evaluate({'extra': ''})
            if ok: stack.append((r.name, set(r.extras)))
    size = 0
    for name in seen:
        d = md.distribution(name)
        for f in d.files or []:
            try: size += os.path.getsize(d.locate_file(f))
            except OSError: pass
    import importlib.metadata as md2
    return {'version': md2.version(dist), 'install_mb': round(size / 1e6, 1), 'deps': len(seen) - 1}

def perf(r, items_count):
    if 'items' not in r: return {}
    secs = [x['sec'] for x in r['items']]
    return {'cold_start_s': round(r.get('first_done_s', 0), 3), 'import_s': round(r.get('import_s', 0), 3), 'total_s': round(r.get('total_s', 0), 3),
            'items_per_s': round(len(secs) / max(1e-9, sum(secs)), 2), 'peak_rss_mb': round(r.get('peak_rss_mb', 0), 1),
            'errors': sum(1 for x in r['items'] if not x['ok'])}

# ---------------- scorers ----------------
def score_json(items, r):
    by_cat = defaultdict(lambda: [0, 0]); fails = []
    big = None
    for case, o in zip(items, r['items']):
        ok = o['ok'] and S.strict_eq(o['out'], case['truth'])
        if case['category'] == 'throughput':
            big = {'ok': ok, 'sec': round(o['sec'], 3), 'mb_per_s': round(len(case['input']) / 1e6 / max(o['sec'], 1e-9), 2)}; continue
        by_cat[case['category']][0] += ok; by_cat[case['category']][1] += 1
        if not ok: fails.append(case['id'])
    tot = sum(v[1] for v in by_cat.values()); good = sum(v[0] for v in by_cat.values())
    return {'exact': good, 'cases': tot, 'exact_pct': round(100 * good / tot, 1), 'by_category': {k: f'{v[0]}/{v[1]}' for k, v in by_cat.items()},
            'failed_cases': fails, 'big_2mb': big}

def score_pdf(items, r):
    tt = json.load(open(f'{C}/pdf/tables/truth.json')); lt = json.load(open(f'{C}/pdf/truth_layout.json'))
    tab = Counter(); per = {}; text = {}; toks = 0; has_md = False
    for path, o in zip(items, r['items']):
        name = os.path.basename(path)[:-4]
        out = o.get('out') or {}
        md = out.get('md'); has_md = has_md or md is not None
        got = out.get('tables') if out.get('tables') is not None else S.md_tables(md)
        toks += S.tokens(md or '')
        if name in tt or name in ('L2-merged-cells', 'L3-borderless'):
            truth = tt[name] if name in tt else lt[name]['tables']; spans = [] if name in tt else lt[name]['span_cells']
            s = S.score_tables(truth, got if o['ok'] else [], spans, multipage=name.startswith('05'))
            tab.update({k: v for k, v in s.items()}); per[name] = round(100 * s['grid_ok'] / s['grid_total'])
        if md is not None or not o['ok']:
            md = md or ''
            if name == 'L1-two-column': text['order'] = round(S.order_score(lt[name]['order'], md), 3); text['L1_recall'] = round(S.word_recall(lt[name]['body'], md), 3)
            if name == 'L4-headers-footers':
                text['boiler_hits'] = S.boilerplate_hits(lt[name]['boilerplate'], md); text['boiler_max'] = 3 * 2 + 3 + lt[name]['pages']
                text['L4_recall'] = round(S.word_recall(lt[name]['body'], md), 3)
            if name == 'L5-scanned': text['scan_recall'] = round(S.word_recall(lt[name]['body'], md), 3)
            if name == 'L6-cid-no-tounicode': text['cid_recall'] = round(S.word_recall(lt[name]['body'], md), 3); text['cid_garbage_chars'] = S.garbage_chars(md)
    f1 = 2 * tab['tp'] / max(1, 2 * tab['tp'] + tab['fp'] + tab['fn'])
    return {'grid_acc_pct': round(100 * tab['grid_ok'] / max(1, tab['grid_total']), 1), 'cell_f1': round(f1, 3), 'per_doc_grid_pct': per,
            'text': text if has_md else None, 'output_tokens': toks if has_md else None,
            'errors': [os.path.basename(p) + ': ' + o.get('err', '') for p, o in zip(items, r['items']) if not o['ok']]}

def score_html(items, r):
    tr = json.load(open(f'{C}/html/truth.json')); tab = Counter(); rec = []; boiler = 0; tin = tout = 0; has_md = False
    for path, o in zip(items, r['items']):
        name = os.path.basename(path)[:-5]; t = tr[name]; out = o.get('out') or {}
        md = out.get('md'); has_md = has_md or md is not None
        got = out.get('tables') if out.get('tables') is not None else S.md_tables(md)
        s = S.score_tables(t['tables'], got if o['ok'] else [], t['span_cells']); tab.update(s)
        tin += S.tokens(open(path, encoding='utf-8').read())
        if md is not None:
            rec.append(S.word_recall(t['body'], md)); boiler += sum(1 for b in t['boilerplate'] if b.lower() in md.lower()); tout += S.tokens(md)
    f1 = 2 * tab['tp'] / max(1, 2 * tab['tp'] + tab['fp'] + tab['fn'])
    res = {'grid_acc_pct': round(100 * tab['grid_ok'] / max(1, tab['grid_total']), 1), 'cell_f1': round(f1, 3)}
    if has_md:
        res.update({'body_recall': round(statistics.mean(rec), 3), 'boilerplate_kinds_kept': f'{boiler}/{5 * len(items)}', 'html_tokens': tin, 'output_tokens': tout,
                    'token_reduction_pct': round(100 * (1 - tout / tin), 1)})
    return res

def score_chunk(items, r):
    agg = Counter(); docs = {}
    for path, o in zip(items, r['items']):
        if not o['ok']: docs[os.path.basename(path)] = o.get('err'); continue
        m = S.chunk_metrics(open(path, encoding='utf-8').read(), o['out'], 512)
        docs[os.path.basename(path)] = m
        for k in ('chunks', 'over_budget', 'tiny', 'broken_tables', 'broken_code', 'located', 'with_heading'): agg[k] += m[k]
    ms = [d for d in docs.values() if isinstance(d, dict)]
    failed = [k for k, d in docs.items() if not isinstance(d, dict)]
    if not ms: return {'docs': docs, 'files_failed': len(failed)}
    return {'chunks': agg['chunks'], 'tok_mean': round(statistics.mean(d['tok_mean'] for d in ms), 1), 'tok_max': max(d['tok_max'] for d in ms),
            'tok_std': round(statistics.mean(d['tok_std'] for d in ms), 1), 'over_512_pct': round(100 * agg['over_budget'] / agg['chunks'], 1),
            'tiny_pct': round(100 * agg['tiny'] / agg['chunks'], 1), 'broken_tables': agg['broken_tables'], 'broken_code': agg['broken_code'],
            'heading_kept_pct': round(100 * agg['with_heading'] / max(1, agg['located']), 1), 'coverage': round(min(d['coverage'] for d in ms), 4),
            'token_ratio': round(statistics.mean(d['token_ratio'] for d in ms), 3), 'docs': docs, 'files_failed': len(failed)}

def score_dedupe(items, r):
    t = json.load(open(f'{C}/csv/truth.json')); rows = t['rows']
    o = r['items'][0]
    if not o['ok']: return {'error': o['err']}
    kept = set(o['out']); ents_kept = Counter(rows[k]['entity'] for k in kept if k in rows)
    caught = defaultdict(lambda: [0, 0])
    orig = {v['entity']: rid for rid, v in rows.items() if v['variant'] == 'original'}
    for rid, v in rows.items():
        if v['variant'] != 'original':
            caught[v['variant']][1] += 1
            # caught = this copy and the original were collapsed into one kept row
            if not (rid in kept and orig[v['entity']] in kept) and ents_kept[v['entity']]: caught[v['variant']][0] += 1
    return {'rows_in': len(rows), 'rows_kept': len(kept), 'true_unique': t['entities'], 'duplicates_left': len(kept) - len(ents_kept),
            'people_lost': t['entities'] - len(ents_kept), 'caught_by_kind': {k: f'{a}/{b}' for k, (a, b) in sorted(caught.items())}}

def score_list(name):
    def f(items, r):
        truth = [x['truth'] for x in json.load(open(f'{C}/csv/{name}.json'))]
        ok = sum(1 for tr, o in zip(truth, r['items']) if o['ok'] and o['out'] == tr)
        return {'correct': ok, 'cases': len(truth), 'accuracy_pct': round(100 * ok / len(truth), 1)}
    return f

SCORERS = {'json': score_json, 'pdf': score_pdf, 'html': score_html, 'chunk': score_chunk, 'dedupe': score_dedupe, 'phones': score_list('phones'), 'dates': score_list('dates')}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--sections', default=','.join(ADAPTERS)); ap.add_argument('--tools', default='')
    ap.add_argument('--timeout', type=int, default=2400); ap.add_argument('--repeats', type=int, default=3); ap.add_argument('--out', default=os.path.join(ROOT, 'results', 'results.json'))
    a = ap.parse_args()
    prev = json.load(open(a.out)) if os.path.exists(a.out) else {}
    import importlib.metadata as md
    res = {'meta': {'date_utc': time.strftime('%Y-%m-%d %H:%M', time.gmtime()), 'python': platform.python_version(), 'machine': platform.machine(),
                    'cpus': os.cpu_count(), 'system': platform.platform(), 'tokenizer': 'tiktoken cl100k_base',
                    'llm_baseline': 'not run: no LLM API key in the environment' if not any(os.environ.get(k) for k in ('OPENAI_API_KEY', 'ANTHROPIC_API_KEY', 'GEMINI_API_KEY')) else 'key present but LLM baseline is not implemented yet'},
           'sections': prev.get('sections', {})}
    for sec in a.sections.split(','):
        items = items_for(sec); res['sections'].setdefault(sec, {})
        for tool in ADAPTERS[sec]:
            if a.tools and not any(x.strip().lower() in tool.lower() for x in a.tools.split(',')): continue
            print(f'[{sec}] {tool} ...', flush=True)
            run_worker(sec, tool, items[:1], a.timeout)          # warm-up: model downloads and disk cache, not measured
            colds = [run_worker(sec, tool, items[:1], a.timeout) for _ in range(a.repeats)]   # cold start, repeated; median is reported
            r = run_worker(sec, tool, items, a.timeout)
            raw = os.path.join(ROOT, 'results', 'raw', sec); os.makedirs(raw, exist_ok=True)
            slug = ''.join(ch if ch.isalnum() else '-' for ch in tool.lower()).strip('-')
            json.dump(r, open(os.path.join(raw, slug + '.json'), 'w'), default=str, ensure_ascii=False)
            entry = {'install': dist_stats(DISTS.get(tool))}
            if 'crash' in r: entry['status'] = 'crashed'; entry['error'] = r['crash']
            elif r.get('setup_error'):
                entry['status'] = 'not run' if r.get('not_run') else 'failed to start'; entry['error'] = r['setup_error']
            else:
                entry['status'] = 'ran'; entry['perf'] = perf(r, len(items)); entry['score'] = SCORERS[sec](items, r)
                cs = [c['first_done_s'] for c in colds if 'first_done_s' in c]; cm = [c['peak_rss_mb'] for c in colds if 'peak_rss_mb' in c]
                if cs:
                    entry['perf']['cold_start_s'] = round(statistics.median(cs), 3); entry['perf']['cold_start_runs'] = [round(x, 3) for x in cs]
                    entry['perf']['one_file_peak_mb'] = round(statistics.median(cm), 1)
            entry['run_date'] = res['meta']['date_utc']
            old = prev.get('sections', {}).get(sec, {}).get(tool)
            if entry['status'] == 'not run' and old and old.get('status') == 'ran':
                # e.g. no APIFY_TOKEN in this run: keep the last real result and say when it is from
                entry = dict(old, carried_over_from=old.get('carried_over_from') or old.get('run_date', 'an earlier run'))
            res['sections'][sec][tool] = entry
            print('   ', entry['status'], json.dumps(entry.get('score', entry.get('error')), default=str)[:300], json.dumps(entry.get('perf')), flush=True)
            os.makedirs(os.path.dirname(a.out), exist_ok=True); json.dump(res, open(a.out, 'w'), indent=1, default=str)
if __name__ == '__main__':
    main()
