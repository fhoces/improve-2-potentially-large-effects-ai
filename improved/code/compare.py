"""Results beside the printed numbers. usage: python3 compare.py <O*NET folder> <national_M2021_dl.xlsx> <out>"""
import sys
import numpy as np, pandas as pd
from exposure import load, occupation, to_oews, split, DEFAULT
from targets import GROUPS, SCEN7, SPLIT
onet, oews, out = sys.argv[1:4]
v = pd.read_csv(f'{out}/variants.tsv', sep='\t'); kept = v[v.kept.isin(['start', 'yes'])].iloc[-1]
rows = [('occupations exposed, percent (page 6: two-thirds)', 66.7, kept.occ_exposed),
        ('exposed occupations at 25 to 50 percent (page 6: most)', None, kept.exposed_25_50)]
rows += [(f'Exhibit 7, {k}', p, kept[k]) for k, p in SCEN7.items()]
rows += [(f'{k}, percent of employment (page 9)', p, kept[k]) for k, p in SPLIT.items()]
rows += [(f'Exhibit 5, group {g}', p, kept[f'g{g}']) for g, p in GROUPS.items()]
t = pd.DataFrame(rows, columns=['check', 'printed', 'ours']); t['diff'] = t.ours - t.printed
t['within_4_percent'] = (t['diff'].abs() <= .04 * t.printed.abs()).where(t.printed.notna())
t['same_when_rounded'] = (t.ours.round() == t.printed).where(t.printed.notna())
t.round(2).to_csv(f'{out}/checks.tsv', sep='\t', index=False); print(t.round(2).to_string())
g = t[t.check.str.startswith('Exhibit 5')]
print('groups within 4 percent', int(g.within_4_percent.sum()), '| within 3 points', int((g['diff'].abs() <= 3).sum()), 'of', len(g),
      '| mean absolute error', round(g['diff'].abs().mean(), 2), '| correlation', round(np.corrcoef(g.ours, g.printed)[0, 1], 3))
data = load(onet, oews); det = data[2]
r = to_oews(occupation(data[0], data[1], 4, {**DEFAULT, 'level': 'cap', 'out_min': 4.5}), det)
res = []
for k in ['37', '49', '47', '51', '53', '35', '39', '31', 'all', '27', '29', '45', '33', '43', '19', '11', '17', '41', '23', '21', '13', '25', '15']:
    m = det.OCC_CODE.str[:2] == k if k != 'all' else det.OCC_CODE.notna()
    s = split(r[m], det[m]); res.append([k, *[round(100 * s[q], 1) for q in 'ucd']])
q = pd.DataFrame(res, columns=['group', 'unaffected', 'complemented', 'displaced'])
q.to_csv(f'{out}/exhibit8_groups.csv', index=False); print(q.to_string())
