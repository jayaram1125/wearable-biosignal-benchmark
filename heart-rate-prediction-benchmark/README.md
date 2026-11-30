
Reproduce the gate trade-off without downloading the dataset: `python scripts/reproduce_gate_tradeoff.py` reads the committed per-window predictions and prints coverage and error on accepted and rejected windows for each motion threshold.

## Results · PPG-DaLiA · 15 subjects · 64,697 windows (8 s / 2 s)

Gate: accelerometer RMS ≤ 0.25 g (gravity removed) plus flatline and amplitude checks, set from the
dataset's motion scale, not from error. Coverage is the fraction of windows the gate accepts.
MAE in bpm against the ECG-derived label. Full tables, per-activity and per-subject, in `results/`.

| Method | Protocol | MAE all | MAE accepted | Coverage |
|---|---|---:|---:|---:|
| Spectral peak (no learning) | leave-one-subject-out | 17.77 | 14.58 | 0.78 |
| BeliefPPG, pretrained package | reproduction check; DaLiA is in its training data | 4.26 | 4.16 | 0.78 |

Published BeliefPPG figure on PPG-DaLiA: 4.26 bpm. Reproduced to within 0.01 bpm (Experiment 0 of the
architecture document: calibrate the framework against published numbers before comparing anything new).

Gate sweep, spectral method (`results/ppg_dalia_spectral_gate_sweep.md`): MAE on accepted windows
ranges from 5.9 bpm at 34 % coverage to 17.8 bpm at 99 % coverage. The trade-off is reported, not hidden.

Three observations the design predicted:
- Cycling and table soccer have low wrist acceleration but corrupted PPG; the accelerometer gate passes
  them and the spectral error stays above 24 bpm. Motion gating alone is insufficient; PPG-based quality
  features are required.
- The plain spectral estimator is biased low (sub-harmonic and motion peaks); this is what the processing
  candidates and learned models are for.
- The gate's benefit depends on the estimator. The same 0.25 g gate improves the spectral method from
  17.8 to 14.6 bpm but BeliefPPG only from 4.26 to 4.16, at a cost of 22 % coverage in both cases.
  For a strong model a motion threshold is the wrong gate; a PPG-quality or model-uncertainty gate
  (BeliefPPG exposes one) is the next experiment (issue #5). Per-activity BeliefPPG error is flat, 3.2–5.9 bpm.

Not yet run: KID-PPG (PyPI release has an unsatisfiable dependency pin; see issues), PaPaGei linear
probe, processing candidates SP2–SP7, IEEE SPC 2015, WildPPG. Nothing here is tuned. No comparison to
any commercial device is made or implied.
