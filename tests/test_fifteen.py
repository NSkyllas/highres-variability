import numpy as np
import pandas as pd
from src.highres_variability import fifteen as f
from src.highres_variability.fifteen_scores import evaluate, label


def panel(signal, n=24, seed=1):
    """Stations with equal averages, shared weather and an optional lasting difference."""
    r = np.random.default_rng(seed)
    shared = r.normal(0, 5, (1, 1, 30))
    lasting = signal * r.normal(0, 1, (n, 1, 1))
    weather = r.normal(0, 2, (n, 1, 30))
    obs = 60 + shared + lasting + weather
    good = obs + r.normal(0, 0.3, (n, 1, 30))
    blind = 60 + shared + r.normal(0, 1, (n, 1, 30))
    base = np.concatenate([obs, good, blind], 1)
    z = {k: base.copy() for k in f.MEASURES}
    z["temp"] = np.full_like(base, 9) + r.normal(0, 0.05, (n, 1, 1))
    z["rain"] = np.full_like(base, 800) + r.normal(0, 5, (n, 1, 1))
    z["dry7"] = np.ones_like(base)
    pairs = pd.DataFrame([(a, b) for a in range(n) for b in range(a + 1, n)], columns=["a", "b"])
    pairs["dtemp"] = pairs["drain_pct"] = 0.0
    return z, pairs, np.arange(n), np.ones(n, bool)


def run(signal):
    z, pairs, block, group = panel(signal)
    return evaluate(z, "frost_days", pairs, block, group, False, ["Station", "Good", "Blind"])


def test_lasting_difference_is_real_and_only_the_good_product_recovers_it():
    real, rec = run(5)
    assert real["full_repeatability"] > 0.9 and real["p"] < 0.01
    good, blind = rec
    assert good["p_none"] < 0.01 and good["p_averages"] < 0.01 and good["rank"] > 0.9
    assert blind["skill_none"] < 0.1
    assert label(100, 12, real["full_repeatability"], 0.01, good["skill_none"], good["skill_averages"], 0.01, 0.01) == "real and recovered"


def test_weather_noise_alone_is_not_called_real():
    p = []
    for seed in range(20):
        z, pairs, block, group = panel(0, seed=seed)
        p.append(evaluate(z, "frost_days", pairs, block, group, False, ["Station", "Good", "Blind"])[0]["p"])
    assert np.mean(np.array(p) < 0.05) <= 0.2


def test_pair_direction_does_not_change_scores():
    r = np.random.default_rng(0)
    a, b = r.normal(size=(2, 40))
    flip = r.choice([-1, 1], 40)
    np.testing.assert_allclose(f.origin(a, b), f.origin(a * flip, b * flip))
    np.testing.assert_allclose(f.mirrored_rank(a, b), f.mirrored_rank(a * flip, b * flip))


def test_statistics_use_only_shared_years():
    z, pairs, *_ = panel(1, n=4)
    z["temp_sd"][0, 1, :5] = np.nan  # missing in one product removes the year everywhere
    d = f.differences(z, "temp_sd", pairs)
    v = z["temp_sd"]
    np.testing.assert_allclose(d[0, 0], v[0, 0, 5:].std(ddof=1) - v[1, 0, 5:].std(ddof=1))
    z["dry_persistence"][:] = 0
    z["dry_persistence"][0, 0, :6] = 1
    np.testing.assert_allclose(f.differences(z, "dry_persistence", pairs)[0, 0], 0.2)
    z["temp_sd"][0, 1, :11] = np.nan
    assert np.isnan(f.differences(z, "temp_sd", pairs)[0]).all()


def test_holm_and_disjoint_pairs():
    np.testing.assert_allclose(f.holm([0.01, 0.04, np.nan, 0.03]), [0.03, 0.06, np.nan, 0.06])
    pairs = pd.DataFrame(dict(a=[0, 0, 1, 2], b=[1, 2, 3, 3], dtemp=[0, 0.1, 0.1, 0.0], drain_pct=0.0))
    q = pairs[f.disjoint(pairs)]
    assert len(q) == 2 and len(set(q.a) | set(q.b)) == 4


def test_labels():
    assert label(10, 9, 0.9, 0.01, 1, 1, 0.01, 0.01) == "too little data"
    assert label(50, 12, 0.7, 0.2, 1, 1, 0.01, 0.01) == "too little data"
    assert label(50, 12, 0.3, 0.01, 1, 1, 0.01, 0.01) == "mostly noise"
    assert label(50, 12, 0.8, 0.01, 0.4, 0.2, 0.01, 0.2) == "real, recovery uncertain"
    assert label(50, 12, 0.8, 0.01, 0.4, -0.1, 0.01, 0.9) == "real but missed"


def test_cross_country_pairs_join_two_countries_once():
    z = {k: np.repeat(v[:, None, None], 30, 2) for k, v in dict(temp=np.array([9.0, 9.2, 9.1, 12]), rain=np.array([800.0, 805, 810, 800])).items()}
    where = np.array(["NLD", "NLD", "CHE", "CHE"])
    args = z, where, np.zeros(4), np.array([[52, 5], [52, 6], [47, 8], [47, 9.0]])
    q = f.match(*args, across=True)
    assert sorted(zip(q.a, q.b)) == [(0, 2), (1, 2)]
    assert list(zip(f.match(*args).a, f.match(*args).b)) == [(0, 1)]
