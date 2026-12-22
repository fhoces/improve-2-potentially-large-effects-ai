"""Second computation with plain dictionaries and closed-form least squares; imports nothing from code/.
usage: python3 second_route.py <O*NET folder> <national_M2021_dl.xlsx> <out>"""
import sys, csv
from collections import defaultdict
import openpyxl
onet, oews, out = sys.argv[1:4]
IDS = '4.A.1.a.1 4.A.1.a.2 4.A.1.b.1 4.A.1.b.3 4.A.2.a.2 4.A.2.a.3 4.A.2.a.4 4.A.2.b.3 4.A.2.b.5 4.A.2.b.6 4.A.3.b.6 4.A.4.a.1 4.A.4.c.1'.split()
act = defaultdict(dict)
for r in csv.DictReader(open(f'{onet}/Work Activities.txt', encoding='utf-8'), delimiter='\t'):
    act[r['O*NET-SOC Code'], r['Element ID']][r['Scale ID']] = float(r['Data Value'])
phys = set()
lim = {'4.C.2.a.1.c': ('CX', 4.5), '4.C.2.d.1.c': ('CX', 3), '4.C.2.d.1.e': ('CX', 3), '4.C.2.d.1.f': ('CX', 3), '4.C.2.d.1.h': ('CX', 3)}
for r in csv.DictReader(open(f'{onet}/Work Context.txt', encoding='utf-8'), delimiter='\t'):
    q = lim.get(r['Element ID'])
    if q and r['Scale ID'] == q[0] and float(r['Data Value']) >= q[1]: phys.add(r['O*NET-SOC Code'])
ws = openpyxl.load_workbook(oews, read_only=True).worksheets[0].iter_rows(values_only=True)
h = [str(c).upper() for c in next(ws)]
emp = {}
for r in ws:
    if r[h.index('O_GROUP')] == 'detailed' and isinstance(r[h.index('TOT_EMP')], (int, float)): emp[r[h.index('OCC_CODE')]] = r[h.index('TOT_EMP')]
JOINED = {'21-1018': '21-1011 21-1014', '51-2028': '51-2022 51-2023', '53-1047': '53-1042 53-1043 53-1044 53-1049'}
def shares(L):
    n, t = defaultdict(float), defaultdict(float)
    for (o, i), v in act.items():
        t[o] += v['IM'] * v['LV']
        if i in IDS and o not in phys: n[o] += v['IM'] * min(v['LV'], L)
    six = defaultdict(list)
    for o in t: six[o[:7]].append(n[o] / t[o])
    six = {k: sum(v) / len(v) for k, v in six.items()}
    x = {}
    for o in emp:
        if o in six: x[o] = six[o]; continue
        j = [six[q] for q in JOINED.get(o, '').split() if q in six]
        if j: x[o] = sum(j) / len(j); continue
        for cut, ok in ((6, o.endswith('0')), (5, o.endswith('00'))):
            m = [v for k, v in six.items() if k[:cut] == o[:cut]]
            if ok and m: x[o] = sum(m) / len(m); break
    E = sum(emp[o] for o in x); f = lambda c: sum(emp[o] * x[o] ** p for o in x if c(x[o])) / E
    p = 1; a = f(lambda z: True); xc = f(lambda z: .1 <= z < .5); xd = f(lambda z: z >= .5); x4 = f(lambda z: .1 <= z < .4)
    p = 0; d = f(lambda z: z >= .5); d4 = f(lambda z: z >= .4)
    return dict(all=a, xc=xc, xd=xd, x4=x4, d=d, d4=d4)
s = {L: shares(L) for L in (2, 3, 4, 5, 6)}
# scenario: displaced share / T, complement work x (L/4) (10/T), drawn bars from the PDF reading
try:
    b = {r['scenario']: r for r in csv.DictReader(open(f'{out}/exhibit13_bars.csv'))}
except FileNotFoundError:
    sys.exit(f'{out}/exhibit13_bars.csv is missing: run read_figures.py first. It needs the authors\' report as a PDF (see inputs/SOURCES.tsv).')
F = {'Much less powerful': (s[2]['d'], s[2]['xc'], 2, 10), 'Slightly less powerful': (s[3]['d'], s[3]['xc'], 3, 10), 'Slightly more powerful': (s[5]['d'], s[5]['xc'], 5, 10),
     'Much more powerful': (s[6]['d'], s[6]['xc'], 6, 10), 'Slower adoption, 30 years': (s[4]['d'], s[4]['xc'], 4, 30), 'Slower adoption, 20 years': (s[4]['d'], s[4]['xc'], 4, 20),
     'No labor displacement': (0, s[4]['xc'] + s[4]['xd'], 4, 10), 'More labor displacement': (s[4]['d4'], s[4]['x4'], 4, 10)}
X = [(100 * d / T, x * L / 4 * 10 / T, *[float(b[k][c]) for c in ('displacement', 'non_displaced', 'reemployment')]) for k, (d, x, L, T) in F.items()]
a = sum(q[0] * q[2] for q in X) / sum(q[0] ** 2 for q in X)
c = sum(q[1] * q[3] for q in X) / sum(q[1] ** 2 for q in X)
e = sum(q[0] * q[4] for q in X) / sum(q[0] ** 2 for q in X)
net = (a + e) * 10 * s[4]['d'] + c * s[4]['xc']
print('all-occupation shares', {L: round(100 * v['all'], 2) for L, v in s.items()})
print('a', round(a, 3), 'b', round(c, 3), 'r', round(-e / a, 3), '| baseline net, form F4:', round(net, 3))
m = [r for r in csv.DictReader(open(f'{out}/fit.tsv'), delimiter='\t') if r['chosen'] == 'deciding'][0]
assert m['form'] == 'F4' and abs(float(m['base_net']) - net) < .002
v = [r for r in csv.DictReader(open(f'{out}/variants.tsv'), delimiter='\t') if r['kept'] != 'no'][-1]
assert all(abs(float(v[f'L{L}']) - 100 * s[L]['all']) < .006 for L in s)
print('second route: PASSED')
