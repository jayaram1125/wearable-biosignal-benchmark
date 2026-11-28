import os, subprocess, sys
import numpy as np, pandas as pd, yaml
from tests.make_synthetic_pttppg import write
from bp.pttppg import parse_comment, load_record, list_records
from bp.features import window_features, NAMES
from bp.common_sp import make_windows, loso, mae

REAL = os.path.join(os.path.dirname(__file__), "..", "datasets", "pulse-transit-time-ppg", "1.1.0")


def test_parse_comment_real_format():
    c = ["# <filename>: s1_sit <activity>: sit <gender>: female <height>: 160 <weight>: 50 <age>: 25 <bp_sys_start>: 87 <bp_sys_end>: 87 <bp_dia_start>: 59 <bp_dia_end>: 57 <hr_1_start>: 74 <spo2_end>: 98"]
    m = parse_comment(c)
    assert m["bp_sys_start"] == 87 and m["bp_dia_end"] == 57 and m["activity"] == "sit" and m["gender"] == "female" and m["age"] == 25


def test_features_shape_and_hr():
    fs = 125; t = np.arange(0, 10, 1 / fs); x = np.tile(np.sin(2 * np.pi * 1.2 * t) + 0.3 * np.sin(2 * np.pi * 2.4 * t), (3, 1))
    F = window_features(x, fs)
    assert F.shape == (3, len(NAMES)) and abs(F[0, 0] - 72) < 6 and np.isfinite(F).all()


def test_loader_and_cli_on_synthetic(tmp_path):
    data = tmp_path / "ptt"; write(str(data), n_subjects=4, seconds=40)
    cfg = yaml.safe_load(open("configs/bp_pttppg.yaml")); cfg["data_dir"] = str(data)
    R = load_record(str(data), "s1_sit", cfg)
    assert R["subject"] == "s1" and R["activity"] == "sit" and R["fs"] == 500 and R["ppg"].shape == (40 * 500,) and R["acc"].shape == (40 * 500, 3)
    assert R["sbp"] == 109.0 and R["dbp"] == 63.5
    cpath = tmp_path / "cfg.yaml"; yaml.safe_dump(cfg, open(cpath, "w")); out = tmp_path / "results"
    for track in ["calibration_free", "calibrated"]:
        r = subprocess.run([sys.executable, "-m", "bp.run", "--config", str(cpath), "--track", track, "--out", str(out)], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
    cf = pd.read_csv(out / "pttppg_calibration_free_predictions.csv"); cal = pd.read_csv(out / "pttppg_calibrated_predictions.csv")
    assert len(cf) == 12 and {"sbp_mean", "sbp_features", "sbp_demo"} <= set(cf.columns)
    assert len(cal) == 8 and set(cal.activity) == {"walk", "run"} and (cal.sbp_calib_repeat == cal.sbp_calib_repeat).all()
    assert (cf[cf.activity == "sit"].coverage > 0.9).all() and (cf[cf.activity == "run"].coverage < 0.2).all()


def test_real_record_if_present():
    hea = os.path.join(REAL, "s1_sit.hea")
    if not os.path.exists(hea):
        import pytest; pytest.skip("real PTT-PPG record not downloaded")
    cfg = yaml.safe_load(open("configs/bp_pttppg.yaml")); R = load_record(REAL, "s1_sit", cfg)
    assert R["fs"] == 500 and R["sbp"] == 87.0 and R["dbp"] == 58.0 and R["age"] == 25 and R["gender"] == 1.0 and len(R["ppg"]) == 254026
