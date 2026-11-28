"""Window-level PPG morphology features for a transparent, calibration-free baseline. Every
feature is a named, physically interpretable quantity; no demographics enter here."""
from __future__ import annotations
import numpy as np
from scipy import signal as sps, stats
from bp.common_sp import bandpass

NAMES = ["hr_bpm", "amp_mean", "amp_cv", "rise_frac", "width_half_frac", "d1_max_min_ratio",
         "apg_b_a", "skew", "kurt", "bp_0p5_2", "bp_2_4", "bp_4_8", "spec_entropy"]


def _beats(x, fs, hr_hz):
    dist = max(int(0.5 * fs / max(hr_hz, 0.5)), 1)
    peaks, _ = sps.find_peaks(x, distance=dist, prominence=0.2 * (x.max() - x.min() + 1e-12))
    troughs, _ = sps.find_peaks(-x, distance=dist, prominence=0.2 * (x.max() - x.min() + 1e-12))
    return peaks, troughs


def window_features(ppg_win: np.ndarray, fs: float, band=(0.5, 8.0)) -> np.ndarray:
    """ppg_win: (n_windows, len). Returns (n_windows, len(NAMES))."""
    X = bandpass(ppg_win, fs, band[0], band[1])
    X = (X - X.mean(axis=-1, keepdims=True)) / (X.std(axis=-1, keepdims=True) + 1e-12)   # scale-free: sensor gain differs per record
    out = np.full((len(X), len(NAMES)), np.nan)
    f, P = sps.welch(X, fs=fs, nperseg=min(X.shape[-1], int(8 * fs)), axis=-1)
    for i, x in enumerate(X):
        m = (f >= 0.5) & (f <= 3.5); hr_hz = f[m][np.argmax(P[i, m])]
        peaks, troughs = _beats(x, fs, hr_hz)
        d1 = np.gradient(x); d2 = np.gradient(d1)
        amps, rises, widths = [], [], []
        for p in peaks:
            tr_before = troughs[troughs < p]
            if len(tr_before) == 0:
                continue
            t0 = tr_before[-1]; amp = x[p] - x[t0]
            if amp <= 0:
                continue
            amps.append(amp); period = fs / hr_hz
            rises.append((p - t0) / period)
            half = x[t0] + amp / 2; seg = x[t0:min(len(x), int(t0 + period))]
            widths.append((seg > half).sum() / period)
        a_pk = d2[peaks].max() if len(peaks) else np.nan
        b_val = d2.min()
        bands = [P[i, (f >= lo) & (f < hi)].sum() for lo, hi in [(0.5, 2), (2, 4), (4, 8)]]
        pn = P[i] / (P[i].sum() + 1e-12); ent = -(pn * np.log(pn + 1e-12)).sum()
        out[i] = [hr_hz * 60, np.mean(amps) if amps else np.nan, (np.std(amps) / np.mean(amps)) if amps else np.nan,
                  np.mean(rises) if rises else np.nan, np.mean(widths) if widths else np.nan,
                  d1.max() / (abs(d1.min()) + 1e-12), b_val / (a_pk + 1e-12) if np.isfinite(a_pk) else np.nan,
                  stats.skew(x), stats.kurtosis(x), *bands, ent]
    return out
