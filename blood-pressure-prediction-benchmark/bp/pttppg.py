"""Loader for the PhysioNet Pulse Transit Time PPG Dataset v1.1.0 (Mehrgardt et al.).
Records: s<k>_{sit,walk,run}, 18 channels at 500 Hz (ECG, six PPG channels at two finger sites and
three wavelengths, load cells, temperatures, accelerometer in g, gyroscope). Cuff SBP/DBP at the
start and end of each record, plus age, height, weight and gender, are in the header comment."""
from __future__ import annotations
import os, re
import numpy as np
import wfdb

COMMENT_RE = re.compile(r"<([a-z0-9_]+)>:\s*([^<]+)")


def parse_comment(comments: list[str]) -> dict:
    meta = {}
    for c in comments:
        for k, v in COMMENT_RE.findall(c):
            v = v.strip()
            try:
                meta[k] = float(v)
            except ValueError:
                meta[k] = v
    return meta


def list_records(data_dir: str, records_file: str = "RECORDS") -> list[str]:
    with open(os.path.join(data_dir, records_file)) as f:
        return [l.strip() for l in f if l.strip()]


def load_record(data_dir: str, name: str, cfg: dict) -> dict:
    rec = wfdb.rdrecord(os.path.join(data_dir, name))
    sig = {n: rec.p_signal[:, i] for i, n in enumerate(rec.sig_name)}
    meta = parse_comment(rec.comments)
    subject, activity = name.split("_", 1)
    ppg = sig[cfg["ppg_channel"]].astype(float)
    acc = np.stack([sig[c] for c in cfg["acc_channels"]], axis=1).astype(float)
    # The header labels the accelerometer in g, but the resting magnitude is ~9.8, i.e. m/s^2.
    # Convert to g when the median magnitude says so, and record the decision.
    acc_units = "m/s2->g" if np.median(np.linalg.norm(acc, axis=1)) > 5.0 else "g"
    if acc_units == "m/s2->g":
        acc = acc / 9.80665
    sbp_s, sbp_e = meta["bp_sys_start"], meta["bp_sys_end"]; dbp_s, dbp_e = meta["bp_dia_start"], meta["bp_dia_end"]
    return {"record": name, "subject": subject, "activity": meta.get("activity", activity), "fs": rec.fs,
            "ppg": ppg, "acc": acc, "acc_units": acc_units,
            "sbp": (sbp_s + sbp_e) / 2.0, "dbp": (dbp_s + dbp_e) / 2.0,
            "sbp_start": sbp_s, "sbp_end": sbp_e, "dbp_start": dbp_s, "dbp_end": dbp_e,
            "age": meta.get("age"), "height": meta.get("height"), "weight": meta.get("weight"),
            "gender": 1.0 if str(meta.get("gender", "")).lower().startswith("f") else 0.0}
