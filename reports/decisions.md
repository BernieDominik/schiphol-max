# Decisions log

Every variant tried and its score, including the losers (PRD working rule: picking the best of many variants on
one test year flatters the winner). Design choices are judged on the **tuning year** (1 Oct 2024 – 30 Sep 2025);
the **test year** (1 Oct 2025 – 30 Sep 2026) is reported, not tuned on.

## 2026-10-07 — build choices made before any scoring

| Topic | Choice | Why |
| --- | --- | --- |
| Time zones | All requests in UTC; Amsterdam days built with `zoneinfo` | Open-Meteo applies one offset to a whole requested range, so asking for Europe/Amsterdam shifts winter days by an hour |
| Target history | Airport reports from 2012 | IEM rows before ~2012 are rebuilt hourly values in tenths, not genuine half-hourly reports |
| Report types | IEM types 3 and 4 | IEM labels Schiphol's :25 reports "specials"; requesting routine only drops half the data |
| Availability | Publish times from Open-Meteo's open-data bucket (Jul 2026 on); otherwise run start + 95th-percentile measured delay + 10 min | Honest, conservative, and identical live and in backtest |
| Day-ahead archive | Hour by hour, the smallest "days before" whose run was out at the issue time; the assumed source run is the newest scheduled one, never older than the truth | Removes the archive's hidden look-ahead |
| Coverage | A model counts only if one run covers the whole target day (day-ahead) or the rest of it (same-day) | Never a part-day maximum |
| D1 fit | Ridge on target − raw; seasonal pair from 365 days of history | Shrinks toward slope 1 (protects hot days); a season pair is not identifiable from less than a year |
| Spread | Root-mean-square of out-of-sample blend errors (about zero), last 365 days, ≥ 60 per season, else pooled, else the anchor model | Includes leftover bias, so it errs wide rather than narrow |
| Running bias, weights | Recomputed from all outcomes in target-day order at each use | A late or out-of-order target cannot change results |
| `probabilities` | Every degree within 8 °C, 4 decimals, largest-remainder rounding to sum exactly 1 | Resolves the PRD's "sums to 1" vs "lists ≥ 0.005" |
| Standard forecast | Mean in tenths, rounded half up | Python rounds half to even |
| E3 | MLpol written in NumPy | opera is R-only and archived on CRAN; its Python port has no licence |
| Evening run time | 21:00 kept | Measured 95th-percentile publish delay of the European 9 km model: 7.3 h (00 UTC run), 6.7 h (06), 8.0 h (12), 6.8 h (18). With the 10-minute margin the 12 UTC run is usable from 20:08 UTC, i.e. 21:08 in winter and 22:08 in summer. At 21:00 the evening run therefore uses the 06 UTC run. Moving it to about 21:15 in winter and 22:15 in summer would catch the newer run (PRD open question 4; the product owner decides, as it depends on when the forecast is needed). |

## 2026-10-07 — test-year numbers seen once during development

While debugging the first trial replay (incomplete data: exact runs only up to April 2026), I printed metrics for
October 2025 – April 2026, which is part of the test year. The numbers: evening lead 1 MAE 0.66 °C, hit rate 50%,
90% coverage 95%, calibration bands off by up to 5.8 pp. No setting was changed because of them; every later
choice was judged on the tuning year only.

## 2026-10-07 — refinements (M9), each alone against the base version, tuning year

Base version: normal distribution, inverse-MAE blend, spread per season. Each variant is a full walk-forward replay
from January 2024 (`data/backtests/<variant>`). Differences are variant minus base on the same days; 95% intervals
from 1,000 resamples of whole weeks. Rule (PRD): keep only if the interval excludes zero.

| Variant | Requirement | Evening lead 1: MAE diff [95% CI] | Evening lead 1: log-score diff [95% CI] | Noon log-score diff | Worst calibration gap, evening lead 1 (bands n ≥ 100) | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| Student-t, fitted tail weight (df 4–7) | F5 | 0.000 | −0.0085 [−0.024, +0.008] | +0.006 [−0.008, +0.020] | 6.8 pp in the 40–50% band, n 190 (base: 6.9 pp in the 30–40% band) | **drop** (interval includes zero) |
| Spread scaled by model disagreement | F6 | 0.000 | −0.0062 [−0.026, +0.015] | 0.000 | 6.5 pp | **drop** |
| MLpol online aggregation (opera's default, in NumPy) | E3 | −0.013 [−0.035, +0.010] | −0.012 [−0.042, +0.017] | 0.000 | 7.3 pp | **drop** |

Base version on the tuning year, evening lead 1:
- Accuracy: MAE 0.751 °C, hit rate 45.8%, log score 1.426.
- Spread: 90% coverage 92.6%.
- Calibration: the top degree is stated at 36.9% on average but comes true 45.8% of the time.
- Error shape: peaked with heavy tails (excess kurtosis 1.18); 46% of errors lie within ±0.5 °C, where a normal curve expects 38.5%.

Student-t (F5) fixes most of the shape: its bands for 0–40% come within 3 pp. But its log-score gain is not
significant, so the PRD rule drops it. If criterion 6 fails on the test year, F5 is the first remedy to put to the
product owner, because it targets exactly this shape. The spread also lags model additions: each season's spread
comes from the same season a year earlier, when fewer models were in the blend. Errors were smaller than stated in
summer and autumn 2025, and larger in January 2025.

## 2026-10-07 — after scoring the test year: spread variants, tuning year only

The first official scoring of the test year failed criteria 6 and 7 (details in `reports/checks/M6.md`). The
probabilities were too cautious: the 30–40% band came true 42.7% of the time, and 90% intervals covered 94.8%. The
tuning year had already shown the same pattern (above). So I tried one family of fixes, still judged on the tuning
year only, and changed nothing that was chosen on the test year.

| Variant | Evening lead 1: log-score diff [95% CI] | Early / noon / afternoon log-score diff | 90% coverage, evening lead 1 (seasons) | Worst calibration gap, evening lead 1 | Same-day worst gap | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| Base (as specified: spread per season, 365 days) | — | — | 92.6% (DJF 90.0, MAM 89.1, JJA 97.8, SON 93.4) | 6.9 pp | 3.6 pp | **kept** |
| F5 Student-t, tail weight per run | −0.0085 [−0.024, +0.008] | −0.007 / −0.001 / 0.000 | 91.2% (JJA 96.7) | 6.8 pp | 2.4 pp | drop |
| F1 variant: spread level from the last 120 days, seasonal shape from two years | −0.0060 [−0.015, +0.002] | +0.004 / +0.001 / 0.000 | 92.9% (JJA 97.8) | 5.1 pp | 4.0 pp | drop |
| F1 variant + F5 | −0.0149 [−0.031, +0.002] | −0.006 / −0.001 / −0.002 | 91.2% (JJA 95.7) | 8.9 pp | 2.8 pp | drop |

No variant's interval excludes zero, so the simpler base version stays (PRD rule). One year cannot separate these.
With 100–450 listed probabilities per band, the binomial noise in a band is about 2–3 pp, so the 5 pp bar sits at
about two standard errors.

What to do next is the product owner's call. My recommendation is to let the live soak decide. By then
HARMONIE and ICON-D2 are in the blend (they reach 180 days of honest history in October 2026), and live errors give
the spread a fresh, independent sample. If the soak shows the same caution, adopt F1 variant + F5, which had the
best tuning-year log score.

## 2026-10-07 — hands-off operation (product owner: "do all next steps")

| Topic | Decision | Why |
| --- | --- | --- |
| Target from 8 Oct 2026 | The highest half-hourly airport report of the Amsterdam day, settled automatically. Hand-entered WU values are optional checks. | Nobody will type the WU value daily. WU's terms forbid automated reading. The Polymarket resolutions that settle on the same page are not reachable from the Netherlands, and I will not route around a geo-block. The rebuilt series is already the stand-in for all training history. |
| Criterion 1 | Stays open | It needs a person to read 60 WU pages (`reports/wu_check_sheet.csv`, about 30 minutes). Until then the system forecasts the airport-report maximum, which the WU page is believed to be built from (unconfirmed). |
| Live availability | From go-live (7 Oct 2026, 18:30 UTC), a value counts as available no earlier than 30 minutes before we first stored it | A value that reached us late (failed fetch, archive lag) must not appear in a re-run of a forecast made without it. The 30 minutes cover the hourly job starting after the slot. The target is frozen at the moment it is settled. |
| Method settings | Blend method, distribution and spread option are stored in every parameter set | A later change applies from the next refit, and re-runs always use the settings that were in force |
| Milestones | Advance automatically: 7 good days, then same-day runs; 60 good days, then criterion 10 and the final report | No sign-offs |
| Calibration (pre-registered, before any live data) | At the end of the soak, replay the soak period with each refinement (F5, F1 variant, both, E3, F6). Adopt the one with the best log score on the day-ahead forecast only if its 95% interval (whole-week bootstrap) excludes zero; otherwise change nothing. | The PRD's own rule, applied to fresh data that no design choice has seen |
| Healthchecks.io | Not set up | It needs an account in your name; GitHub already emails you when a run fails |
| Evening run time, model list | Unchanged: 21:00, all eight models | My recommendations, taken as decided |
| Repository visibility (7 Oct, 23:00 UTC) | Public | GitHub ran no timed schedules for this repository while it was private on a free account (none in 5 hours, even after re-registering); runs started by hand always worked. Making it public was the product owner's choice: free, and GitHub runs schedules there. The history was scanned first: no keys, passwords or work email. |
| Hourly trigger (10 Oct) | cron-job.org calls GitHub's "run workflow" API every hour at :02 with a fine-grained token (Actions read/write, this repository only); GitHub's own :17/:47 schedule stays as a backup | Deep dive, 8 Oct: GitHub's scheduler created 0 of 8 runs of a bare 5-minute probe and 1 of about 40 hourly slots, while manual runs started in seconds. This matches a GitHub-side fault reported since 26 Aug 2026 (community discussions 206019, 208916) and not acknowledged by GitHub. A first test from cron-job.org returned 204 and the run succeeded. Upkeep: renew the token before it expires (cron-job.org emails on failure). GitHub marks API version 2022-11-28 deprecated, with sunset 10 Mar 2028, so update the header before then. |
| Completeness fix (26 Oct) | A model run counts as "never fetched" (our gap, which breaks the soak) only once Open-Meteo has listed it, or a later run, as that model's newest. Before that it is a source-side warning. 21 Oct re-checked: clean. | The 21 Oct report flagged GFS 18 UTC as our gap at 07:00 on 22 Oct, before Open-Meteo had listed it; Open-Meteo then never archived that run ("not available", 400). A source gap had reset the soak count from 4 to 0. |
| Later evening run (28 Oct, product owner approved) | From the day after the soak ends, the evening run is issued at 20:45 UTC (21:45 in winter, 22:45 in summer) instead of 21:00 Amsterdam time. Set automatically by `milestones.finish_soak`. | It then uses the European model's 12 UTC run instead of its 06 UTC run. Full replay (`data/backtests/evening_2045z`), evening lead 1, tuning year: log score −0.017 [−0.032, −0.003], MAE 0.751 → 0.736 °C, hit rate 45.8% → 44.1%. Test year: log score −0.003 [−0.012, +0.006], MAE 0.696 → 0.694, hit rate 45.2% → 43.3%; lead 3: log score −0.029 [−0.046, −0.013]. A small, consistent gain in error and probabilities; no gain in hit rate (the change in hit rate is within noise, about ±2.5 pp). 20:45 UTC sits just before the :02 hourly trigger, so the run is never late. Not switched on during the soak, so the soak measures one fixed version. |
| ICON gap (9 Dec) | Every scheduled run older than 6 h is now asked for directly, whatever the bucket's latest.json says. The completeness check counts a run never asked for as our gap once it is 6 h before the day's end or older. The missing ICON-D2 and ICON-EU runs (30 Nov – 9 Dec, 137 runs) were fetched on 9 Dec. | Open-Meteo's latest.json for the DWD models stopped updating on 30 Nov 15 UTC while the Single Runs archive kept every run. The collector only fetched up to latest.json, so it stored no ICON runs for 9 days, and the 26 Oct rule called the gap "not yet published by the source". From 1 Dec, forecasts ran on 6 of 8 models (ICON dropped as stale). The fetched runs count as available only from when they were stored, so issued forecasts and their re-runs do not change. |
| Soak after the ICON gap (9 Dec, product owner) | Keep counting; the soak still ends about 16 Dec. M10.md lists the 9 days as an exception. | Under the rules, 30 Nov – 8 Dec were days with a gap we caused, which would restart the count. The product owner chose to accept them, so the criterion-10 pass is qualified. |

## 2026-12-17 — end of the live soak (automatic)

no refinement beat the live forecasts with an interval excluding zero; nothing changed (details: reports/soak_variants.json). Evening run moves to 20:45 UTC from 2026-12-17.

## 2026-12-17 — improvements after the soak: plan, written before any result was seen

**Finding first.** The same-day nudge asked for in Task A is already live: G2/G3 (`sameday.py`) measures the gap between
the last three hours of airport reports and each model's corrected hourly forecast, and moves mu by a fitted intercept
plus a fitted fraction of that gap, per run. Fitted fractions on 13 Dec 2026: 06:00 0.08, 09:00 0.18, 12:00 0.48,
15:00 0.27. So Task A tests *better versions* of it, against the version in force.

Variants (each a full walk-forward replay from January 2024, off by default in `config.yaml`):
- A, runs early/morning/noon, all ridge-shrunk: `a1_ridge` (same gap, shrunk), `a2_rel` (gap relative to its own
  30-day average at that hour), `a3_trend` (gap + whether it is growing), `a4_season` (gap carry-over varies through
  the year), `a5_all` (all inputs).
- B: `b1_w30` (30-day memory instead of 60), `b2_w14` (14 days), `b3_p2` (weights 1/MAE²), `b4_p4` (1/MAE⁴),
  `b5_w30_p2`, `b6_drop` (gfs and harmonie_nl out), `b7_drop_p2`.

Decision rule: tuning year, log score, 95% whole-week bootstrap interval against the official chain. A: judged per run;
adopted for a run only if that run's interval excludes zero. B: judged on evening lead 1 (as all earlier decisions);
leads 2 and 3 must not be significantly worse. Test year and the live soak days are reported, not used to choose.
Known limit: before April 2026 the same-day runs have one model only (IFS), against up to eight live.

### Results

Log-score difference, variant minus the official chain (negative = better), 95% interval; bold = excludes zero.
Soak = the 59 live days 18 Oct – 15 Dec 2026.

| Variant | Run, lead | Tuning year | Hit rate, tuning | Test year | Hit rate, test | Soak | Hit rate, soak |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `a1_ridge` | early 0 | -0.0001 [-0.0006, +0.0006] | 44.1% → 44.1% | -0.0000 [-0.0002, +0.0002] | 46.0% → 46.0% | -0.0003 [-0.0012, +0.0001] | 47.5% → 47.5% |
| `a1_ridge` | morning 0 | -0.0007 [-0.0020, +0.0008] | 44.9% → 44.7% | +0.0001 [-0.0002, +0.0003] | 43.3% → 43.3% | -0.0009 [-0.0028, +0.0001] | 49.2% → 49.2% |
| `a1_ridge` | noon 0 | +0.0019 [-0.0005, +0.0047] | 50.4% → 50.4% | -0.0002 [-0.0010, +0.0006] | 49.9% → 49.9% | -0.0041 [-0.0138, +0.0006] | 55.9% → 55.9% |
| `a2_rel` | early 0 | -0.0001 [-0.0018, +0.0014] | 44.1% → 44.7% | +0.0002 [-0.0023, +0.0030] | 46.0% → 46.0% | **+0.0139 [+0.0075, +0.0212]** | 47.5% → 47.5% |
| `a2_rel` | morning 0 | +0.0028 [-0.0044, +0.0098] | 44.9% → 45.5% | **+0.0050 [+0.0005, +0.0103]** | 43.3% → 43.3% | **+0.0440 [+0.0298, +0.0606]** | 49.2% → 45.8% |
| `a2_rel` | noon 0 | +0.0076 [-0.0078, +0.0258] | 50.4% → 51.5% | +0.0139 [-0.0000, +0.0293] | 49.9% → 50.1% | +0.0117 [-0.0052, +0.0253] | 55.9% → 49.2% |
| `a3_trend` | early 0 | **+0.0027 [+0.0001, +0.0053]** | 44.1% → 44.1% | **+0.0015 [+0.0002, +0.0031]** | 46.0% → 45.8% | -0.0000 [-0.0022, +0.0029] | 47.5% → 47.5% |
| `a3_trend` | morning 0 | -0.0151 [-0.0342, +0.0049] | 44.9% → 45.2% | -0.0118 [-0.0253, +0.0029] | 43.3% → 45.2% | -0.0092 [-0.0252, +0.0078] | 49.2% → 54.2% |
| `a3_trend` | noon 0 | **-0.0146 [-0.0293, -0.0010]** | 50.4% → 50.7% | -0.0092 [-0.0281, +0.0066] | 49.9% → 49.0% | +0.0165 [-0.0191, +0.0463] | 55.9% → 57.6% |
| `a4_season` | early 0 | +0.0092 [-0.0104, +0.0289] | 44.1% → 42.2% | +0.0042 [-0.0030, +0.0118] | 46.0% → 46.6% | **+0.0088 [+0.0021, +0.0155]** | 47.5% → 47.5% |
| `a4_season` | morning 0 | +0.0145 [-0.0012, +0.0335] | 44.9% → 43.8% | -0.0012 [-0.0119, +0.0114] | 43.3% → 45.2% | +0.0043 [-0.0040, +0.0111] | 49.2% → 52.5% |
| `a4_season` | noon 0 | +0.0075 [-0.0101, +0.0260] | 50.4% → 50.1% | **+0.0131 [+0.0065, +0.0213]** | 49.9% → 49.6% | +0.0013 [-0.0068, +0.0070] | 55.9% → 55.9% |
| `a5_all` | early 0 | +0.0123 [-0.0074, +0.0331] | 44.1% → 43.0% | **+0.0081 [+0.0001, +0.0162]** | 46.0% → 44.7% | -0.0029 [-0.0121, +0.0073] | 47.5% → 49.2% |
| `a5_all` | morning 0 | -0.0003 [-0.0272, +0.0291] | 44.9% → 43.0% | **-0.0164 [-0.0290, -0.0037]** | 43.3% → 47.4% | **-0.0494 [-0.0825, -0.0198]** | 49.2% → 55.9% |
| `a5_all` | noon 0 | -0.0131 [-0.0348, +0.0091] | 50.4% → 49.3% | +0.0063 [-0.0123, +0.0238] | 49.9% → 49.3% | +0.0219 [-0.0097, +0.0505] | 55.9% → 57.6% |
| `b1_w30` | evening 1 | -0.0016 [-0.0050, +0.0015] | 45.8% → 46.8% | -0.0003 [-0.0049, +0.0033] | 45.2% → 44.7% | +0.0011 [-0.0055, +0.0070] | 61.0% → 59.3% |
| `b1_w30` | evening 2 | -0.0013 [-0.0073, +0.0047] | 36.2% → 35.6% | +0.0001 [-0.0030, +0.0026] | 40.8% → 41.1% | +0.0026 [-0.0017, +0.0067] | 50.8% → 50.8% |
| `b1_w30` | evening 3 | -0.0004 [-0.0066, +0.0045] | 32.9% → 32.1% | +0.0017 [-0.0015, +0.0048] | 37.3% → 37.3% | -0.0015 [-0.0110, +0.0060] | 42.4% → 40.7% |
| `b2_w14` | evening 1 | +0.0049 [-0.0033, +0.0151] | 45.8% → 45.8% | +0.0054 [-0.0011, +0.0112] | 45.2% → 45.2% | **+0.0102 [+0.0048, +0.0152]** | 61.0% → 59.3% |
| `b2_w14` | evening 2 | +0.0048 [-0.0106, +0.0237] | 36.2% → 35.6% | +0.0046 [-0.0014, +0.0100] | 40.8% → 41.6% | +0.0072 [-0.0019, +0.0164] | 50.8% → 49.2% |
| `b2_w14` | evening 3 | +0.0052 [-0.0055, +0.0141] | 32.9% → 32.3% | +0.0031 [-0.0008, +0.0071] | 37.3% → 37.5% | +0.0059 [-0.0107, +0.0239] | 42.4% → 39.0% |
| `b3_p2` | evening 1 | **-0.0052 [-0.0099, -0.0006]** | 45.8% → 46.8% | **-0.0145 [-0.0199, -0.0099]** | 45.2% → 44.7% | **-0.0092 [-0.0157, -0.0037]** | 61.0% → 64.4% |
| `b3_p2` | evening 2 | -0.0022 [-0.0093, +0.0045] | 36.2% → 37.0% | **-0.0070 [-0.0108, -0.0032]** | 40.8% → 41.9% | **-0.0142 [-0.0256, -0.0029]** | 50.8% → 57.6% |
| `b3_p2` | evening 3 | **-0.0092 [-0.0162, -0.0033]** | 32.9% → 32.6% | **-0.0103 [-0.0170, -0.0036]** | 37.3% → 37.0% | **-0.0287 [-0.0443, -0.0145]** | 42.4% → 42.4% |
| `b4_p4` | evening 1 | -0.0096 [-0.0223, +0.0030] | 45.8% → 47.7% | **-0.0335 [-0.0490, -0.0202]** | 45.2% → 44.7% | **-0.0205 [-0.0391, -0.0043]** | 61.0% → 61.0% |
| `b4_p4` | evening 2 | -0.0030 [-0.0259, +0.0186] | 36.2% → 38.9% | **-0.0169 [-0.0282, -0.0061]** | 40.8% → 41.1% | **-0.0283 [-0.0573, -0.0020]** | 50.8% → 54.2% |
| `b4_p4` | evening 3 | **-0.0191 [-0.0383, -0.0031]** | 32.9% → 34.5% | **-0.0205 [-0.0395, -0.0012]** | 37.3% → 36.7% | **-0.0664 [-0.1081, -0.0289]** | 42.4% → 40.7% |
| `b5_w30_p2` | evening 1 | -0.0071 [-0.0154, +0.0006] | 45.8% → 48.5% | **-0.0139 [-0.0258, -0.0046]** | 45.2% → 44.7% | -0.0051 [-0.0214, +0.0088] | 61.0% → 62.7% |
| `b5_w30_p2` | evening 2 | -0.0063 [-0.0265, +0.0101] | 36.2% → 36.7% | -0.0056 [-0.0147, +0.0013] | 40.8% → 40.8% | -0.0084 [-0.0219, +0.0040] | 50.8% → 55.9% |
| `b5_w30_p2` | evening 3 | -0.0091 [-0.0247, +0.0030] | 32.9% → 32.6% | -0.0057 [-0.0138, +0.0018] | 37.3% → 37.0% | **-0.0282 [-0.0563, -0.0094]** | 42.4% → 40.7% |
| `b6_drop` | evening 1 | -0.0279 [-0.0702, +0.0075] | 45.8% → 45.5% | **-0.0184 [-0.0323, -0.0046]** | 45.2% → 45.8% | -0.0377 [-0.1183, +0.0192] | 61.0% → 57.6% |
| `b6_drop` | evening 2 | -0.0038 [-0.0522, +0.0346] | 36.2% → 35.3% | -0.0132 [-0.0282, +0.0023] | 40.8% → 40.5% | -0.0272 [-0.0907, +0.0275] | 50.8% → 57.6% |
| `b6_drop` | evening 3 | **-0.0287 [-0.0587, -0.0009]** | 32.9% → 33.7% | -0.0125 [-0.0351, +0.0172] | 37.3% → 37.5% | -0.0315 [-0.1158, +0.0370] | 42.4% → 35.6% |
| `b7_drop_p2` | evening 1 | -0.0293 [-0.0696, +0.0053] | 45.8% → 46.6% | **-0.0299 [-0.0455, -0.0149]** | 45.2% → 45.8% | -0.0404 [-0.1183, +0.0129] | 61.0% → 57.6% |
| `b7_drop_p2` | evening 2 | -0.0066 [-0.0569, +0.0336] | 36.2% → 36.7% | **-0.0195 [-0.0344, -0.0043]** | 40.8% → 41.6% | -0.0294 [-0.0875, +0.0224] | 50.8% → 54.2% |
| `b7_drop_p2` | evening 3 | **-0.0335 [-0.0635, -0.0060]** | 32.9% → 33.7% | -0.0223 [-0.0453, +0.0080] | 37.3% → 36.2% | -0.0544 [-0.1429, +0.0227] | 42.4% → 35.6% |

### Decisions

- **Adopted: `b3_p2`** (weights 1/MAE², `blend.mae_power: 2.0` in the milestone overrides, in force from the refit of
  20 Dec 2026). It passes the rule at evening lead 1 and lead 3, is not worse at lead 2, and repeats in the test year and
  the soak. Replayed with the evening run at 20:45 UTC, as it now runs, it also holds (lead 1, 20,000 resamples): tuning
  −0.0072 [−0.0131, −0.0015], test −0.0148 [−0.0201, −0.0097], soak −0.0123 [−0.0206, −0.0041]. The gain is in error
  (about 0.01 °C) and probabilities. Hit rate does not clearly move: 45.8 → 46.8% tuning, 45.2 → 44.7% test.
- **Not adopted: `a3_trend` at noon, although its interval excludes zero** (−0.0146 [−0.0293, −0.0010]). This departs from
  the literal rule above and was decided after seeing results. Reasons: it is the only win in 15 Task A comparisons, where
  one lucky result has roughly a one-in-three chance; with 20,000 resamples the upper bound is −0.0001; hit rate gains 0.3 pp. It did not repeat
  clearly afterwards (test −0.009, soak +0.017, both including zero).
- **Dropped:** all others. `b4_p4`, `b6_drop` and `b7_drop_p2` have larger average gains than `b3_p2`, but their tuning
  intervals at lead 1 include zero. Dropping gfs and harmonie_nl is therefore not shown to help.
- **Limits.** Twelve variants were tried, so some luck is possible in `b3_p2` too; the repeat in two later periods is the
  main protection. For same-day runs the tuning year has one model, so weighting cannot be judged there. In the soak
  `b3_p2` improved the 06:00 and 15:00 log scores and left 09:00 and 12:00 unchanged within noise.

### Found along the way (not changed)

Five forecasts of 3–4 Dec no longer reproduce exactly, with the old code as well. `Data.newest_run` looks back over the last
24 *stored* runs, and the ICON-EU runs backfilled on 9 Dec now fill that window, so the older run the live forecast used is
not reached. Issued forecasts are unaffected. On this Mac, some baseline probabilities also differ from the stored ones; the
one inspected is a 0.0001 rounding difference.
