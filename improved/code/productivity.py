"""Steps 2 and 3. The three effects of Exhibit 13 and their sum.
usage: python3 productivity.py <out folder>      (reads out/shares.csv, made by exposure.py)"""
import sys
import numpy as np, pandas as pd
from scipy.optimize import least_squares
from targets import load_ex13, STUDIES
out = sys.argv[1]
EX13 = load_ex13(out)
sh = pd.read_csv(f'{out}/shares.csv'); sh = sh[sh.choices == 'kept'].set_index(['scenario', 'cut'])
band = lambda v: 1.44 <= v <= 1.56

def setting(name):
    L, T, cut = 4, 10, .5
    if 'Much less' in name: L = 2
    if 'Slightly less' in name: L = 3
    if 'Slightly more' in name: L = 5
    if 'Much more' in name: L = 6
    if '30 years' in name: T = 30
    if '20 years' in name: T = 20
    if 'More labor' in name: cut = .4
    s = sh.loc[(f'L{L}', cut)]
    d, c, xd, xc = s.d, s.c, s.xd, s.xc
    if 'No labor' in name: d, c, xd, xc = 0, c + d, 0, xc + xd
    return dict(L=L, T=T, d=d, c=c, x=xc)
S = {k: setting(k) for k in EX13}

# step 2: printed inputs only
rows = []
for name, s in S.items():
    for g, v in STUDIES.items():
        disp = 100 * s['d'] / s['T']; non = v * s['c'] * 10 / s['T']; re = -.1 * disp
        rows.append({'scenario': name, 'boost_from': g, 'd': s['d'], 'c': s['c'], 'displacement': disp, 'non_displaced': non, 'reemployment': re,
                     'net': disp + non + re, 'printed': EX13[name][3]})
t = pd.DataFrame(rows).round(4); t.to_csv(f'{out}/last_link.csv', index=False)
print('STEP 2, printed inputs only'); print(t.to_string())
v = t[(t.scenario == 'Baseline') & (t.boost_from == 'median')].net.iloc[0]
print('baseline net', v, 'MATCH' if band(v) else 'MISS')

# step 3: constants fitted to the bars of the other scenarios
FORMS = {'F1': lambda s: s['c'], 'F2': lambda s: s['c'] * s['L'] / 4, 'F3': lambda s: s['x'], 'F4': lambda s: s['x'] * s['L'] / 4}
def model(p, s, f):
    a, b, r = p; disp = a * 100 * s['d'] / s['T']
    return np.array([disp, b * f(s) * 10 / s['T'], -r * disp])
def fit(names, f):
    z = least_squares(lambda p: np.concatenate([model(p, S[n], f) - EX13[n][:3] for n in names]), [.7, 2, .2], method='lm')
    assert z.success
    return z.x, 2 * z.cost
other = [n for n in EX13 if n != 'Baseline']
six = [n for n in other if 'Slower' not in n]
res = []
for label, names in (('eight others', other), ('six others, without 20 and 30 years', six)):
    for k, f in FORMS.items():
        p, sse = fit(names, f); m = model(p, S['Baseline'], f)
        res.append({'fitted_on': label, 'form': k, 'a': p[0], 'b': p[1], 'r': p[2], 'sse': sse, 'rmse': (sse / (3 * len(names)))**.5,
                    'base_disp': m[0], 'base_non': m[1], 'base_re': m[2], 'base_net': m.sum()})
r = pd.DataFrame(res).round(4); r['chosen'] = ''
i = r[r.fitted_on == 'eight others'].sse.idxmin(); r.loc[i, 'chosen'] = 'deciding'
r['match'] = [band(x) for x in r.base_net]
r.to_csv(f'{out}/fit.tsv', sep='\t', index=False)
print('\nSTEP 3, fitted to drawn values (drawn baseline .461, 1.103, -.115, net 1.449)'); print(r.to_string())
k = r.form[i]; p, _ = fit(other, FORMS[k])
q = pd.DataFrame([{'scenario': n, **dict(zip(['disp', 'non', 're'], model(p, S[n], FORMS[k]))), 'net': model(p, S[n], FORMS[k]).sum(),
                   'printed': EX13[n][3]} for n in EX13]).round(3)
q.to_csv(f'{out}/fit_scenarios.csv', index=False); print(q.to_string())
print('DECIDING baseline net', r.base_net[i], 'MATCH' if r.match[i] else 'MISS')
