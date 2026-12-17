"""G1–G6: same-day updates from the airport reports seen so far today.

G1 max so far comes from `Data.max_so_far`. G2: each model's error so far is the observed temperature
minus its corrected hourly temperature (raw hourly + that model's current correction of the daily
maximum), averaged over the reports of the last three hours. G3: mu moves by a fitted intercept plus a
fitted fraction of the blended error, one pair per issue hour. G4/G5/G6 live in the spread table and
`calibrate.degree_probabilities`.
"""

from __future__ import annotations

from datetime import date

import numpy as np

from .access import Data
from .correct import seasonal
from .timeutil import HOUR, parse_ts


def model_error_so_far(data: Data, run, offset: float, issue: int, window_h: int) -> float | None:
    obs_t, obs_v = data.reports_between(issue - window_h * HOUR, issue, issue)
    if run is None or len(obs_t) == 0:
        return None
    valid, temp = run.values(issue - (window_h + 1) * HOUR, issue + HOUR)
    if len(valid) < 2:
        return None
    inside = (obs_t >= valid[0]) & (obs_t <= valid[-1])
    if not inside.any():
        return None
    model_at_obs = np.interp(obs_t[inside], valid, temp) + offset
    return float(np.mean(obs_v[inside] - model_at_obs))


def blended_error(errors: dict[str, float | None], weights: dict[str, float]) -> float | None:
    have = {m: e for m, e in errors.items() if e is not None and weights.get(m, 0) > 0}
    if not have:
        return None
    tot = sum(weights[m] for m in have)
    return float(sum(e * weights[m] for m, e in have.items()) / tot)


def fit_shift(residual: np.ndarray, err: np.ndarray, min_records: int) -> dict:
    """G3: residual (target − mu before shift) ≈ a + k · error so far."""
    if len(err) < min_records:
        return {"a": 0.0, "k": 0.0, "n": int(len(err))}
    X = np.column_stack([np.ones(len(err)), err])
    (a, k), *_ = np.linalg.lstsq(X, residual, rcond=None)
    return {"a": float(a), "k": float(k), "n": int(len(err))}


# ---------------------------------------------------------------- G3 variants: ridge on several inputs

def _record_gap(data: Data, rec: dict, issue: int, window_h: int) -> float | None:
    """G2's blended error recomputed from a stored record and the reports available at its issue time."""
    errs, weights = {}, {}
    for e in rec["models"]:
        if not e["in_blend"] or e["run_time_utc"] is None or e["corrected"] is None:
            continue
        run = data.run_at(e["name"], parse_ts(e["run_time_utc"]))
        weights[e["name"]] = e["weight"]
        errs[e["name"]] = model_error_so_far(data, run, e["corrected"] - e["raw"], issue, window_h)
    return blended_error(errs, weights)


def nudge_inputs(ctx, run: str, rec: dict, issue: int, settings: dict) -> dict[str, float] | None:
    """Every candidate input, from data available at `issue` only. The same function serves the forecast and the
    fit on older records, so switching it on needs no new fields in records already written."""
    cache = ctx.stats.setdefault("nudge_gaps", {})

    def gap(r: dict, t: int, w: int) -> float | None:
        ck = (run, t, w)
        if ck not in cache:
            cache[ck] = _record_gap(ctx.data, r, t, w)
        return cache[ck]

    window = settings["window_h"]
    g = gap(rec, issue, window)
    if g is None:
        return None
    g1 = gap(rec, issue, 1)
    today = date.fromisoformat(rec["target_day"])
    k = ctx.store.records((run, 0))
    past = [gap(k["rec"][i], k["issue"][i], window)
            for i in ctx.store.window((run, 0), today.toordinal() - settings["typical_days"], today.toordinal())]
    past = [p for p in past if p is not None]
    s, c = seasonal(today.timetuple().tm_yday)
    return {"gap": g, "gap_rel": g - float(np.mean(past)) if len(past) >= 10 else 0.0,
            "trend": g1 - g if g1 is not None else 0.0, "gap_sin": g * float(s), "gap_cos": g * float(c)}


def fit_nudge(residual: np.ndarray, X: np.ndarray, names: list[str], ridge: float, min_records: int) -> dict:
    """Ridge on standardised inputs: residual ≈ a + Σ coef·input, every coef shrunk toward zero."""
    n = len(residual)
    if n < min_records:
        return {"a": 0.0, "k": 0.0, "n": n, "coef": {m: 0.0 for m in names}}
    mean, sd = X.mean(axis=0), X.std(axis=0)
    sd[sd == 0] = 1.0
    Z = (X - mean) / sd
    beta = np.linalg.solve(Z.T @ Z + ridge * np.eye(Z.shape[1]), Z.T @ (residual - residual.mean())) / sd
    return {"a": float(residual.mean() - beta @ mean), "k": 0.0, "n": n,
            "coef": {m: float(b) for m, b in zip(names, beta)}}
