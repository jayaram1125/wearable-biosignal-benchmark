"""Synthetic PTT-PPG-shaped WFDB records for tests and CI. Not real data. Writes s<k>_{sit,walk,run}
with the real channel names, 500 Hz, a header comment in the dataset's format, and a PPG whose
pulse width scales weakly with the assigned SBP so the feature baseline has something to find."""
import os, sys
import numpy as np, wfdb

CH = ["ecg", "pleth_1", "pleth_2", "pleth_3", "pleth_4", "pleth_5", "pleth_6", "lc_1", "lc_2",
      "temp_1", "temp_2", "temp_3", "a_x", "a_y", "a_z", "g_x", "g_y", "g_z"]
UNITS = ["mV", "NU", "NU", "NU", "NU", "NU", "NU", "NU", "NU", "C", "C", "C", "g", "g", "g", "deg/s", "deg/s", "deg/s"]


def write(data_dir, n_subjects=4, seconds=60, fs=500, seed=0):
    rng = np.random.default_rng(seed); os.makedirs(data_dir, exist_ok=True); names = []
    for k in range(1, n_subjects + 1):
        sbp0, dbp0 = 100 + 8 * k, 60 + 4 * k; age = 20 + 3 * k
        for act, hr, motion, dbp_shift in [("sit", 65, 0.01, 0), ("walk", 95, 0.3, 3), ("run", 130, 0.8, 6)]:
            n = seconds * fs; t = np.arange(n) / fs
            sbp = sbp0 + 3 * dbp_shift; dbp = dbp0 + dbp_shift
            phase = 2 * np.pi * np.cumsum(np.full(n, hr / 60.0 / fs)) + 0.02 * rng.normal(size=n).cumsum()
            width = 0.25 + 0.002 * (sbp - 110)                         # weak, known dependence
            ppg = np.exp(-((np.mod(phase, 2 * np.pi) - np.pi * width) ** 2) / (2 * (0.5 + width) ** 2)) + 0.03 * rng.normal(size=n)
            acc = np.c_[0.02 * rng.normal(size=n), 0.02 * rng.normal(size=n), 1 + 0.02 * rng.normal(size=n)] + motion * rng.normal(size=(n, 3))
            sig = np.c_[0.1 * np.sin(phase), ppg, ppg, ppg, ppg, ppg, ppg, np.ones(n), np.ones(n), 30 + 0 * t, 30 + 0 * t, 30 + 0 * t,
                        acc, 0.1 * rng.normal(size=(n, 3))]
            name = f"s{k}_{act}"
            comment = (f"<filename>: {name} <activity>: {act} <gender>: {'female' if k % 2 else 'male'} <height>: {160 + k} <weight>: {55 + 2 * k} "
                       f"<age>: {age} <bp_sys_start>: {sbp} <bp_sys_end>: {sbp + 2} <bp_dia_start>: {dbp} <bp_dia_end>: {dbp - 1} "
                       f"<hr_1_start>: {hr} <hr_2_start>: {hr} <hr_1_end>: {hr} <hr_2_end>: {hr} <spo2_start>: 98 <spo2_end>: 98")
            wfdb.wrsamp(name, fs=fs, units=UNITS, sig_name=CH, p_signal=sig.astype(float), fmt=["16"] * len(CH), comments=[comment], write_dir=data_dir)
            names.append(name)
    open(os.path.join(data_dir, "RECORDS"), "w").write("\n".join(names) + "\n")


if __name__ == "__main__":
    write(sys.argv[1] if len(sys.argv) > 1 else "datasets/synthetic", 4)
