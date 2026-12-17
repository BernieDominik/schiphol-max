# Improvements after the soak, 17 December 2026

**One of 12 variants is adopted: the blend now leans harder on the models that have been most accurate lately. Expect
slightly better probabilities, but no clear gain in hit rate.**

- **Soak:** passed on 16 December. From tonight the evening run is issued at 20:45 UTC.
- **Adopted, from Sunday's refit (20 December):** the sharper weighting. The evening forecast's error falls by about
  0.01 °C. Its hit rate went from 45.8% to 46.8% in the tuning year and from 45.2% to 44.7% in the test year, which is noise.
- **Same-day nudge:** a version was already live, so I tested five refinements. None is adopted. One passed narrowly for the
  noon run, but I held it back: it was the only win in 15 comparisons and did not clearly repeat on later data.
- **Dropping GFS and HARMONIE:** not adopted. The average looked better, but the gain is not proven.

**Recommendation:** leave it as is and re-test in April 2027, when a full year of same-day history with all the models exists.
The same-day backtest rests almost entirely on one model today, while live runs use about eight.

**Risks**
- With 12 variants tried, part of the adopted gain could be luck, although it repeated in the test year and the soak.
- Five forecasts from 3–4 December no longer re-run identically, because of the ICON data filled in afterwards. The issued
  forecasts are unaffected. This is an older bug and is not fixed yet.

**Your decision:** should I fix that re-run bug? I recommend yes; it is small.

Details of every variant: `reports/decisions.md`.
