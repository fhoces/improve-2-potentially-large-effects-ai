"""Diagnosis only, written after the result by the second check. Nothing here sets a default or the deciding run.
1. The main number under each of the seven exposure runs of variants.tsv and each of the four forms of the last step.
2. The main number when the report's own printed shares (7, 63, 30 percent) replace the computed ones in the baseline.
3. What a guess with no occupation data at all gives, from the bars of the other scenarios.
usage: python3 what_the_miss_shows.py <O*NET folder> <national_M2021_dl.xlsx> <out>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import numpy as np, pandas as pd
from exposure import load, run, split, DEFAULT, VARIANTS
from targets import load_ex13
onet, oews, out = sys.argv[1:4]
EX13 = load_ex13(out)
data = load(onet, oews); det = data[2]
FORMS = {'F1': lambda s: s['c'], 'F2': lambda s: s['c'] * s['L'] / 4, 'F3': lambda s: s['x'], 'F4': lambda s: s['x'] * s['L'] / 4}
SET = {'Much less powerful AI': (2, 10, .5), 'Slightly less powerful AI': (3, 10, .5), 'Slightly more powerful AI': (5, 10, .5), 'Much more powerful AI': (6, 10, .5),
       'Slower adoption, 30 years': (4, 30, .5), 'Slower adoption, 20 years': (4, 20, .5), 'More labor displacement': (4, 10, .4),
       'No labor displacement': (4, 10, .5), 'Baseline': (4, 10, .5)}
def scenarios(res, printed=False):
    S = {}
    for n, (L, T, cut) in SET.items():
        q = split(res[f'L{L}'], det, cut); d, c, x = q['d'], q['c'], q['xc']
        if printed and L == 4 and cut == .5: d, c = .07, .63
        if n == 'No labor displacement': d, c, x = 0, c + d, x + q['xd']
        S[n] = dict(L=L, T=T, d=d, c=c, x=x)
    return S
def ratio(x, y):                                         # least squares through the origin
    x, y = np.array(x), np.array(y); return (x * y).sum() / (x * x).sum() if (x * x).sum() else np.nan
def fitted(S, f):
    o = [n for n in EX13 if n != 'Baseline']
    X = [100 * S[n]['d'] / S[n]['T'] for n in o]; Y = [f(S[n]) * 10 / S[n]['T'] for n in o]
    a, b, e = ratio(X, [EX13[n][0] for n in o]), ratio(Y, [EX13[n][1] for n in o]), ratio(X, [EX13[n][2] for n in o])
    B = S['Baseline']; return [np.nan_to_num(a) * 10 * B['d'], b * f(B), np.nan_to_num(e) * 10 * B['d']]
rows, cur = [], dict(DEFAULT)
kept = pd.read_csv(f'{out}/variants.tsv', sep='\t').set_index('run').kept
def add(name, o):
    global last
    last = run(data, o)['res']; S = scenarios(last)
    rows.append({'exposure_run': name, 'kept': kept[name], 'displaced': round(100 * S['Baseline']['d'], 2),
                 **{f'net_{k}': round(sum(fitted(S, f)), 3) for k, f in FORMS.items()}, 'net_no_fit': round(10 * S['Baseline']['d'] * .9 + 2.6 * S['Baseline']['c'], 3)})
add('default', cur)
for name, ch in VARIANTS:
    add(name, {**cur, **ch})
    if kept[name] == 'yes': cur.update(ch)
t = pd.DataFrame(rows); t.to_csv(f'{out}/miss_by_variant.tsv', sep='\t', index=False)
print('1. main number by exposure run and form (rule: 1.44 to 1.56)'); print(t.to_string())
res = run(data, cur)['res']; S = scenarios(res, printed=True); B = S['Baseline']
print('\n2. printed shares 7 and 63 percent in the baseline')
print('   no fit: ', [round(v, 3) for v in (10 * B['d'], 2.6 * B['c'], -B['d'])], 'sum', round(9 * B['d'] + 2.6 * B['c'], 3))
for k in ('F1', 'F2'):
    v = fitted(S, FORMS[k]); print('   fitted', k, [round(q, 3) for q in v], 'sum', round(sum(v), 3))
net = {n: sum(EX13[n][:3]) for n in EX13}
print('\n3. no occupation data: mean of the eight other sums', round(np.mean([v for n, v in net.items() if n != 'Baseline']), 3),
      '| twice the 20-year sum', round(2 * net['Slower adoption, 20 years'], 3), '| three times the 30-year sum', round(3 * net['Slower adoption, 30 years'], 3))
x = res['L4']; k = x.notna(); e = det.TOT_EMP[k] / det.TOT_EMP[k].sum()
print('\nemployment share by exposure, percent:', {f'{a} to {b}': round(100 * e[(x[k] >= a / 100) & (x[k] < b / 100)].sum(), 2) for a, b in ((40, 45), (45, 48), (48, 50), (50, 100))}, '| highest', round(100 * x.max(), 1))
