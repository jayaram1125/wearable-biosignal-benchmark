"""Shared signal processing, gate, metrics and LOSO for the blood-pressure track.
Kept identical in behaviour to heart-rate-prediction-benchmark/common; duplicated so the two
benchmarks can be installed side by side without a package-name clash. Refactor target."""
from __future__ import annotations
import json, os, platform, subprocess, sys, time
import numpy as np, pandas as pd
from scipy import signal as sps


def bandpass(x, fs, lo, hi, order=4):
    sos = sps.butter(order, [lo, hi], btype="bandpass", fs=fs, output="sos")
    return sps.sosfiltfilt(sos, x, axis=-1)


def resample(x, fs_in, fs_out):
    if fs_in == fs_out:
        return np.asarray(x, float)
    from fractions import Fraction
    fr = Fraction(fs_out / fs_in).limit_denominator(1000)
    return sps.resample_poly(np.asarray(x, float), fr.numerator, fr.denominator, axis=-1)


def make_windows(x, fs, window_s, stride_s):
    w, s = int(round(window_s * fs)), int(round(stride_s * fs))
    starts = np.arange(0, len(x) - w + 1, s, dtype=int) if len(x) >= w else np.zeros(0, int)
    return np.stack([x[i:i + w] for i in starts]) if len(starts) else np.zeros((0, w))


def acc_rms_g(acc_win):
    mag = np.linalg.norm(acc_win, axis=1); mag = mag - mag.mean(axis=-1, keepdims=True)
    return np.sqrt((mag ** 2).mean(axis=-1))


def gate(ppg_win, acc_win, cfg):
    d = np.abs(np.diff(ppg_win, axis=-1))
    flat = (d < 1e-6 * (np.abs(ppg_win).max(axis=-1, keepdims=True) + 1e-12)).mean(axis=-1)
    amp = ppg_win.max(axis=-1) - ppg_win.min(axis=-1); ratio = amp / (np.median(amp) + 1e-12 if len(amp) else 1.0)
    feats = {"flat_fraction": flat, "amp_ratio": ratio}
    ok = (flat <= cfg["flat_fraction_max"]) & (ratio <= cfg["amp_ratio_max"]) & (ratio >= cfg["amp_ratio_min"])
    if acc_win is not None:
        feats["acc_rms_g"] = acc_rms_g(acc_win); ok &= feats["acc_rms_g"] <= cfg["acc_rms_max_g"]
    return ok, feats


def mae(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float); m = ~np.isnan(p)
    return float(np.abs(y[m] - p[m]).mean()) if m.any() else float("nan")


def me_sd(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float); m = ~np.isnan(p); e = p[m] - y[m]
    return (float(e.mean()), float(e.std(ddof=1))) if m.sum() > 1 else (float("nan"), float("nan"))


def summarise(df, pred_col, y_col, by=None):
    def one(g):
        me, sd = me_sd(g[y_col], g[pred_col])
        return pd.Series({"n": len(g), "mae": mae(g[y_col], g[pred_col]), "me": me, "sd": sd,
                          "coverage": float(g.coverage.mean()) if "coverage" in g else float("nan")})
    return one(df).to_frame("overall").T if by is None else df.groupby(by, sort=True).apply(one, include_groups=False)


def loso(X, y, groups, fit, predict):
    preds = np.full(len(y), np.nan)
    for s in np.unique(groups):
        tr, te = groups != s, groups == s
        if tr.sum() == 0:
            continue
        preds[te] = predict(fit(X[tr], y[tr]), X[te])
    return preds


def ridge_fit(alpha=1.0):
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return lambda X, y: make_pipeline(StandardScaler(), Ridge(alpha=alpha)).fit(X, y)


def ridge_predict(model, X):
    return model.predict(X)


def git_hash():
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        return "unknown"


def write_log(path, cfg, extra=None):
    import numpy, scipy, sklearn
    log = {"timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "git_hash": git_hash(),
           "python": sys.version.split()[0], "platform": platform.platform(), "numpy": numpy.__version__,
           "scipy": scipy.__version__, "sklearn": sklearn.__version__, "config": cfg, **(extra or {})}
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    json.dump(log, open(path, "w"), indent=2, default=str)
    return log
