"""Consistency checks on the 'Fig. 3' sheet of 42003_2023_5364_MOESM3_ESM.xlsx (Supplementary
Data 1 of PMC10582190). Reads only the transcriptions in this repository (fig3_sheet_cells.csv:
every non-empty cell of the sheet; PMC10582190-scansmlm-etl-calibration.csv: the Fig. 3c block).
NumPy only.
"""
import csv
import math
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

HERE = Path(__file__).resolve().parent
cells = {}
for r in csv.DictReader(open(HERE / 'fig3_sheet_cells.csv', encoding='utf-8')):
    try:
        cells[r['cell']] = float(r['value'])
    except ValueError:
        cells[r['cell']] = r['value']


def col(letter, a, b):
    return np.array([cells[f'{letter}{i}'] for i in range(a, b + 1)], float)


cur, p, ep, volt, f, ef = (col(L, 18, 27) for L in 'GHIJKL')
print('Fig. 3c block, rows 18-27: current, power(p), error(p), voltage, focal(f), error(f)\n')

print('1. focal(f) is 1000 / power(p)')
dev = np.abs(f - 1000 / p)
print(f'   largest |focal(f) - 1000/power(p)| = {dev.max():.1e} (focal(f) is printed to 5 decimals)')
print(f'   current steps {sorted(set(np.diff(cur)))} mA, voltage steps {sorted(set(np.diff(volt)))} V\n')

print('2. error(f) against error propagated from error(p)')
prop = f ** 2 * ep / 1000          # |d(1000/p)| = 1000/p^2 * dp = f^2 * dp / 1000
ratio = ef / prop
print('   propagated f^2*error(p)/1000:', ' '.join(f'{x:.3f}' for x in prop))
print('   error(f):                    ', ' '.join(f'{x:.3f}' for x in ef))
print(f'   ratio error(f) / propagated: min {ratio.min():.2f}, max {ratio.max():.2f}')
print(f'   correlation of error(f) with error(p): {np.corrcoef(ef, ep)[0, 1]:.2f}; with focal(f): {np.corrcoef(ef, f)[0, 1]:.2f}\n')

print('3. shape of the error(f) column (Fig. 3c) against the other error columns of the sheet')


def updown(v):
    s = np.sign(np.diff(v))
    return int((s[1:] != s[:-1]).sum()), len(s) - 1


for name, v in (('error(f), Fig. 3c  L18:L27', ef), ('error(p), Fig. 3c  I18:I27', ep),
                ('error, Fig. 3d      H3:H12 ', col('H', 3, 12)), ('error(f), Fig. 3b  C3:C42 ', col('C', 3, 42)),
                ('error(Δδ), Fig. 3e  Q3:Q52 ', col('Q', 3, 52))):
    ch, n = updown(v)
    print(f'   {name}: min {v.min():.5f}  max {v.max():.5f}  mean {v.mean():.3f}  direction changes {ch} of {n}')
print()

print('4. printed precision of error(f), and size of the chance coincidence')
txt = [r['error(f)'] for r in csv.DictReader(open(HERE / 'PMC10582190-scansmlm-etl-calibration.csv', encoding='utf-8'))]
print('   decimals as stored:', [len(t.split('.')[1]) for t in txt],
      '(0.6797, 0.6551, 0.119 are 0.67970, 0.65510, 0.11900 with the trailing zeros dropped)')
# a value that is the printed 5-decimal rounding of a uniform draw: probability 1e-5 per value
per_window = 1e-5 ** len(txt)
n_windows = 26489 * 16000          # streams x positions indexed by the screen (the screen's run record)
print(f'   chance that ten given uniform draws round to these ten values (assumes each value is a uniform [0,1) draw '
      f'printed to 5 decimals): {per_window:.0e}')
print(f'   windows the screen searched (26489 streams x 16000 positions): {n_windows:.1e}; expected chance matches ~ {per_window * n_windows:.0e}\n')

print("5. do any other columns of the Fig. 3 sheet follow the same stream? (best affine fit, seed 5489, legacy NumPy / MATLAB stream)")
rs = np.random.RandomState(5489)
U = rs.random_sample(30000)
rs = np.random.RandomState(5489)
N = rs.standard_normal(30000)
cols = {'B3:B42 f (3b)': col('B', 3, 42), 'C3:C42 error(f) (3b)': col('C', 3, 42), 'G3:G12 correlation (3d)': col('G', 3, 12),
        'H3:H12 error (3d)': col('H', 3, 12), 'P3:P52 Δδ (3e)': col('P', 3, 52), 'Q3:Q52 error(Δδ) (3e)': col('Q', 3, 52),
        'H18:H27 power(p) (3c)': p, 'I18:I27 error(p) (3c)': ep, 'K18:K27 focal(f) (3c)': f,
        'L18:L27 error(f) (3c), control': ef}
print('   column                          uniform: offset, worst residual/range   normal: offset, worst residual/range')
for name, v in cols.items():
    line = f'   {name:32s}'
    for S in (U, N):
        W = sliding_window_view(S, len(v))
        W = W - W.mean(1, keepdims=True)
        vv = v - v.mean()
        b = (W @ vv) / (W * W).sum(1)
        res = np.abs(vv[None, :] - b[:, None] * W).max(1) / np.ptp(v)
        i = int(res.argmin())
        line += f'  {i:6d}, {res[i]:.5f}      '
    print(line)
print('   (a residual of about 1e-5 or less means every printed digit is reproduced; the other columns stay above 0.01)')
