#!/bin/bash
set -eu
cd "$(dirname "$0")"
python evidence/development.py ..
python evidence/generate.py ..
python evidence/score.py
python evidence/hidden_cases.py
python evidence/equal_budget.py
python evidence/year_check.py ..
sha256sum -c results.sha256

python review.py
python challenge.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python transfer.py
python counts.py
python calibration_check.py
