"""Regenerate the 'error(f)' column of the Fig. 3c block (cells L18:L27 of sheet 'Fig. 3' in
42003_2023_5364_MOESM3_ESM.xlsx, Supplementary Data 1 of Basumatary et al., Commun Biol 2023)
with NumPy only, and compare every cell with the published value.

Recipe (same as MATLAB:  rng('default'); u = rand(60,1); error_f = round(u(51:60), 5)):
    np.random.RandomState(5489).random_sample(60)[50:60], rounded to 5 decimals.

Writes compare.csv; exits non-zero unless every cell equals the published value.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'PMC10582190-scansmlm-etl-calibration.csv', encoding='utf-8')))

u = np.random.RandomState(5489).random_sample(60)   # == MATLAB rng('default'); rand(60,1)
gen = u[50:60]                                       # stream positions 50-59 (0-based)

out, n_ok = [], 0
for r, g in zip(rows, gen):
    pub = float(r['error(f)'])
    g = float(g)
    d = pub - g
    ok = round(g, 5) == pub                          # printed value = generated value rounded to 5 decimals
    n_ok += ok
    out.append({'sheet_row': r['sheet_row'], 'voltage': r['voltage'],
                'error(f)_published': r['error(f)'], 'error(f)_generated': repr(g),
                'error(f)_diff': '0' if d == 0 else f'{d:.2e}'})
with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print(f'first draws: {u[0]:.4f} {u[1]:.4f} (MATLAB rng(\'default\') starts 0.8147 0.9058)')
print(f'largest |published - generated| = {max(abs(float(o["error(f)_published"]) - float(o["error(f)_generated"])) for o in out):.2e} (half a printed step is 5.00e-06)')
print(f'{n_ok} of {len(rows)} error(f) cells reproduced at the printed precision (5 decimals).')
sys.exit(0 if n_ok == len(rows) else 1)
