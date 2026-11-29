# wearable-biosignal-benchmark

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24636122.svg)](https://doi.org/10.5281/zenodo.24636122)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)

A reproducible benchmark for estimating **heart rate** and **research-grade cuffless blood pressure** from
wearable optical (PPG) and motion signals, with a signal-quality gate that reports how often the system
declines to answer.

> Research use only. Not a medical device. Results are preliminary and make no clinical claim.

## What this repository contains

| Track | Folder | Design document | First results |
|---|---|---|---|
| Heart rate | [`heart-rate-prediction-benchmark/`](heart-rate-prediction-benchmark/) | [PPG Heart-Rate Technical Architecture v2](heart-rate-prediction-benchmark/PPG_Heart_Rate_Technical_Architecture_v2.pdf) | [Results](heart-rate-prediction-benchmark/README.md#results--ppg-dalia--15-subjects--64697-windows-8-s--2-s) |
| Blood pressure | [`blood-pressure-prediction-benchmark/`](blood-pressure-prediction-benchmark/) | [PPG Cuffless Blood-Pressure Architecture v2](blood-pressure-prediction-benchmark/PPG_Cuffless_Blood_Pressure_Architecture_Technical_Design_v2.pdf) | [Results](blood-pressure-prediction-benchmark/README.md#results--ptt-ppg-v110--66-records--22-subjects--leave-one-subject-out-first-run-28-nov-2026) |

## Evaluation rules, applied in every experiment

- **Subject-disjoint evaluation.** The person being tested is never among the people the method learned from (leave-one-subject-out).
- **Coverage next to error.** A quality gate may withhold an estimate; the share of windows it accepts is reported beside every error figure.
- **Floors first.** The simplest possible guess (population mean, or repeating one cuff reading) is reported before any method is credited.
- **Reproduce before comparing.** Published open methods are run as released and checked against their published numbers.
- **Calibration-free and calibrated blood-pressure results are never merged**, and demographics are used only in an explicitly labelled baseline.

## First results (release v0.1.0, 28 November 2026)

**Heart rate · PPG-DaLiA · 15 subjects · 64,697 windows.** Spectral reference 17.77 bpm MAE; BeliefPPG (pretrained,
run as released) 4.25 bpm against 4.26 bpm published. Gate trade-off reported from 34 % to 99 % coverage.

**Blood pressure · PhysioNet Pulse Transit Time PPG · 22 subjects · 66 records.** Calibration-free: population mean
9.67 mmHg SBP MAE; PPG-morphology features 13.65; demographics-only baseline 9.30. Calibrated: repeating one cuff
reading 4.48; feature model 4.89. Neither track beats its floor on this dataset, and the tables say so.

Every number was produced by GitHub Actions from a clean machine; see the
[heart-rate](../../actions/workflows/hr-benchmark.yml) and [blood-pressure](../../actions/workflows/bp-benchmark.yml)
workflow runs. Planned changes, including feedback from independent researchers, are tracked as
[issues](../../issues).

## Run it

```bash
cd heart-rate-prediction-benchmark && pip install -e '.[dev]' && pytest -q
bash scripts/download_dalia.sh && python -m heart_rate.prepare_dalia
python -m heart_rate.run --config configs/hr_dalia.yaml --method spectral
```

```bash
cd blood-pressure-prediction-benchmark && pip install -e '.[dev]' && pytest -q
bash scripts/download_pttppg.sh
python -m bp.run --config configs/bp_pttppg.yaml --track calibration_free
```

Each folder's README gives the full instructions, methods and result tables.

## Related repositories

- [wearable-biosignal-sdk](https://github.com/jayaram1125/wearable-biosignal-sdk): Kotlin signal-processing libraries that will reproduce the selected pipelines for Android and Wear OS.
- [wearable-biosignal-wearOS-apps](https://github.com/jayaram1125/wearable-biosignal-wearOS-apps): Wear OS reference applications for on-device inference.

## Citation

Kuchibhotla, J. (2026). *wearable-biosignal-benchmark* (v0.1.0). Zenodo. https://doi.org/10.5281/zenodo.24636122

## License

Apache License 2.0. Datasets are used under their own licenses (PPG-DaLiA: CC BY 4.0; Pulse Transit Time PPG: ODbL) and are not redistributed.


