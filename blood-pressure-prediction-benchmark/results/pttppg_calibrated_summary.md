# pttppg · calibrated track · leave-one-subject-out

Run 2026-11-28T17:51:20Z · commit `071374e8bd6f` · records 44 · subjects 22
Preliminary, untuned. Fingertip PPG, one cuff reading per record end; protocol as in the PPG Cuffless Blood-Pressure Architecture v0.2.
Research-grade comparison only; no clinical claim. Errors in mmHg against the OMRON cuff.

## SBP
| method | n | MAE | ME | SD | coverage |
|---|---:|---:|---:|---:|---:|
| calib_repeat | 44 | 4.48 | +1.05 | 5.57 | 0.86 |
| calib_ridge | 44 | 4.89 | +0.16 | 6.06 | 0.86 |

### SBP by activity
**calib_repeat**
| activity   |   n |   mae |   me |   sd |   coverage |
|:-----------|----:|------:|-----:|-----:|-----------:|
| run        |  22 |  4.61 | 0.84 | 5.71 |       0.74 |
| walk       |  22 |  4.34 | 1.25 | 5.55 |       0.99 |

**calib_ridge**
| activity   |   n |   mae |    me |   sd |   coverage |
|:-----------|----:|------:|------:|-----:|-----------:|
| run        |  22 |  4.84 |  0.45 | 5.98 |       0.74 |
| walk       |  22 |  4.93 | -0.1  | 6.25 |       0.99 |

## DBP
| method | n | MAE | ME | SD | coverage |
|---|---:|---:|---:|---:|---:|
| calib_repeat | 44 | 2.91 | +0.05 | 4.11 | 0.86 |
| calib_ridge | 44 | 4.08 | +0.36 | 5.35 | 0.86 |

### DBP by activity
**calib_repeat**
| activity   |   n |   mae |    me |   sd |   coverage |
|:-----------|----:|------:|------:|-----:|-----------:|
| run        |  22 |  3.5  | -0.18 | 5.15 |       0.74 |
| walk       |  22 |  2.32 |  0.27 | 2.81 |       0.99 |

**calib_ridge**
| activity   |   n |   mae |    me |   sd |   coverage |
|:-----------|----:|------:|------:|-----:|-----------:|
| run        |  22 |  4.37 | -0.09 | 6.38 |       0.74 |
| walk       |  22 |  3.83 |  0.74 | 4.4  |       0.99 |
