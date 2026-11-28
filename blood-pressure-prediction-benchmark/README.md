# blood-pressure-prediction-benchmark

Research-grade cuffless blood-pressure benchmark. Research use only. Not a medical device. No clinical claim.

Design: `PPG_Cuffless_Blood_Pressure_Architecture_Technical_Design_v2.pdf` in this folder. This code is the first
protocol dry run: subject-disjoint evaluation, calibration-free and calibrated tracks kept apart, demographics used
only in an explicitly labelled baseline, coverage of the signal-quality gate reported next to error.

## First dataset: PhysioNet Pulse Transit Time PPG (v1.1.0)
22 healthy subjects, three activities each (sit, walk, run), fingertip PPG at 500 Hz, accelerometer, one OMRON cuff
reading at the start and end of each record (ODbL). Chosen for the first run because it is open, small and has
subject identifiers and activity labels. It is fingertip PPG with a single cuff value per record, so the result is a
protocol check, not the calibration-free result the architecture plans on PulseDB and the wrist-oriented sets.

## Run
```bash
pip install -e '.[dev]'
pytest -q
bash scripts/download_pttppg.sh                       # ~0.7 GB of waveform files
python -m bp.run --config configs/bp_pttppg.yaml --track calibration_free
python -m bp.run --config configs/bp_pttppg.yaml --track calibrated
```
Calibration-free methods: `mean` (training subjects' mean; the floor), `features` (13 named PPG morphology features,
record-level median over gate-accepted windows, ridge), `demo` (age, height, weight, gender only; explicit baseline).
Calibrated methods: `calib_repeat` (repeat the one sitting cuff reading), `calib_ridge` (ridge on the change in
features predicts the change in BP from calibration; trained on other subjects; tested on walk and run).

Preliminary, untuned. A method that does not beat `mean` (calibration-free) or `calib_repeat` (calibrated) has learned
nothing useful from the PPG, and the tables say so.

## Results · PTT-PPG v1.1.0 · 66 records · 22 subjects · leave-one-subject-out (first run, 28 Nov 2026)

Gate: accelerometer RMS ≤ 0.25 g (the file labels the accelerometer in g but it is m/s²; converted in the
loader and recorded), flatline and amplitude checks. Coverage: sit 0.99, walk 0.99, run 0.74. Errors in mmHg
against the OMRON cuff (record label = mean of start and end readings). Full tables in `results/`.

**Calibration-free track** (no per-person information; 66 records)

| Method | SBP MAE | SBP ME ± SD | DBP MAE | DBP ME ± SD |
|---|---:|---:|---:|---:|
| mean of training subjects (floor) | 9.67 | +0.0 ± 13.8 | 6.96 | 0.0 ± 8.9 |
| PPG morphology features + ridge | 13.65 | −1.9 ± 20.0 | 9.74 | −1.4 ± 14.9 |
| demographics only + ridge (explicit baseline) | 9.30 | −0.3 ± 13.0 | 7.27 | −0.1 ± 9.1 |

**Calibrated track** (one sitting cuff reading per subject; tested on walk and run; 44 records)

| Method | SBP MAE | SBP ME ± SD | DBP MAE | DBP ME ± SD |
|---|---:|---:|---:|---:|
| repeat the calibration reading (floor) | 4.48 | +1.1 ± 5.6 | 2.91 | +0.1 ± 4.1 |
| feature change + ridge, added to calibration | 4.89 | +0.2 ± 6.1 | 4.08 | +0.4 ± 5.3 |

What this first run establishes, and it is what the architecture document predicted:
- On this dataset a simple calibration-free PPG-morphology model does **not** beat the population mean, and
  demographics alone do about as well as the mean. Absolute BP from uncalibrated fingertip PPG is not
  recoverable here with hand-crafted features; this is the baseline every later model must clear.
- In the calibrated track, repeating the one cuff reading is already within 4.5 mmHg, and the feature
  model does not improve on it. The reason is in the data: within-subject SBP varies by only ~5 mmHg
  (median 4.8) across the three activities, so there is almost no change to track. PTT-PPG is a protocol
  check, not a test of change tracking; that requires data with induced or longitudinal BP variation.
- Coverage during running is 0.74 with a finger clip on a treadmill; the accelerometer gate is less
  restrictive here than for wrist data.

Not yet run: PulseDB development set, PaPaGei frozen-encoder baseline, learned models, cross-dataset
transfer, subgroup tables with sample sizes (planned per expert feedback). Nothing here is tuned.
No comparison to any device or published figure is made or implied.
