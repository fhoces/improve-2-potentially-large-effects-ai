"""Step 1. Share of each occupation's work that AI can do, and US shares.
usage: python3 exposure.py <O*NET 27.2 text folder> <national_M2021_dl.xlsx> <out folder>"""
import sys, os
import numpy as np, pandas as pd
from targets import GROUPS, SCEN7, EXPOSED

BODY = ['4.C.2.d.1.c', '4.C.2.d.1.e', '4.C.2.d.1.f', '4.C.2.d.1.h']
OUT = '4.C.2.a.1.c'
# OEWS codes of May 2021 that join several detailed occupations and do not end in 0 (their titles name the parts)
COMBINED = {'21-1018': ['21-1011', '21-1014'], '51-2028': ['51-2022', '51-2023'], '53-1047': ['53-1042', '53-1043', '53-1044', '53-1049']}
DEFAULT = dict(level='cut', essential=0, wt=(1, 1), phys='body', out_min=4.0, body_min=3.0)

def load(onet, oews):
    wa = pd.read_csv(f'{onet}/Work Activities.txt', sep='\t')
    w = wa.pivot_table(index=['O*NET-SOC Code', 'Element Name'], columns='Scale ID', values='Data Value').reset_index()
    w.columns = ['soc', 'act', 'IM', 'LV']
    assert w.act.nunique() == 41 and set(EXPOSED) <= set(w.act)
    wc = pd.read_csv(f'{onet}/Work Context.txt', sep='\t', dtype={'Category': str})
    wc = wc[(wc['Scale ID'] == 'CX') & wc['Element ID'].isin(BODY + [OUT])]
    wc = wc.pivot_table(index='O*NET-SOC Code', columns='Element ID', values='Data Value')
    e = pd.read_excel(oews)
    e.columns = [c.upper() for c in e.columns]
    det = e[e.O_GROUP == 'detailed'][['OCC_CODE', 'OCC_TITLE', 'TOT_EMP']].copy()
    det['TOT_EMP'] = pd.to_numeric(det.TOT_EMP, errors='coerce')
    return w, wc, det, float(e[e.O_GROUP == 'total'].TOT_EMP.iloc[0])

def occupation(w, wc, L, o):
    """exposure by O*NET occupation"""
    x = w[w.IM >= o['essential']].copy()
    p, q = o['wt']
    x['tot'] = x.IM**p * x.LV**q
    ai = x.act.isin(EXPOSED)
    x['num'] = np.where(ai & (x.LV <= L), x.tot, 0) if o['level'] == 'cut' else np.where(ai, x.IM**p * np.minimum(x.LV, L)**q, 0)
    s = x.groupby('soc')[['num', 'tot']].sum()
    s = (s.num / s.tot).rename('raw').to_frame()
    c = wc.reindex(s.index)
    out = c[OUT] >= o['out_min']
    if o['phys'] == 'body':
        ph = (c[BODY] >= o['body_min']).any(axis=1)
    else:
        g = w[w.act == 'Performing General Physical Activities'].set_index('soc').IM.reindex(s.index)
        ph = g >= 4
    s['physical'] = out | ph
    s['exposure'] = np.where(s.physical, 0, s.raw)
    return s

def to_oews(s, det, col='exposure'):
    """simple average by 6-digit code; an OEWS code with no O*NET code takes the average of the O*NET codes it combines"""
    six = s.groupby(s.index.str[:7])[col].mean()
    r = det.OCC_CODE.map(six)
    for i in det.index[r.isna()]:
        c = det.OCC_CODE[i]
        m = six[six.index.isin(COMBINED[c])] if c in COMBINED else six[six.index.str.startswith(c[:6])] if c.endswith('0') else six[:0]
        if len(m) == 0 and c.endswith('00'):
            m = six[six.index.str.startswith(c[:5])]
        if len(m): r[i] = m.mean()
    return r

def split(r, det, cut=.5):
    k = r.notna() & det.TOT_EMP.notna()
    e, x = det.TOT_EMP[k] / det.TOT_EMP[k].sum(), r[k]
    d, c = x >= cut, (x >= .1) & (x < cut)
    return dict(d=e[d].sum(), c=e[c].sum(), u=e[x < .1].sum(), xd=(e * x)[d].sum(), xc=(e * x)[c].sum(), all=(e * x).sum(),
                coverage=det.TOT_EMP[k].sum() / det.TOT_EMP.sum())

def run(data, o):
    w, wc, det, _ = data
    res = {}
    for L in (2, 3, 4, 5, 6):
        s = occupation(w, wc, L, o)
        res[f'L{L}'] = to_oews(s, det)
        if L == 4:
            base = s
            res['robotics'] = to_oews(s, det, 'raw')
    tot = {k: 100 * split(r, det)['all'] for k, r in res.items()}
    k = res['L4'].notna() & det.TOT_EMP.notna()
    g = det[k].assign(x=res['L4'][k]).groupby(det.OCC_CODE.str[:2]).apply(lambda t: 100 * np.average(t.x, weights=t.TOT_EMP), include_groups=False)
    eg = np.mean([abs(g[i] - v) for i, v in GROUPS.items()])
    es = np.mean([abs(tot[i] - v) for i, v in SCEN7.items() if i != 'L4'])
    return dict(res=res, base=base, tot=tot, groups=g, err_groups=eg, err_scen=es)

VARIANTS = [('V1 level capped', dict(level='cap')), ('V2 importance 3 or more', dict(essential=3)), ('V3 weight 2/3, 1/3', dict(wt=(2/3, 1/3))),
            ('V4 physical activity item', dict(phys='gwa')), ('V5 outdoors 4.5', dict(out_min=4.5)), ('V6 body items 3.5', dict(body_min=3.5))]

def main():
    data = load(sys.argv[1], sys.argv[2]); out = sys.argv[3]; os.makedirs(out, exist_ok=True)
    det = data[2]
    print('O*NET occupations with activities', data[0].soc.nunique(), '| OEWS detailed', len(det), 'sum', det.TOT_EMP.sum(), 'total printed by BLS', data[3])
    cur = dict(DEFAULT); best = run(data, cur); rows = []
    def rec(name, r, kept):
        sp = split(r['res']['L4'], det)
        x = r['base'].exposure
        rows.append({'run': name, 'kept': kept, 'err_groups': r['err_groups'], 'err_scenarios': r['err_scen'], **r['tot'],
                     'displaced': 100*sp['d'], 'complemented': 100*sp['c'], 'unaffected': 100*sp['u'], 'coverage': 100*sp['coverage'],
                     'occ_exposed': 100*(x > 0).mean(), 'exposed_25_50': 100*((x >= .25) & (x <= .5)).sum()/(x > 0).sum(),
                     **{f'g{i}': r['groups'][i] for i in GROUPS}})
    rec('default', best, 'start')
    for name, ch in VARIANTS:
        o = {**cur, **ch}; r = run(data, o)
        keep = r['err_groups'] < best['err_groups'] and r['err_scen'] < best['err_scen']
        rec(name, r, 'yes' if keep else 'no')
        if keep: cur, best = o, r
    t = pd.DataFrame(rows).round(2); t.to_csv(f'{out}/variants.tsv', sep='\t', index=False)
    print(t.T.to_string())
    b = best['base'].reset_index(); b.round(5).to_csv(f'{out}/exposure_by_occupation.csv', index=False)
    pd.DataFrame({'group': list(GROUPS), 'printed': list(GROUPS.values()), 'default': [rows[0][f'g{i}'] for i in GROUPS],
                  'kept': [best['groups'][i] for i in GROUPS]}).round(2).to_csv(f'{out}/exposure_by_group.csv', index=False)
    sc = []
    for name, o, rr in (('default', DEFAULT, run(data, DEFAULT)), ('kept', cur, best)):
        for k, r in rr['res'].items():
            for cut in (.5, .4):
                sc.append({'choices': name, 'scenario': k, 'cut': cut, **split(r, det, cut)})
    pd.DataFrame(sc).round(6).to_csv(f'{out}/shares.csv', index=False)
    print('kept choices:', cur)

if __name__ == '__main__':
    main()
