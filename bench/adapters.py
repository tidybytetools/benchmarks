"""One adapter per (section, tool). setup() does the imports (timed as part of cold start) and returns run(item).
Every adapter uses the tool's documented default or recommended settings. Nothing is tuned per test file."""
import os, re, io, json, csv, warnings
warnings.filterwarnings('ignore')
BUDGET_TOKENS = 512          # chunk size target for token-aware splitters
CHAR_BUDGET = 2000           # the same target for character-based splitters (about 4 chars per token)

# ---------------- JSON ----------------
def json_tbt():
    import json_repair_lite as j
    def run(case):
        r = j.repair_text(case['input'])
        docs = [d.get('value') if d.get('ok', True) else None for d in r['documents']]
        return docs[0] if len(docs) == 1 else docs
    return run
def json_repair_pkg():
    from json_repair import repair_json
    return lambda case: repair_json(case['input'], return_objects=True)
def json_demjson():
    import demjson3
    return lambda case: demjson3.decode(case['input'], strict=False)
def json_stdlib():
    return lambda case: json.loads(case['input'])

# ---------------- PDF ----------------
def pdf_doc2md(tables='lines'):
    def setup():
        import doc2md_lite as d
        return lambda path: {'md': d.convert(path, tables=tables)[0], 'tables': None}
    return setup
def pdf_tablepull():
    import pdf_table_pull_lite as p
    return lambda path: {'md': None, 'tables': [t['rows'] for t in p.extract(path)[0]]}
def pdf_pymupdf4llm():
    import pymupdf4llm
    return lambda path: {'md': pymupdf4llm.to_markdown(path), 'tables': None}
def pdf_pymupdf_tables():
    import pymupdf
    def run(path):
        out = []
        for page in pymupdf.open(path):
            out += [t.extract() for t in page.find_tables().tables]
        return {'md': None, 'tables': out}
    return run
def pdf_pdfplumber():
    import pdfplumber
    def run(path):
        md, tabs = [], []
        with pdfplumber.open(path) as pdf:
            for pg in pdf.pages:
                md.append(pg.extract_text() or ''); tabs += [t for t in pg.extract_tables() if t]
        return {'md': '\n\n'.join(md), 'tables': tabs}
    return run
def pdf_camelot(flavor):
    def setup():
        import camelot
        return lambda path: {'md': None, 'tables': [t.df.values.tolist() for t in camelot.read_pdf(path, pages='all', flavor=flavor)]}
    return setup
def pdf_markitdown():
    from markitdown import MarkItDown
    m = MarkItDown()
    return lambda path: {'md': m.convert(path).text_content, 'tables': None}
def _docling_converter():
    from docling.document_converter import DocumentConverter
    return DocumentConverter()
def _docling_tables(doc):
    out = []
    for t in doc.tables:
        df = t.export_to_dataframe(doc=doc)
        out.append([[str(c) for c in df.columns]] + [[('' if v is None else str(v)) for v in row] for row in df.values.tolist()])
    return out
def pdf_docling():
    conv = _docling_converter()
    def run(path):
        doc = conv.convert(path).document
        return {'md': doc.export_to_markdown(), 'tables': _docling_tables(doc)}
    return run
def _unstructured_out(els):
    from unstructured.staging.base import elements_to_md
    tabs = [getattr(e.metadata, 'text_as_html', None) for e in els if e.category == 'Table']
    from bench.scoring import html_tables
    tables = []
    for h in tabs:
        if h: tables += html_tables(h)
    return {'md': elements_to_md(els), 'tables': tables}
def pdf_unstructured(strategy):
    def setup():
        from unstructured.partition.pdf import partition_pdf
        return lambda path: _unstructured_out(partition_pdf(filename=path, strategy=strategy, infer_table_structure=(strategy == 'hi_res')))
    return setup

# ---------------- HTML ----------------
def html_doc2md():
    import doc2md_lite as d
    return lambda path: {'md': d.convert(path)[0], 'tables': None}
def html_tablelite():
    import html_table_lite as h
    return lambda path: {'md': None, 'tables': [t['rows'] for t in h.parse_tables(open(path, encoding='utf-8').read())]}
def html_pandas():
    import pandas as pd
    def run(path):
        out = []
        for df in pd.read_html(path):
            cols = df.columns
            hdr = [[str(x) for x in lvl] for lvl in zip(*cols)] if getattr(cols, 'nlevels', 1) > 1 else [[str(c) for c in cols]]
            out.append(hdr + [['' if (isinstance(v, float) and v != v) else str(v) for v in r] for r in df.values.tolist()])
        return {'md': None, 'tables': out}
    return run
def html_markitdown():
    from markitdown import MarkItDown
    m = MarkItDown()
    return lambda path: {'md': m.convert(path).text_content, 'tables': None}
def html_docling():
    conv = _docling_converter()
    def run(path):
        doc = conv.convert(path).document
        return {'md': doc.export_to_markdown(), 'tables': _docling_tables(doc)}
    return run
def html_unstructured():
    from unstructured.partition.html import partition_html
    return lambda path: _unstructured_out(partition_html(filename=path))
def html_bs4_text():
    from bs4 import BeautifulSoup
    return lambda path: {'md': BeautifulSoup(open(path, encoding='utf-8').read(), 'html.parser').get_text('\n', strip=True), 'tables': None}

# ---------------- Chunking ----------------
def chunk_tbt():
    import md_chunk_lite as m
    return lambda path: [{'text': c['text'], 'meta': ' > '.join(c.get('heading_path') or [])} for c in m.chunk_markdown(open(path, encoding='utf-8').read(), max_tokens=BUDGET_TOKENS)]
def chunk_langchain():
    from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
    hs = MarkdownHeaderTextSplitter([('#', 'h1'), ('##', 'h2'), ('###', 'h3')], strip_headers=False)
    rs = RecursiveCharacterTextSplitter.from_tiktoken_encoder(encoding_name='cl100k_base', chunk_size=BUDGET_TOKENS, chunk_overlap=0)
    def run(path):
        docs = rs.split_documents(hs.split_text(open(path, encoding='utf-8').read()))
        return [{'text': d.page_content, 'meta': ' > '.join(str(v) for v in d.metadata.values())} for d in docs]
    return run
def chunk_llamaindex():
    import tiktoken
    from llama_index.core import Document
    from llama_index.core.node_parser import MarkdownNodeParser, SentenceSplitter
    enc = tiktoken.get_encoding('cl100k_base')
    mp = MarkdownNodeParser(); sp = SentenceSplitter(chunk_size=BUDGET_TOKENS, chunk_overlap=0, tokenizer=enc.encode)
    def run(path):
        nodes = sp.get_nodes_from_documents(mp.get_nodes_from_documents([Document(text=open(path, encoding='utf-8').read())]))
        return [{'text': n.get_content(), 'meta': str(n.metadata.get('header_path', ''))} for n in nodes]
    return run
def chunk_docling():
    import tiktoken
    from docling.document_converter import DocumentConverter
    from docling_core.transforms.chunker.hybrid_chunker import HybridChunker
    from docling_core.transforms.chunker.tokenizer.openai import OpenAITokenizer
    conv = DocumentConverter()
    ch = HybridChunker(tokenizer=OpenAITokenizer(tokenizer=tiktoken.get_encoding('cl100k_base'), max_tokens=BUDGET_TOKENS))
    def run(path):
        doc = conv.convert(path).document
        return [{'text': ch.contextualize(chunk=c), 'meta': ' > '.join(c.meta.headings or [])} for c in ch.chunk(dl_doc=doc)]
    return run
def chunk_unstructured():
    from unstructured.partition.md import partition_md
    from unstructured.chunking.title import chunk_by_title
    return lambda path: [{'text': c.text, 'meta': ''} for c in chunk_by_title(partition_md(filename=path), max_characters=CHAR_BUDGET)]

# ---------------- CSV dedupe (returns the row ids that were kept) ----------------
def dd_pandas_exact():
    import pandas as pd
    def run(path):
        df = pd.read_csv(path, dtype=str, keep_default_na=False)
        return df.drop_duplicates(subset=[c for c in df.columns if c != 'rid'])['rid'].tolist()
    return run
def dd_pandas_email():
    import pandas as pd
    def run(path):
        df = pd.read_csv(path, dtype=str, keep_default_na=False)
        df['_k'] = df['email'].str.strip().str.lower()
        return df.drop_duplicates(subset=['_k'])['rid'].tolist()
    return run
def dd_recordlinkage():
    import pandas as pd, recordlinkage
    def run(path):
        df = pd.read_csv(path, dtype=str, keep_default_na=False).set_index('rid')
        df['em'] = df['email'].str.strip().str.lower(); df['nm'] = (df['first_name'] + ' ' + df['last_name']).str.lower()
        df['ph'] = df['phone'].str.replace(r'ext.*', '', regex=True).str.replace(r'\D', '', regex=True).str[-10:]
        pairs = recordlinkage.Index().full().index(df)
        c = recordlinkage.Compare(); c.exact('em', 'em', label='em'); c.string('nm', 'nm', method='levenshtein', threshold=0.85, label='nm'); c.exact('ph', 'ph', label='ph')
        f = c.compute(pairs, df)
        m = f[f.sum(axis=1) >= 2].index
        parent = {r: r for r in df.index}
        def find(x):
            while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
            return x
        for a, b in m: parent[find(a)] = find(b)
        seen, keep = set(), []
        for r in df.index:
            k = find(r)
            if k not in seen: seen.add(k); keep.append(r)
        return keep
    return run
def dd_tbt_lite():
    import csv, dedupe_contacts_lite as d
    def run(path):
        with open(path, encoding='utf-8') as f: rows = list(csv.DictReader(f))
        return [g.row['rid'] for g in d.dedupe(rows, ['email']).groups]
    return run
def dd_tbt_apify():
    import urllib.request
    tok = os.environ.get('APIFY_TOKEN')
    if not tok: raise RuntimeError('NOT_RUN: APIFY_TOKEN is not set (this tool runs on Apify)')
    def run(path):
        body = json.dumps({'dataText': open(path, encoding='utf-8').read(), 'keyFieldsText': 'email', 'looseMatch': True, 'addSourceFields': False, 'keep': 'first'}).encode()
        req = urllib.request.Request('https://api.apify.com/v2/acts/tidybytetools~dataset-merge-dedupe/run-sync-get-dataset-items?timeout=240', data=body,
                                     headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + tok})
        items = json.load(urllib.request.urlopen(req, timeout=300))
        return [r['rid'] for r in items if isinstance(r, dict) and r.get('rid')]
    return run

# ---------------- Phones / dates ----------------
def ph_tbt():
    import phone_format_lite as p
    def run(s):
        r = p.check(s, 'US'); return r['e164'] if r.get('valid') else None
    return run
def ph_phonenumbers():
    import phonenumbers as pn
    def run(s):
        try:
            n = pn.parse(s, 'US'); return pn.format_number(n, pn.PhoneNumberFormat.E164) if pn.is_valid_number(n) else None
        except Exception: return None
    return run
def ph_regex():
    def run(s):
        d = re.sub(r'\D', '', re.sub(r'ext.*', '', s))
        if len(d) == 10: return '+1' + d
        if len(d) == 11 and d[0] == '1': return '+' + d
        return None
    return run
def dt_pandas():
    import pandas as pd
    return lambda s: pd.to_datetime(s, format='mixed').strftime('%Y-%m-%d')
def dt_dateutil():
    from dateutil import parser
    return lambda s: parser.parse(s).strftime('%Y-%m-%d')

ADAPTERS = {
    'json': {'json-repair-lite (TBT)': json_tbt, 'json_repair': json_repair_pkg, 'demjson3 (non-strict)': json_demjson, 'json.loads (no repair)': json_stdlib},
    'pdf': {'doc2md-lite (TBT)': pdf_doc2md('auto'), 'doc2md-lite --tables text (TBT)': pdf_doc2md('text'), 'pdf-table-pull-lite (TBT)': pdf_tablepull,
            'pymupdf4llm': pdf_pymupdf4llm, 'PyMuPDF find_tables': pdf_pymupdf_tables, 'pdfplumber': pdf_pdfplumber, 'Camelot lattice': pdf_camelot('lattice'),
            'Camelot stream': pdf_camelot('stream'), 'MarkItDown': pdf_markitdown, 'Docling': pdf_docling, 'Unstructured hi_res': pdf_unstructured('hi_res'),
            'Unstructured fast': pdf_unstructured('fast')},
    'html': {'doc2md-lite (TBT)': html_doc2md, 'html-table-lite (TBT)': html_tablelite, 'pandas.read_html': html_pandas, 'MarkItDown': html_markitdown,
             'Docling': html_docling, 'Unstructured': html_unstructured, 'BeautifulSoup get_text': html_bs4_text},
    'chunk': {'md-chunk-lite (TBT)': chunk_tbt, 'LangChain header+recursive (tiktoken)': chunk_langchain, 'LlamaIndex Markdown+Sentence': chunk_llamaindex,
              'Docling HybridChunker': chunk_docling, 'Unstructured chunk_by_title': chunk_unstructured},
    'dedupe': {'dataset-merge-dedupe (TBT, Apify API)': dd_tbt_apify, 'dedupe-contacts-lite (TBT)': dd_tbt_lite, 'pandas drop_duplicates (exact)': dd_pandas_exact, 'pandas + email normalize': dd_pandas_email,
               'recordlinkage (email+name+phone)': dd_recordlinkage},
    'phones': {'phone-format-lite (TBT)': ph_tbt, 'phonenumbers': ph_phonenumbers, 'regex digits': ph_regex},
    'dates': {'pandas to_datetime(mixed)': dt_pandas, 'dateutil.parser': dt_dateutil},
}
# which installed distribution each tool is (for version, install size and dependency count)
DISTS = {'json-repair-lite (TBT)': 'json-repair-lite', 'json_repair': 'json-repair', 'demjson3 (non-strict)': 'demjson3', 'json.loads (no repair)': None,
         'doc2md-lite (TBT)': 'doc2md-lite', 'doc2md-lite --tables text (TBT)': 'doc2md-lite', 'pdf-table-pull-lite (TBT)': 'pdf-table-pull-lite',
         'pymupdf4llm': 'pymupdf4llm', 'PyMuPDF find_tables': 'pymupdf', 'pdfplumber': 'pdfplumber', 'Camelot lattice': 'camelot-py', 'Camelot stream': 'camelot-py',
         'MarkItDown': 'markitdown', 'Docling': 'docling', 'Unstructured hi_res': 'unstructured', 'Unstructured fast': 'unstructured', 'Unstructured': 'unstructured',
         'html-table-lite (TBT)': 'html-table-lite', 'pandas.read_html': 'pandas', 'BeautifulSoup get_text': 'beautifulsoup4',
         'md-chunk-lite (TBT)': 'md-chunk-lite', 'LangChain header+recursive (tiktoken)': 'langchain-text-splitters', 'LlamaIndex Markdown+Sentence': 'llama-index-core',
         'Docling HybridChunker': 'docling', 'Unstructured chunk_by_title': 'unstructured', 'dataset-merge-dedupe (TBT, Apify API)': None, 'dedupe-contacts-lite (TBT)': 'dedupe-contacts-lite',
         'pandas drop_duplicates (exact)': 'pandas', 'pandas + email normalize': 'pandas', 'recordlinkage (email+name+phone)': 'recordlinkage',
         'phone-format-lite (TBT)': 'phone-format-lite', 'phonenumbers': 'phonenumbers', 'regex digits': None, 'pandas to_datetime(mixed)': 'pandas', 'dateutil.parser': 'python-dateutil'}
