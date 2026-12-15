"""Layout PDFs with known truth: two-column reading order, ruled table with merged cells, borderless table,
running headers/footers/watermark, one scanned (image-only) page, and one CID font with its ToUnicode map removed.
All text is generated here. Writes corpus/pdf/*.pdf and corpus/pdf/truth_layout.json."""
import json, os, random, io
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Frame, PageTemplate, BaseDocTemplate, FrameBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'corpus', 'pdf'); os.makedirs(OUT, exist_ok=True)
ss = getSampleStyleSheet()
rnd = random.Random(42)
WORDS = ('river stone maple copper lantern orbit meadow harbor cinder velvet quartz willow ember signal canyon falcon '
         'garden pixel ledger saddle thunder marble prairie anchor beacon cobalt dune glacier hazel island juniper '
         'kettle lemon mosaic nectar oyster pepper quiver raven summit timber umber violet walnut yarrow zephyr').split()
def sentence(n=12):
    return ' '.join(rnd.choice(WORDS) for _ in range(n)).capitalize() + '.'
def para(i, n=4):
    # every paragraph opens with a unique marker so order can be checked
    return f'Section{i:02d} ' + ' '.join(sentence() for _ in range(n))
truth = {}

# 1) two-column article: title full width, then 10 paragraphs flowing left column then right column
def two_column():
    path = os.path.join(OUT, 'L1-two-column.pdf')
    doc = BaseDocTemplate(path, pagesize=letter, leftMargin=54, rightMargin=54, topMargin=54, bottomMargin=54)
    W, H = letter; gap = 18; cw = (W - 108 - gap) / 2
    title = Frame(54, H - 54 - 50, W - 108, 50, id='t')
    left = Frame(54, 54, cw, H - 108 - 56, id='l'); right = Frame(54 + cw + gap, 54, cw, H - 108 - 56, id='r')
    doc.addPageTemplates([PageTemplate(id='p', frames=[title, left, right])])
    paras = [para(i, 3) for i in range(1, 11)]
    flow = [Paragraph('Field notes on quiet harbors', ss['Title']), FrameBreak()]
    for i, p in enumerate(paras):
        flow.append(Paragraph(p, ss['BodyText'])); flow.append(Spacer(1, 6))
        if i == 4: flow.append(FrameBreak())
    doc.build(flow)
    truth['L1-two-column'] = {'order': [p.split()[0] for p in paras], 'body': ['Field notes on quiet harbors'] + paras}

# 2) ruled table with merged cells (colspan header + rowspan)
def merged():
    path = os.path.join(OUT, 'L2-merged-cells.pdf')
    data = [['Region', 'Sales', '', 'Staff'],
            ['', '2025', '2026', ''],
            ['North', '120', '135', '14'],
            ['', '98', '101', '9'],
            ['West', '77', '90', '11']]
    style = [('GRID', (0, 0), (-1, -1), 0.7, colors.black), ('SPAN', (1, 0), (2, 0)), ('SPAN', (0, 0), (0, 1)), ('SPAN', (3, 0), (3, 1)),
             ('SPAN', (0, 2), (0, 3)), ('FONTSIZE', (0, 0), (-1, -1), 9), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')]
    SimpleDocTemplate(path, pagesize=letter).build([Paragraph('Regional sales by year', ss['Heading2']), Spacer(1, 8), Table(data, style=style, colWidths=[90, 70, 70, 60])])
    # truth grid: spanned positions may be empty or repeat the span value; both accepted
    truth['L2-merged-cells'] = {'tables': [[['Region', 'Sales', 'Sales', 'Staff'], ['Region', '2025', '2026', 'Staff'], ['North', '120', '135', '14'], ['North', '98', '101', '9'], ['West', '77', '90', '11']]],
                                'span_cells': [[0, 2], [1, 0], [1, 3], [3, 0]]}

# 3) borderless table between paragraphs
def borderless():
    path = os.path.join(OUT, 'L3-borderless.pdf')
    data = [['Product', 'Units', 'Price', 'Region']] + [[f'Item {c}', str(rnd.randint(1, 900)), f'{rnd.randint(1, 99)}.{rnd.randint(10, 99)}', rnd.choice(['East', 'West', 'North'])] for c in 'ABCDEFGHIJ']
    flow = [Paragraph(sentence(20), ss['BodyText']), Spacer(1, 10), Table(data, colWidths=[110, 70, 70, 80], style=[('FONTSIZE', (0, 0), (-1, -1), 9), ('ALIGN', (1, 0), (2, -1), 'RIGHT')]), Spacer(1, 10), Paragraph(sentence(20), ss['BodyText'])]
    SimpleDocTemplate(path, pagesize=letter).build(flow)
    truth['L3-borderless'] = {'tables': [data], 'span_cells': []}

# 4) running header, footer and DRAFT watermark on 3 pages
def headers_footers():
    path = os.path.join(OUT, 'L4-headers-footers.pdf')
    paras = [para(i, 4) for i in range(20, 50)]
    def deco(c, d):
        c.saveState(); c.setFont('Helvetica', 8)
        c.drawString(54, letter[1] - 36, 'NORTHWIND LOGISTICS - INTERNAL MEMO')
        c.drawRightString(letter[0] - 54, 30, f'Page {d.page}')
        c.setFillColor(colors.Color(0.85, 0.85, 0.85)); c.setFont('Helvetica-Bold', 90)
        c.translate(letter[0] / 2, letter[1] / 2); c.rotate(45); c.drawCentredString(0, 0, 'DRAFT'); c.restoreState()
    doc = SimpleDocTemplate(path, pagesize=letter, topMargin=72, bottomMargin=72)
    flow = []
    for p in paras: flow += [Paragraph(p, ss['BodyText']), Spacer(1, 8)]
    doc.build(flow, onFirstPage=deco, onLaterPages=deco)
    from pypdf import PdfReader
    n = len(PdfReader(path).pages)
    truth['L4-headers-footers'] = {'body': paras, 'boilerplate': ['NORTHWIND LOGISTICS', 'INTERNAL MEMO', 'DRAFT'] + [f'Page {k}' for k in range(1, n + 1)], 'pages': n}

# 5) scanned page: text drawn into a 200 dpi image, PDF has no text layer
def scanned():
    from PIL import Image, ImageDraw, ImageFont
    path = os.path.join(OUT, 'L5-scanned.pdf')
    lines = [sentence(9) for _ in range(18)]
    img = Image.new('L', (1700, 2200), 255); d = ImageDraw.Draw(img)
    font = ImageFont.truetype('DejaVuSans.ttf', 34) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') else ImageFont.load_default()
    try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 34)
    except Exception: pass
    for i, ln in enumerate(lines): d.text((150, 200 + i * 90), ln, fill=0, font=font)
    img = img.rotate(0.6, fillcolor=255)  # slight skew like a real scan
    buf = io.BytesIO(); img.save(buf, 'PNG'); buf.seek(0)
    from reportlab.lib.utils import ImageReader
    c = canvas.Canvas(path, pagesize=letter); c.drawImage(ImageReader(buf), 0, 0, letter[0], letter[1]); c.showPage(); c.save()
    truth['L5-scanned'] = {'body': lines}

# 6) CID (Type0 / Identity-H) font with the ToUnicode map removed: text layer exists but maps to nothing
def cid_broken():
    import fitz
    path = os.path.join(OUT, 'L6-cid-no-tounicode.pdf')
    font = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    lines = [sentence(8) for _ in range(12)]
    doc = fitz.open(); page = doc.new_page(width=612, height=792)
    page.insert_font(fontname='F0', fontfile=font)
    for i, ln in enumerate(lines): page.insert_text((60, 90 + i * 28), ln, fontname='F0', fontsize=13)
    raw = doc.tobytes(); doc = fitz.open('pdf', raw)
    removed = 0
    for xref in range(1, doc.xref_length()):
        try: t = doc.xref_get_key(xref, 'ToUnicode')
        except Exception: continue
        if t[0] != 'null':
            doc.xref_set_key(xref, 'ToUnicode', 'null'); removed += 1
    doc.save(path, garbage=3)
    truth['L6-cid-no-tounicode'] = {'body': lines, 'tounicode_removed': removed}

if __name__ == '__main__':
    two_column(); merged(); borderless(); headers_footers(); scanned(); cid_broken()
    json.dump(truth, open(os.path.join(OUT, 'truth_layout.json'), 'w'), indent=1)
    print({k: list(v) for k, v in truth.items()}, truth['L6-cid-no-tounicode']['tounicode_removed'])
