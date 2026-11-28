# pttppg · calibration-free track · leave-one-subject-out

Run 2026-11-28T17:46:35Z · commit `1c8d036b0f55` · records 66 · subjects 22
Preliminary, untuned. Fingertip PPG, one cuff reading per record end; protocol as in the PPG Cuffless Blood-Pressure Architecture v0.2.
Research-grade comparison only; no clinical claim. Errors in mmHg against the OMRON cuff.

## SBP
| method | n | MAE | ME | SD | coverage |
|---|---:|---:|---:|---:|---:|
| mean | 66 | 9.67 | +0.00 | 13.75 | 0.91 |
| features | 66 | 13.65 | -1.94 | 20.01 | 0.91 |
| demo | 66 | 9.30 | -0.31 | 13.04 | 0.91 |

### SBP by activity
**mean**
| activity   |   n |   mae |    me |    sd |   coverage |
|:-----------|----:|------:|------:|------:|-----------:|
| run        |  22 |  9.41 | -1.06 | 13.7  |       0.74 |
| sit        |  22 |  9.47 |  1.71 | 13.25 |       0.99 |
| walk       |  22 | 10.13 | -0.65 | 14.74 |       0.99 |

**features**
| activity   |   n |   mae |    me |    sd |   coverage |
|:-----------|----:|------:|------:|------:|-----------:|
| run        |  22 | 14.57 | -2.48 | 22.48 |       0.74 |
| sit        |  22 | 12.97 | -1.97 | 18.25 |       0.99 |
| walk       |  22 | 13.53 | -1.46 | 20.38 |       0.99 |

**demo**
| activity   |   n |   mae |    me |    sd |   coverage |
|:-----------|----:|------:|------:|------:|-----------:|
| run        |  22 |  8.73 | -1.37 | 13.04 |       0.74 |
| sit        |  22 |  9.47 |  1.41 | 12.97 |       0.99 |
| walk       |  22 |  9.71 | -0.96 | 13.54 |       0.99 |

## DBP
| method | n | MAE | ME | SD | coverage |
|---|---:|---:|---:|---:|---:|
| mean | 66 | 6.96 | -0.00 | 8.88 | 0.91 |
| features | 66 | 9.74 | -1.37 | 14.86 | 0.91 |
| demo | 66 | 7.27 | -0.09 | 9.10 | 0.91 |

### DBP by activity
**mean**
| activity   |   n |   mae |    me |   sd |   coverage |
|:-----------|----:|------:|------:|-----:|-----------:|
| run        |  22 |  7.04 | -0.38 | 9.11 |       0.74 |
| sit        |  22 |  6.86 |  0.3  | 8.8  |       0.99 |
| walk       |  22 |  6.98 |  0.08 | 9.13 |       0.99 |

**features**
| activity   |   n |   mae |    me |    sd |   coverage |
|:-----------|----:|------:|------:|------:|-----------:|
| run        |  22 | 11.15 | -2.43 | 15.39 |       0.74 |
| sit        |  22 |  9.31 | -1.33 | 15.47 |       0.99 |
| walk       |  22 |  8.95 | -0.5  | 14.41 |       0.99 |

**demo**
| activity   |   n |   mae |    me |   sd |   coverage |
|:-----------|----:|------:|------:|-----:|-----------:|
| run        |  22 |  7.1  | -0.46 | 9.01 |       0.74 |
| sit        |  22 |  7.18 |  0.22 | 9.31 |       0.99 |
| walk       |  22 |  7.53 | -0.01 | 9.39 |       0.99 |
