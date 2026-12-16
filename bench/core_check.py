"""Core-install check: doc2md-lite and pdf-table-pull-lite installed on their own (no [ocr] extra, no PyMuPDF),
with the tesseract program hidden from PATH. This is what a plain `pip install doc2md-lite` gives on a machine without tesseract.
Writes results/core-install.json. Run: python -m bench.core_check"""
import json, os, sys, subprocess, tempfile, importlib.metadata as md
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main():
    out = {'note': __doc__.strip().splitlines()[0]}
    with tempfile.TemporaryDirectory() as tmp:
        venv = os.path.join(tmp, 'venv'); bindir = os.path.join(tmp, 'bin'); os.makedirs(bindir)
        # PATH with tesseract removed (symlinks to everything else are not needed: keep dirs that do not contain tesseract)
        path = os.pathsep.join(p for p in os.environ.get('PATH', '').split(os.pathsep) if p and not os.path.exists(os.path.join(p, 'tesseract')))
        uv = 'uv'
        subprocess.run([uv, 'venv', venv, '--python', '3.12', '-q'], check=True, env=dict(os.environ, UV_LINK_MODE='copy'))
        py = os.path.join(venv, 'bin', 'python')
        vers = {}
        for dist in ('doc2md-lite', 'pdf-table-pull-lite'):
            vers[dist] = md.version(dist)   # same version the main benchmark used
        subprocess.run([uv, 'pip', 'install', '--python', py, '-q'] + [f'{k}=={v}' for k, v in vers.items()], check=True, env=dict(os.environ, UV_LINK_MODE='copy'))
        installed = subprocess.run([uv, 'pip', 'list', '--python', py], capture_output=True, text=True).stdout.lower()
        out['versions'] = vers
        out['ocr_packages_present'] = [p for p in ('rapidocr', 'onnxruntime', 'pymupdf') if p in installed]
        out['tesseract_on_path'] = any(os.path.exists(os.path.join(p, 'tesseract')) for p in path.split(os.pathsep))
        env = dict(os.environ, PATH=path, PYTHONWARNINGS='ignore')
        res_path = os.path.join(tmp, 'res.json')
        code = r'''
import sys, json, glob, os
sys.path.insert(0, %r)
from bench import scoring as S
import doc2md_lite as d, pdf_table_pull_lite as p
C = %r
lt = json.load(open(C + '/pdf/truth_layout.json')); tt = json.load(open(C + '/pdf/tables/truth.json'))
res = {}
for label, kw in (('default (ocr=auto)', {}), ('ocr=off', {'ocr': 'off'})):
    md_, info = d.convert(C + '/pdf/L5-scanned.pdf', **kw)
    r = {'scan_recall': round(S.word_recall(lt['L5-scanned']['body'], md_), 3), 'ocr_pages': info.get('ocr_pages'), 'scanned_pages': info.get('scanned_pages')}
    md1, _ = d.convert(C + '/pdf/L1-two-column.pdf', **kw); r['order'] = round(S.order_score(lt['L1-two-column']['order'], md1), 3)
    md4, _ = d.convert(C + '/pdf/L4-headers-footers.pdf', **kw); r['boiler_hits'] = S.boilerplate_hits(lt['L4-headers-footers']['boilerplate'], md4)
    md6, _ = d.convert(C + '/pdf/L6-cid-no-tounicode.pdf', **kw); r['cid_recall'] = round(S.word_recall(lt['L6-cid-no-tounicode']['body'], md6), 3)
    res[label] = r
from collections import Counter
for name, fn in (('doc2md-lite (auto)', lambda f: S.md_tables(d.convert(f)[0])), ('pdf-table-pull-lite', lambda f: [t['rows'] for t in p.extract(f)[0]])):
    agg = Counter(); per = {}
    for f in sorted(glob.glob(C + '/pdf/tables/*.pdf')) + [C + '/pdf/L2-merged-cells.pdf', C + '/pdf/L3-borderless.pdf']:
        n = os.path.basename(f)[:-4]
        truth = tt[n] if n in tt else lt[n]['tables']; spans = [] if n in tt else lt[n]['span_cells']
        s = S.score_tables(truth, fn(f), spans, multipage=n.startswith('05'))
        agg.update(s); per[n] = round(100 * s['grid_ok'] / s['grid_total'])
    res[name] = {'grid_acc_pct': round(100 * agg['grid_ok'] / agg['grid_total'], 1), 'per_doc_grid_pct': per}
json.dump(res, open(%r, 'w'), indent=1)
''' % (ROOT, os.path.join(ROOT, 'corpus'), res_path)
        subprocess.run([py, '-c', code], check=True, env=env, cwd=ROOT)
        out['results'] = json.load(open(res_path))
    json.dump(out, open(os.path.join(ROOT, 'results', 'core-install.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))

if __name__ == '__main__':
    main()
