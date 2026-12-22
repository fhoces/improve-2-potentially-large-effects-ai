"""Measure the drawn bars of Exhibit 8 (page 10) and Exhibit 13 (page 15) from the vector shapes of the PDF.
usage: python3 read_figures.py <report.pdf> <out folder>
The report is the authors' and is not in this repository: see inputs/SOURCES.tsv. The two csv files written here hold the authors' bars
and are not kept in the repository either (.gitignore)."""
import sys, csv, fitz
from collections import defaultdict
pdf, out = sys.argv[1], sys.argv[2]
import os
if not os.path.exists(pdf):
    sys.exit(f'{pdf} is missing: this script needs the authors\' report as a PDF, which is not in this repository. Get it from the address in inputs/SOURCES.tsv.')
doc = fitz.open(pdf)
rgb = {'dark': (0, .21, .37), 'light': (.68, .83, .94), 'grey': (.65, .65, .65)}

def bars(page, big):
    """rectangles (x0, y0, x1, y1) by colour, from the paths that hold more than one bar"""
    res = defaultdict(list)
    for d in page.get_drawings():
        if d['type'] not in ('f', 'fs') or not d['fill']:
            continue
        col = [k for k, v in rgb.items() if max(abs(a - b) for a, b in zip(v, d['fill'])) < .02]
        if not col or d['rect'].width < 6:
            continue
        for it in d['items']:
            if it[0] == 're':
                r = it[1]
                res[col[0]].append((r.x0, r.y0, r.x1, r.y1))
            elif it[0] == 'qu':
                r = it[1].rect
                res[col[0]].append((r.x0, r.y0, r.x1, r.y1))
    return res

names13 = ['Much less powerful', 'Slower adoption, 30 years', 'Slower adoption, 20 years', 'Slightly less powerful',
           'No labor displacement', 'Baseline', 'Slightly more powerful', 'More labor displacement', 'Much more powerful']
h13 = 12.677          # points of page height for one percentage point: axis marks at 115.21 (6) and 191.27 (0)
b = {k: sorted(v) for k, v in bars(doc[14], 1).items()}
rows = []
for i, r in enumerate(b['light']):                    # nine scenarios, left to right
    mid = (r[0] + r[2]) / 2
    get = lambda k: sum((q[3] - q[1]) / h13 for q in b[k] if abs((q[0] + q[2]) / 2 - mid) < 5)
    d, n, e = get('dark'), get('light'), -get('grey')
    rows.append([names13[i], round(d, 3), round(n, 3), round(e, 3), round(d + n + e, 3)])
with open(f'{out}/exhibit13_bars.csv', 'w', newline='') as f:
    csv.writer(f).writerows([['scenario', 'displacement', 'non_displaced', 'reemployment', 'net']] + rows)
print('wrote exhibit13_bars.csv:', len(rows), 'scenarios')
names8 = ['37', '49', '47', '51', '53', '35', '39', '31', 'all', '27', '29', '45', '33', '43', '19', '11', '17', '41', '23', '21', '13', '25', '15']
b = {k: sorted(v) for k, v in bars(doc[9], 1).items()}
rows = []
for i, r in enumerate(b['light']):                    # 23 groups, left to right; axis from 206.20 (0) to 119.79 (100)
    mid = (r[0] + r[2]) / 2
    get = lambda k: sum(100 * (q[3] - q[1]) / 86.41 for q in b[k] if abs((q[0] + q[2]) / 2 - mid) < 5)
    rows.append([names8[i], round(get('dark'), 1), round(get('light'), 1), round(get('grey'), 1)])
with open(f'{out}/exhibit8_bars.csv', 'w', newline='') as f:
    csv.writer(f).writerows([['group', 'unaffected', 'complemented', 'displaced']] + rows)
print('wrote exhibit8_bars.csv:', len(rows), 'groups')
