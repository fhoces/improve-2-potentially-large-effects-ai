"""No scored occupation may fall out in silence: every O*NET occupation with a score reaches a row of the employment file.
Fishing and hunting workers (45-3031) are the one exception, because the employment file has no row for them.
usage: python3 coverage.py <O*NET folder> <national_M2021_dl.xlsx>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import pandas as pd
from exposure import load, occupation, to_oews, DEFAULT
w, wc, det, _ = load(sys.argv[1], sys.argv[2])
s = occupation(w, wc, 4, {**DEFAULT, 'level': 'cap', 'out_min': 4.5})
lost = []
for c in sorted(set(s.index.str[:7])):              # raise one occupation by 1 and see whether any employment row moves
    t = s.copy(); t.loc[t.index.str[:7] == c, 'exposure'] += 1
    if not (to_oews(t, det) - to_oews(s, det)).abs().max() > 0: lost.append(c)
print('scored occupations that reach no employment row:', lost)
assert lost == ['45-3031'], lost
print('coverage: PASSED')
