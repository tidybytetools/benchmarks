"""Make 6 test PDFs with known tables (ground truth in truth.json)."""
import json
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
ss = getSampleStyleSheet(); P = lambda t: Paragraph(t, ss['BodyText'])
truth = {}
def build(name, flow, tables):
    SimpleDocTemplate(name + '.pdf', pagesize=letter, leftMargin=54, rightMargin=54, topMargin=60, bottomMargin=60).build(flow)
    truth[name] = tables
GRID = [('GRID', (0, 0), (-1, -1), 0.7, colors.black), ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey), ('FONTSIZE', (0, 0), (-1, -1), 9)]
# 1 ruled invoice
t1 = [['Item', 'Qty', 'Unit price', 'Total']] + [[f'Widget {c}', str(q), f'${p:.2f}', f'${q*p:.2f}'] for c, q, p in [('A', 3, 4.5), ('B', 10, 1.25), ('C', 1, 99.0), ('D', 7, 12.4), ('E', 2, 0.99)]]
build('01-ruled-invoice', [P('Invoice 1042'), Spacer(1, 12), Table(t1, style=GRID), Spacer(1, 12), P('Thank you for your business.')], [t1])
# 2 borderless statement
rows = [('Revenue', '1,204,500', '1,010,200', '19.2%'), ('Cost of sales', '(640,100)', '(552,000)', '16.0%'), ('Gross profit', '564,400', '458,200', '23.2%'),
        ('Operating costs', '(310,250)', '(298,700)', '3.9%'), ('Operating income', '254,150', '159,500', '59.3%'), ('Interest', '(12,000)', '(15,500)', '-22.6%'),
        ('Tax', '(60,538)', '(36,000)', '68.2%'), ('Net income', '181,612', '108,000', '68.2%')]
t2 = [['Line', '2026', '2025', 'Change']] + [list(r) for r in rows]
build('02-borderless-statement', [P('Income statement, year ended Dec 31'), Spacer(1, 12),
      Table(t2, colWidths=[150, 90, 90, 70], style=[('FONTSIZE', (0, 0), (-1, -1), 9), ('ALIGN', (1, 0), (-1, -1), 'RIGHT')])], [t2])
# 3 ruled with wrapped cells
t3 = [['Feature', 'Description', 'Plan'], ['SSO', 'Single sign-on with SAML and OIDC so your team signs in once and admins can switch access off in one place.', 'Team'],
      ['Audit log', 'Every change is stored for 90 days and can be exported.', 'Business'], ['API', 'REST API with 1,000 requests per minute and signed webhooks.', 'All']]
t3p = [[Paragraph(c, ss['BodyText']) if i else c for c in r] for i, r in enumerate(t3)]
build('03-ruled-wrapped-cells', [P('Plans'), Spacer(1, 10), Table(t3p, colWidths=[80, 300, 70], style=GRID)], [t3])
# 4 two ruled tables on one page
ta = [['Region', 'Q1', 'Q2'], ['North', '120', '130'], ['South', '98', '101'], ['West', '77', '90']]
tb = [['Plan', 'Price', 'Seats'], ['Free', '$0', '1'], ['Pro', '$12', '5'], ['Team', '$40', '25']]
build('04-two-tables', [P('Sales by region'), Table(ta, style=GRID), Spacer(1, 30), P('Pricing'), Table(tb, style=GRID)], [ta, tb])
# 5 table that runs across 3 pages with a repeated header
hdr = ['ID', 'Name', 'City', 'Score']
body = [[str(1000 + i), f'Person {i:02d}', ['Austin', 'Boston', 'Chicago', 'Denver'][i % 4], str(50 + (i * 7) % 50)] for i in range(1, 121)]
t5 = [hdr] + body
build('05-long-multipage', [P('Roster'), Table(t5, repeatRows=1, style=GRID + [('FONTSIZE', (0, 0), (-1, -1), 10)])], [t5])
# 6 horizontal rules only, striped rows
t6 = [['SKU', 'Product', 'Stock', 'Price', 'Supplier']] + [[f'SKU-{100+i}', n, str(s), f'${p}', sp] for i, (n, s, p, sp) in enumerate([
    ('Desk lamp', 14, 29, 'Brightco'), ('USB hub', 220, 18, 'Portly'), ('Notebook', 540, 4, 'Paperjoy'), ('Mug', 80, 9, 'Clayworks'), ('Stand', 31, 45, 'Brightco'), ('Cable', 900, 3, 'Portly'), ('Chair mat', 12, 60, 'Floorly')])]
build('06-striped-rules-only', [P('Inventory'), Spacer(1, 10), Table(t6, style=[('FONTSIZE', (0, 0), (-1, -1), 9), ('LINEBELOW', (0, 0), (-1, 0), 1, colors.black),
      ('LINEBELOW', (0, -1), (-1, -1), 1, colors.black), ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.white])])], [t6])
# 7 ruled table with empty cells (added after the 1.3.5 fix, so it is a held-out case)
t7 = [['Task', 'Owner', 'Due', 'Notes'], ['Draft spec', 'Ana', '', 'Waiting on legal'], ['Review', '', 'Dec 14', ''], ['Ship', 'Lee', 'Dec 20', 'Needs QA'], ['Retro', '', '', '']]
build('07-ruled-empty-cells', [P('Plan'), Spacer(1, 8), Table(t7, style=GRID)], [t7])
# 8 borderless table sitting between paragraphs (held-out)
t8 = [['City', 'Population', 'Area km2'], ['Lagos', '15,388,000', '1,171'], ['Cairo', '10,100,000', '3,085'], ['Lima', '10,719,000', '2,672'], ['Oslo', '709,000', '454']]
lorem = 'The table below lists four cities. Figures are rounded and come from public statistics offices, so small differences between sources are normal. '
build('08-borderless-between-text', [P(lorem * 3), Spacer(1, 10), Table(t8, colWidths=[120, 100, 80], style=[('FONTSIZE', (0, 0), (-1, -1), 9), ('ALIGN', (1, 0), (-1, -1), 'RIGHT')]), Spacer(1, 10), P(lorem * 3)], [t8])
# 9 shaded header band and zebra fills, no lines at all (held-out)
t9 = [['Month', 'Visits', 'Signups', 'Rate']] + [[m, f'{v:,}', str(sgn), f'{100*sgn/v:.1f}%'] for m, v, sgn in [('Jul', 12400, 310), ('Aug', 15800, 395), ('Sep', 17100, 462), ('Oct', 21900, 569), ('Nov', 26400, 713), ('Dec', 30250, 877)]]
build('09-shaded-no-lines', [P('Traffic'), Spacer(1, 8), Table(t9, style=[('FONTSIZE', (0, 0), (-1, -1), 10), ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2b6cb0')), ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
      ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.white])])], [t9])
json.dump(truth, open('truth.json', 'w'), indent=1)
print({k: [len(t) for t in v] for k, v in truth.items()})
