"""Reproduce the reliability-gate trade-off from the committed per-window predictions.

    python scripts/reproduce_gate_tradeoff.py                      # spectral method, all subjects
    python scripts/reproduce_gate_tradeoff.py --method beliefppg   # pretrained reproduction check

No dataset download is needed: the script reads results/ppg_dalia_<method>_predictions.csv,
which holds, for every one of the 64,697 windows, the reference heart rate (y), the estimate
(pred), the accelerometer RMS in g (acc_rms_g) and the other gate features. It then applies the
motion threshold at each value in the sweep and prints coverage (share of windows accepted) and
mean absolute error on the accepted windows, together with the error on all windows and on the
rejected windows, so that the full trade-off is visible, not only the favourable half.

The table printed for the spectral method should match results/ppg_dalia_spectral_gate_sweep.md.
Research use only. Not a medical device."""
from __future__ import annotations
import argparse, os, sys
import numpy as np, pandas as pd

SWEEP = [0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.75, 1.0, 1.5]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--method", choices=["spectral", "beliefppg"], default="spectral")
    ap.add_argument("--results", default="results")
    a = ap.parse_args(argv)
    path = os.path.join(a.results, f"ppg_dalia_{a.method}_predictions.csv")
    if not os.path.exists(path):
        sys.exit(f"missing {path}; run `python -m heart_rate.run --config configs/hr_dalia.yaml --method {a.method}` first")
    df = pd.read_csv(path)
    err = (df["y"] - df["pred"]).abs()
    # the non-motion checks (flat-line, amplitude) are fixed; only the motion threshold is swept
    static_ok = (df["flat_fraction"] <= 0.2) & (df["amp_ratio"] <= 5.0) & (df["amp_ratio"] >= 0.1)
    rows = []
    for thr in SWEEP:
        ok = static_ok & (df["acc_rms_g"] <= thr)
        rows.append({"acc_rms_max_g": thr, "coverage": round(float(ok.mean()), 3),
                     "mae_accepted": round(float(err[ok].mean()), 2),
                     "mae_rejected": round(float(err[~ok].mean()), 2) if (~ok).any() else float("nan"),
                     "n_rejected": int((~ok).sum())})
    out = pd.DataFrame(rows)
    print(f"# PPG-DaLiA · {a.method} · {len(df)} windows · MAE on all windows {err.mean():.2f} bpm")
    print(out.to_markdown(index=False))
    print("\nReading: a lower threshold rejects more windows (lower coverage) and lowers the error on the")
    print("accepted windows; the rejected windows carry the largest errors. The benchmark reports the")
    print("threshold and the coverage next to every error figure. The 0.25 g threshold used in the")
    print("released configuration was chosen from the dataset's motion-level distribution, not from error.")


if __name__ == "__main__":
    main()
