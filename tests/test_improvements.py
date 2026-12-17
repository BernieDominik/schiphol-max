"""Variants of 17 Dec 2026: sharper weights, models left out, ridge nudge."""

import numpy as np

from schiphol_max import milestones as M
from schiphol_max.blend import inverse_mae_weights
from schiphol_max.config import load_config
from schiphol_max.engine import BASE_SETTINGS
from schiphol_max.sameday import fit_nudge


def test_power_two_sharpens_weights_and_power_one_is_the_original():
    maes = {"good": 0.5, "poor": 1.0}
    assert abs(inverse_mae_weights(maes)["good"] - 2 / 3) < 1e-12
    assert abs(inverse_mae_weights(maes, 2.0)["good"] - 4 / 5) < 1e-12


def test_ridge_shrinks_toward_zero_and_needs_enough_days():
    rng = np.random.default_rng(0)
    x = rng.normal(0, 1, (200, 1))
    y = 0.5 * x[:, 0]
    light, heavy = (fit_nudge(y, x, ["gap"], r, 60)["coef"]["gap"] for r in (1e-6, 200.0))
    assert abs(light - 0.5) < 1e-6 and 0.2 < heavy < 0.3
    assert fit_nudge(y[:50], x[:50], ["gap"], 10.0, 60)["coef"] == {"gap": 0.0}


def test_parameter_sets_from_before_the_switches_keep_the_old_behaviour():
    assert BASE_SETTINGS["mae_power"] == 1.0 and BASE_SETTINGS["mae_window_days"] == 60
    assert BASE_SETTINGS["min_mae_days"] == 20 and BASE_SETTINGS["nudge"] is None
    cfg = load_config()
    assert cfg["blend"]["mae_power"] == 1.0 and cfg["sameday"]["nudge"] == []
    assert M.apply_overrides(cfg, {"overrides": {"blend.mae_power": 2.0}})["blend"]["mae_power"] == 2.0
