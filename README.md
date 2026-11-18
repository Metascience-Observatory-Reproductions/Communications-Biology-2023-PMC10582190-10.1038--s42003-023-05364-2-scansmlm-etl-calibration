# Reproducing data in "Scanning single molecule localization microscopy (scanSMLM) for super-resolution volume imaging" with a random number generator

**Summary**

- Ten cells reproduce exactly: the `error(f)` column of the Fig. 3c block (cells L18:L27 of sheet "Fig. 3" in the paper's Supplementary Data 1) equals draws 51-60 of MATLAB's default random stream (Mersenne Twister, seed 5489), rounded to 5 decimals. All 10 of 10 cells match.
- Recipe: `rng('default'); u = rand(60,1); error_f = round(u(51:60), 5)`. The same numbers come from `np.random.RandomState(5489).random_sample(60)[50:60]`.
- The paper presents the sheet as source data for its calibration figure ("Source data can be found in Supplementary Data 1"). It does not say that any value was simulated or randomly generated.
- The `error(f)` values do not follow from the neighbouring `error(p)` column through the lens relation `focal(f) = 1000 / power(p)`, which the sheet obeys to 5 decimals.
- Caution: this is a short block (10 values). No other column of the Fig. 3 sheet reproduces.

## Paper

Jigmi Basumatary, Neptune Baro, Prakash Joshi, Partha Pratim Mondal. "Scanning single molecule localization microscopy (scanSMLM) for super-resolution volume imaging". *Communications Biology* 6, article 1050 (2023). DOI: [10.1038/s42003-023-05364-2](https://doi.org/10.1038/s42003-023-05364-2). Europe PMC: [PMC10582190](https://europepmc.org/article/PMC/PMC10582190).

## Dataset

The values are in `42003_2023_5364_MOESM3_ESM.xlsx` (Supplementary Data 1), sheet "Fig. 3", panel "Fig.3c": columns `current`, `power(p)`, `error(p)`, `voltage`, `focal(f)` and `error(f)` (rows 18-27, ten electrically tunable lens (ETL) settings from 200 to 218 mA and 0.5 to 5 V). The paper describes the figure this way.

- Results, "Optimization of scanSMLM System": "The characteristics of ETL lens at varying voltage or current is shown in Fig. 3c."
- Fig. 3 caption: "c The corresponding plot relating power/focal length (with an offset of 150 mm), and current/voltage."
- Data availability: "The data that support the findings of this study are available from the corresponding author upon request. Source data can be found in Supplementary Data 1."
- Methods, "Data acquisition and image processing": "Single-molecule reconstruction of the single molecules is done using modified Einzel code on Matlab2021b."

Nothing in the Results, Methods, captions or data availability statement mentions simulation, random numbers or a seed, or says what `error(f)` is or how it was obtained. The whole sheet is transcribed in `fig3_sheet_cells.csv`; the Fig. 3c block is in `PMC10582190-scansmlm-etl-calibration.csv`.

## Finding

```matlab
rng('default');            % Mersenne Twister, seed 5489
u = rand(60, 1);
error_f = round(u(51:60), 5);   % cells L18:L27, printed to 5 decimals
```

- Range and distribution: uniform on [0, 1), no scaling or offset (map `0 + 1 * u`). The published values lie between 0.119 and 0.95974.
- Stream positions: draws 51-60 (0-based positions 50-59). The first 50 draws are not matched by any column of the sheet.
- The printed values are the generated draws rounded to 5 decimals: the largest difference is 4.92e-06, under half a printed step (5e-06). Three cells show fewer decimals (0.6797, 0.6551, 0.119) because the 5th decimal is zero.
- No derived columns: nothing else in the block is computed from `error(f)`.
- The paper does not say these values were simulated.

Run `python replay.py` (NumPy only). It prints, as its last line, `10 of 10 error(f) cells reproduced at the printed precision (5 decimals).` and writes `compare.csv`. `octave --no-gui --quiet replay.m` prints `10 of 10 error(f) cells reproduced in MATLAB/Octave.`

## Published vs generated values

| sheet cell | voltage (V) | `error(f)` published | generated, rounded to 5 decimals | generated, unrounded | published − generated |
|---|---|---|---|---|---|
| L18 | 0.5 | 0.27603 | 0.27603 | 0.27602507699857837 | 4.92e-06 |
| L19 | 1 | 0.6797 | 0.67970 | 0.6797026768536748 | -2.68e-06 |
| L20 | 1.5 | 0.6551 | 0.65510 | 0.6550980039738407 | 2.00e-06 |
| L21 | 2 | 0.16261 | 0.16261 | 0.16261173519463057 | -1.74e-06 |
| L22 | 2.5 | 0.119 | 0.11900 | 0.11899768155837664 | 2.32e-06 |
| L23 | 3 | 0.49836 | 0.49836 | 0.49836405198214295 | -4.05e-06 |
| L24 | 3.5 | 0.95974 | 0.95974 | 0.9597439585160811 | -3.96e-06 |
| L25 | 4 | 0.34039 | 0.34039 | 0.3403857266661332 | 4.27e-06 |
| L26 | 4.5 | 0.58527 | 0.58527 | 0.5852677509797773 | 2.25e-06 |
| L27 | 5 | 0.22381 | 0.22381 | 0.22381193949113698 | -1.94e-06 |

## Supporting observations (`python checks.py`)

1. The rest of the block is internally consistent: `focal(f)` equals 1000 / `power(p)` (largest deviation 3.7e-06, the printed precision), with current steps of 2 mA and voltage steps of 0.5 V.
2. `error(f)` is not the error of `focal(f)` propagated from `error(p)`. That would be `focal(f)^2 * error(p) / 1000`. The ratio of the published `error(f)` to this value ranges from 0.26 to 1.14, and `error(f)` is uncorrelated with `focal(f)` (-0.01). The correlation with `error(p)` is 0.49 on ten points. The paper does not say how `error(f)` was obtained, so this shows only that it is not that propagation.
3. Shape: `error(f)` changes direction 5 times in 8 steps, between 0.119 and 0.95974. The other error columns of the sheet are smoother: `error` in Fig. 3d changes direction 2 of 8 times and `error(Δδ)` in Fig. 3e 3 of 48 times. `error(p)` in the same block (6 of 8) and `error(f)` of Fig. 3b (25 of 38) are as jagged, so this is weak evidence on its own.
4. Chance: if each of ten values were an independent uniform draw printed to 5 decimals, the probability of matching ten given values is 1e-50. The screen searched about 4.2e+08 stream windows (26489 streams x 16000 positions, `screen/screen_run_meta.json`), so about 4e-42 chance matches would be expected. This assumes the values are uniform on [0, 1).
5. No other Fig. 3 column fits seed 5489. `checks.py` fits every other numeric column of the sheet to the first 30,000 uniform and normal draws, allowing any offset and an affine map: the best fits leave residuals of 0.15 to 0.50 of the column range, against 0 for the matched column. `screen/out/` holds `rngdetect screen --gpu --deep` output for nine other Fig. 3 columns across every indexed generator and seed: no hits.

## Not explained

- The first 50 draws of the stream (positions 0-49) and anything after position 59: no column of the sheet matches them.
- What `error(f)` is. The paper gives no definition, and it is not the propagation of `error(p)` (observation 2).
- The `error(f)` column of Fig. 3b (C3:C42, range 0.00685 to 2.94428) shares the name but does not reproduce, and neither do the sheet's other columns (observation 5).
- In the PDF (page 6), the `power(dpt)` curve of Fig. 3c shows error bars and the focal-length curve does not show any. This is a visual reading only: 0.1 to 0.96 mm on an axis of 200 to 225 mm would be small, and it was not measured. The paper does not say whether the `error(f)` values are plotted.
- Possible neutral explanations: placeholder values in a spreadsheet template, error terms produced by a script during figure preparation, or an undisclosed process that used MATLAB's default stream.

## Open checks

- The measurements behind the Fig. 3c calibration are "available from the corresponding author upon request"; they were not seen.
- The paper cites code at `https://github.com/jigmibasumatary/scanSMLM.git` ("The entire code and related details can be found in GITHUB", Methods, "Algorithm and coding for ETL"). It was not examined.
- A bioRxiv preprint of the work (doi 10.1101/2022.04.01.486682) exists. It could not be fetched here, so its version of Fig. 3c, if it has one, was not compared. No thesis was found.
- The block holds only 10 values. A person should decide how much weight a 10-value match deserves.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## Technical notes

- MATLAB's `rand` and NumPy's `RandomState.random_sample` both return a 53-bit double built from two consecutive 32-bit Mersenne Twister outputs, so 60 draws use 120 words and positions 0-49 use the first 100.
- Octave has no `rng('default')`. `replay.m` loads `mt19937_seed5489_state.txt` (624 words from `RandomState(5489)`, then `1`) instead.
- `compare.csv` holds the exact generator output (`repr(float)`) before rounding.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 42003_2023_5364_MOESM3_ESM.xlsx [Fig. 3], column 'error(f)' | `np.random.seed(5489)`, then `0 + 1 * np.random.random_sample(60)` | `rng('default')`, then `0 + 1 * rand(60, 1)` | 50–59 | 10 of 10 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `PMC10582190-scansmlm-etl-calibration.csv` | the Fig. 3c block as published (rows 18-27 of sheet "Fig. 3") |
| `fig3_sheet_cells.csv` | every non-empty cell of sheet "Fig. 3" |
| `replay.py` | NumPy replay, writes `compare.csv`, exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe for MATLAB and GNU Octave |
| `checks.py` | the supporting observations |
| `compare.csv` | published, generated and difference for each cell |
| `screen/` | the screen's run record and the `rngdetect screen` output for the other Fig. 3 columns |
| `requirements.txt`, `.gitignore` | dependencies; `sources/` (the downloaded workbook) is not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "Financial funding from parent institute (Indian Institute of Science) is highly acknowledged."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
