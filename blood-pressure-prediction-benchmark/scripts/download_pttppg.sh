#!/usr/bin/env bash
# PhysioNet Pulse Transit Time PPG Dataset v1.1.0 (ODbL). Waveform files only (~0.7 GB); the csv/
# mirror of the same data is skipped. Files land in datasets/pulse-transit-time-ppg/1.1.0/.
set -euo pipefail
mkdir -p datasets && cd datasets
wget -q -r -N -c -np -nH --cut-dirs=1 -R "index.html*" -X "/files/pulse-transit-time-ppg/1.1.0/csv" \
  https://physionet.org/files/pulse-transit-time-ppg/1.1.0/
ls pulse-transit-time-ppg/1.1.0 | head; wc -l pulse-transit-time-ppg/1.1.0/RECORDS
