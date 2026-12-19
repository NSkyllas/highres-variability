"""Climate statistics for arrays with time on axis zero."""
import numpy as np


def annual(x, variable):
    """Return annual metrics. Invalidate each series with any missing day."""
    valid = np.isfinite(x).all(axis=0)
    if variable == "tas":
        out = {"temp": x.mean(axis=0, dtype=float)}
    elif variable == "tasmin":
        out = {"frost": (x < 0).sum(axis=0), "cold": x.min(axis=0)}
    elif variable == "tasmax":
        out = {"hot": x.max(axis=0), "summer": (x > 25).sum(axis=0)}
    elif variable == "pr":
        run = np.zeros(x.shape[1:], dtype=np.int16)
        longest = run.copy()
        for day in x:
            run = (run + 1) * (day < 1)
            longest = np.maximum(run, longest)
        rolling = np.cumsum(x, axis=0, dtype=float)
        rolling[5:] -= rolling[:-5].copy()
        out = {"rain": x.sum(axis=0, dtype=float), "dry": longest,
               "rx1": x.max(axis=0), "rx5": rolling[4:].max(axis=0)}
    else:
        raise ValueError(variable)
    return {k: np.where(valid, v, np.nan) for k, v in out.items()}


def variability(x, years):
    """Complete annual series, OLS slope per decade and residual SD."""
    t = np.array(years, dtype=float)
    t -= t.mean()
    slope = np.tensordot(t, x, axes=1) / (t @ t)
    residual = x - x.mean(axis=0) - np.multiply.outer(t, slope)
    return x.std(axis=0, ddof=1), 10*slope, residual.std(axis=0, ddof=2)


def cv(sd, mean):
    return np.divide(100*sd, mean, out=np.full_like(mean, np.nan, dtype=float), where=mean > 0)
