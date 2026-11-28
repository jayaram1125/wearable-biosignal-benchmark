"""Run the blood-pressure benchmark on PTT-PPG.
    python -m bp.run --config configs/bp_pttppg.yaml --track calibration_free
    python -m bp.run --config configs/bp_pttppg.yaml --track calibrated
Calibration-free track (all 66 records, leave-one-subject-out over 22 subjects):
    mean        predict the training subjects' mean SBP/DBP (the floor every model must beat)
    features    PPG morphology features (record-level median over accepted windows) -> ridge
    demo        age, height, weight, gender -> ridge   (EXPLICIT demographics-only baseline; never mixed in silently)
Calibrated track (one cuff reading from the subject's sitting record; tested on walk and run):
    calib_repeat   predict the calibration reading (the floor; Mortazavi-style baseline)
    calib_ridge    ridge on features predicts the change from calibration, trained on other subjects
Outputs per-record predictions, summary tables by activity, and a JSON log."""
from __future__ import annotations
import argparse, os, time
import numpy as np, pandas as pd, yaml
from bp.common_sp import resample, make_windows, gate, summarise, loso, ridge_fit, ridge_predict, write_log
from bp.pttppg import list_records, load_record
from bp.features import window_features, NAMES


def build_table(cfg, records):
    rows = []
    for name in records:
        R = load_record(cfg["data_dir"], name, cfg)
        ppg = resample(R["ppg"], R["fs"], cfg["fs_proc"])
        acc = np.stack([resample(R["acc"][:, k], R["fs"], cfg["fs_proc"]) for k in range(3)], axis=1)
        pw = make_windows(ppg, cfg["fs_proc"], cfg["window_s"], cfg["stride_s"])
        aw = np.stack([make_windows(acc[:, k], cfg["fs_proc"], cfg["window_s"], cfg["stride_s"]) for k in range(3)], axis=1)
        n = min(len(pw), len(aw)); pw, aw = pw[:n], aw[:n]
        ok, feats = gate(pw, aw, cfg["quality"])
        F = window_features(pw, cfg["fs_proc"], tuple(cfg["bandpass_hz"]))
        use = ok & np.isfinite(F).all(axis=1)
        fvec = np.nanmedian(F[use], axis=0) if use.sum() >= 3 else np.full(len(NAMES), np.nan)
        rows.append({"record": name, "subject": R["subject"], "activity": R["activity"], "n_windows": n,
                     "coverage": float(ok.mean()) if n else np.nan, "n_used": int(use.sum()),
                     "sbp": R["sbp"], "dbp": R["dbp"], "sbp_start": R["sbp_start"], "dbp_start": R["dbp_start"],
                     "age": R["age"], "height": R["height"], "weight": R["weight"], "gender": R["gender"],
                     **{f"f_{k}": v for k, v in zip(NAMES, fvec)}})
    return pd.DataFrame(rows)


def run_calibration_free(T, cfg):
    out = T[["record", "subject", "activity", "n_windows", "coverage", "n_used", "sbp", "dbp"]].copy()
    g = T.subject.values; Xf = T[[f"f_{k}" for k in NAMES]].values; Xd = T[cfg["demographics_fields"]].values.astype(float)
    good = np.isfinite(Xf).all(axis=1)
    for tgt in ["sbp", "dbp"]:
        y = T[tgt].values
        out[f"{tgt}_mean"] = loso(np.zeros((len(y), 1)), y, g, lambda X, yy: float(np.mean(yy)), lambda m, X: np.full(len(X), m))
        p = np.full(len(y), np.nan)
        if good.sum() > 5:
            p[good] = loso(Xf[good], y[good], g[good], ridge_fit(cfg["ridge_alpha"]), ridge_predict)
        out[f"{tgt}_features"] = p
        out[f"{tgt}_demo"] = loso(Xd, y, g, ridge_fit(cfg["ridge_alpha"]), ridge_predict)
    return out


def run_calibrated(T, cfg):
    src, tests = cfg["calibration"]["source_activity"], cfg["calibration"]["test_activities"]
    cal = T[T.activity == src].set_index("subject")
    Tt = T[T.activity.isin(tests) & T.subject.isin(cal.index)].copy()
    out = Tt[["record", "subject", "activity", "n_windows", "coverage", "n_used", "sbp", "dbp"]].copy()
    Xf = Tt[[f"f_{k}" for k in NAMES]].values
    Xc = cal.loc[Tt.subject, [f"f_{k}" for k in NAMES]].values
    good = np.isfinite(Xf).all(axis=1) & np.isfinite(Xc).all(axis=1)
    for tgt in ["sbp", "dbp"]:
        c = cal.loc[Tt.subject, f"{tgt}_start"].values            # the one calibration cuff reading
        out[f"{tgt}_calib_repeat"] = c
        p = np.full(len(Tt), np.nan)
        if good.sum() > 5:                                         # model the change from calibration, from the feature change
            dX = Xf - Xc; dy = Tt[tgt].values - c
            p[good] = c[good] + loso(dX[good], dy[good], Tt.subject.values[good], ridge_fit(cfg["ridge_alpha"]), ridge_predict)
        out[f"{tgt}_calib_ridge"] = p
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--track", choices=["calibration_free", "calibrated"], default="calibration_free")
    ap.add_argument("--records", default=None, help="comma-separated subset, e.g. s1_sit,s1_walk")
    ap.add_argument("--out", default="results")
    a = ap.parse_args(argv)
    cfg = yaml.safe_load(open(a.config)); t0 = time.time()
    records = a.records.split(",") if a.records else list_records(cfg["data_dir"], cfg["records_file"])
    T = build_table(cfg, records)
    os.makedirs(a.out, exist_ok=True)
    T.to_csv(os.path.join(a.out, f"{cfg['dataset']}_record_table.csv"), index=False)
    out = run_calibration_free(T, cfg) if a.track == "calibration_free" else run_calibrated(T, cfg)
    methods = ["mean", "features", "demo"] if a.track == "calibration_free" else ["calib_repeat", "calib_ridge"]
    stem = f"{cfg['dataset']}_{a.track}"
    out.to_csv(os.path.join(a.out, stem + "_predictions.csv"), index=False)
    log = write_log(f"logs/{stem}_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.json", cfg,
                    {"track": a.track, "records": len(records), "subjects": int(T.subject.nunique()), "seconds": round(time.time() - t0, 1)})
    md = [f"# {cfg['dataset']} · {a.track.replace('_', '-')} track · leave-one-subject-out", "",
          f"Run {log['timestamp_utc']} · commit `{log['git_hash'][:12]}` · records {len(out)} · subjects {out.subject.nunique()}",
          "Preliminary, untuned. Fingertip PPG, one cuff reading per record end; protocol as in the PPG Cuffless Blood-Pressure Architecture v0.2.",
          "Research-grade comparison only; no clinical claim. Errors in mmHg against the OMRON cuff.", ""]
    for tgt in ["sbp", "dbp"]:
        md += [f"## {tgt.upper()}", "| method | n | MAE | ME | SD | coverage |", "|---|---:|---:|---:|---:|---:|"]
        for m in methods:
            s = summarise(out, f"{tgt}_{m}", tgt).iloc[0]
            md.append(f"| {m} | {int(s.n)} | {s.mae:.2f} | {s.me:+.2f} | {s.sd:.2f} | {s.coverage:.2f} |")
        md.append("")
        md += [f"### {tgt.upper()} by activity"]
        for m in methods:
            md += [f"**{m}**", summarise(out, f"{tgt}_{m}", tgt, by="activity").round(2).to_markdown(), ""]
    open(os.path.join(a.out, stem + "_summary.md"), "w").write("\n".join(md))
    print("\n".join(md[:18]))


if __name__ == "__main__":
    main()
