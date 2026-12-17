# Live soak scorecard: 2026-10-18 to 2026-12-16

Generated 2026-12-17 06:02 UTC. Rows: forecasts with a known target.

Period: 2026-10-18 to 2026-12-16.

## By run and lead

| Group | n | Hit rate | MAE °C | Log score | 90% coverage | In five listed | Stated five |
| --- | --- | --- | --- | --- | --- | --- | --- |
| evening lead 1 | 60 | 61.7% | 0.55 | 1.163 | 95.0% | 100.0% | 98.7% |
| evening lead 2 | 60 | 51.7% | 0.65 | 1.347 | 96.7% | 98.3% | 97.9% |
| evening lead 3 | 60 | 41.7% | 0.81 | 1.537 | 90.0% | 96.7% | 96.5% |
| evening lead 4 | 60 | 30.0% | 0.97 | 1.650 | 95.0% | 96.7% | 93.1% |
| evening lead 5 | 60 | 30.0% | 1.25 | 1.930 | 90.0% | 90.0% | 87.4% |
| evening lead 6 | 60 | 30.0% | 1.45 | 2.134 | 86.7% | 81.7% | 80.5% |
| evening lead 7 | 60 | 21.7% | 2.13 | 2.407 | 88.3% | 65.0% | 63.7% |
| early lead 0 | 60 | 48.3% | 0.58 | 1.113 | 96.7% | 100.0% | 99.0% |
| morning lead 0 | 60 | 50.0% | 0.56 | 1.104 | 96.7% | 100.0% | 99.1% |
| noon lead 0 | 60 | 56.7% | 0.52 | 0.944 | 96.7% | 100.0% | 99.3% |
| afternoon lead 0 | 60 | 75.0% | 0.34 | 0.588 | 100.0% | 100.0% | 99.3% |

## Evening run, lead 1, by season

| Group | n | Hit rate | MAE °C | Log score | 90% coverage | In five listed | Stated five |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DJF | 16 | 62.5% | 0.44 | 1.062 | 100.0% | 100.0% | 98.2% |
| SON | 44 | 61.4% | 0.59 | 1.200 | 93.2% | 100.0% | 98.8% |

## Difficult days (evening, lead 1)

| Group | n | Hit rate | MAE °C | Log score | 90% coverage | In five listed | Stated five |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all days | 60 | 61.7% | 0.55 | 1.163 | 95.0% | 100.0% | 98.7% |
| moved ≥ 5 °C from previous day | 1 | 100.0% | 0.35 | 0.776 | 100.0% | 100.0% | 98.9% |

## Calibration of every listed probability (all runs)

| Stated band | n | Average stated | Observed | Gap (pp) |
| --- | --- | --- | --- | --- |
| 0%–10% | 1033 | 3.7% | 2.8% | -0.9 |
| 10%–20% | 1034 | 14.2% | 12.2% | -2.0 |
| 20%–30% | 536 | 24.5% | 26.9% | 2.4 |
| 30%–40% | 339 | 34.7% | 35.4% | 0.7 |
| 40%–50% | 268 | 44.4% | 50.4% | 6.0 |
| 50%–100% | 90 | 61.5% | 70.0% | 8.5 |

## Baselines (MAE °C, hit rate)

| Run, lead | Method | n | MAE | Hit rate | Log score |
| --- | --- | --- | --- | --- | --- |
| afternoon 0 | autoregression | 60 | 1.33 | 41.7% | 1.740 |
| afternoon 0 | climatology | 60 | 2.78 | 23.3% | 2.291 |
| afternoon 0 | persistence | 60 | 0.97 | 43.3% | 1.660 |
| early 0 | autoregression | 60 | 1.57 | 25.0% | 1.971 |
| early 0 | climatology | 60 | 2.78 | 10.0% | 2.476 |
| early 0 | persistence | 60 | 1.52 | 16.7% | 1.952 |
| evening 1 | autoregression | 60 | 1.64 | 25.0% | 2.166 |
| evening 1 | climatology | 60 | 2.78 | 8.3% | 2.935 |
| evening 1 | persistence | 60 | 1.65 | 15.0% | 2.208 |
| evening 2 | autoregression | 60 | 2.15 | 13.3% | 2.424 |
| evening 2 | climatology | 60 | 2.78 | 8.3% | 2.935 |
| evening 2 | persistence | 60 | 2.23 | 11.7% | 2.501 |
| evening 3 | autoregression | 60 | 2.33 | 6.7% | 2.511 |
| evening 3 | climatology | 60 | 2.79 | 8.3% | 2.936 |
| evening 3 | persistence | 60 | 2.58 | 11.7% | 2.681 |
| evening 4 | autoregression | 60 | 2.45 | 8.3% | 2.696 |
| evening 4 | climatology | 60 | 2.79 | 8.3% | 2.936 |
| evening 4 | persistence | 60 | 2.82 | 11.7% | 2.670 |
| evening 5 | autoregression | 60 | 2.54 | 13.3% | 2.737 |
| evening 5 | climatology | 60 | 2.79 | 8.3% | 2.936 |
| evening 5 | persistence | 60 | 3.15 | 13.3% | 2.844 |
| evening 6 | autoregression | 60 | 2.61 | 10.0% | 2.824 |
| evening 6 | climatology | 60 | 2.79 | 8.3% | 2.936 |
| evening 6 | persistence | 60 | 3.30 | 13.3% | 2.875 |
| evening 7 | autoregression | 60 | 2.66 | 11.7% | 2.836 |
| evening 7 | climatology | 60 | 2.79 | 8.3% | 2.937 |
| evening 7 | persistence | 60 | 3.52 | 3.3% | 3.061 |
| morning 0 | autoregression | 60 | 1.53 | 30.0% | 1.948 |
| morning 0 | climatology | 60 | 2.78 | 15.0% | 2.451 |
| morning 0 | persistence | 60 | 1.45 | 21.7% | 1.931 |
| noon 0 | autoregression | 60 | 1.40 | 33.3% | 1.816 |
| noon 0 | climatology | 60 | 2.78 | 18.3% | 2.361 |
| noon 0 | persistence | 60 | 1.17 | 30.0% | 1.748 |

## Weather models, evening lead 1 (same days)

| Model | Kind | n | MAE | Bias |
| --- | --- | --- | --- | --- |
| ifs_hres | raw | 60 | 0.82 | -0.51 |
| ifs_hres | corrected | 60 | 0.68 | 0.11 |
| aifs_single | raw | 60 | 0.76 | -0.57 |
| aifs_single | corrected | 60 | 0.75 | -0.08 |
| harmonie_nl | raw | 60 | 0.68 | 0.27 |
| harmonie_nl | corrected | 60 | 0.90 | 0.56 |
| icon_d2 | raw | 52 | 0.57 | -0.29 |
| icon_d2 | corrected | 52 | 0.63 | 0.20 |
| icon_eu | raw | 55 | 0.74 | -0.41 |
| icon_eu | corrected | 55 | 0.69 | -0.06 |
| gfs | raw | 60 | 0.92 | 0.34 |
| gfs | corrected | 60 | 1.00 | 0.32 |
| ukmo_global | raw | 60 | 0.74 | -0.39 |
| ukmo_global | corrected | 60 | 0.72 | 0.15 |
| arpege_europe | raw | 60 | 1.36 | -1.29 |
| arpege_europe | corrected | 60 | 0.82 | 0.13 |

Standard forecast (evening lead 1): MAE 0.63 °C, hit rate 45.0%.
