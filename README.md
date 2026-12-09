# BB84 monitoring across channel conditions

Simulate BB84 quantum key distribution sessions and train a Random Forest to detect interception from session telemetry. The datasets cover three known channel regimes with different noise and loss ranges.

## Quick start

From the repository root, install the dependencies and train the baseline:

```bash
python -m pip install -r requirements.txt
python train_baseline.py
```

The script fits 300 trees on the training split, selects a decision threshold on validation data under a 20% false-positive-rate cap, and prints detection and false-alarm counts for both test sets.

To simulate an ideal session and inspect its quantum bit error rate (QBER):

```python
from bb84 import simulate_bb84_session

session = simulate_bb84_session(seed=42)
print(session["qber"])
```

## Datasets

Each CSV row represents one simulated session. All four splits contain equal numbers of benign sessions (label 0) and interception sessions (label 1).

| Split | Sessions | Purpose |
|---|---:|---|
| [Training](known_v2_train.csv) | 5,400 | Fit the detector |
| [Validation](known_v2_validation.csv) | 1,800 | Select the decision threshold |
| [Test](known_v2_test.csv) | 1,800 | Evaluate held-out sessions |
| [Fresh test](paper_v3_fresh_confirmatory_test.csv) | 1,800 | Evaluate an additional cohort at the frozen threshold |

The detector uses eight columns: `qber`, `detection_rate`, `sifted_ratio`, `qber_z`, `qber_x`, `qber_block_std`, `detection_block_std`, and `sifted_entropy`. Read columns by name because their order differs in the fresh test file. Session identifiers, random seeds, configuration parameters, and ground-truth labels are excluded from the predictor matrix.

## Baseline results

The [training script](train_baseline.py) selected a threshold of **0.38** in the [pinned environment](requirements.txt). Each test cohort contains 900 interception sessions and 900 benign sessions.

| Test split | Detected interception sessions | False alarms |
|---|---:|---:|
| Test | 761 / 900 | 166 / 900 |
| Fresh test | 769 / 900 | 150 / 900 |

Two counts differ by one session from the archived evaluation, which recorded 167 false alarms on the original test and 770 detections on the fresh test. The cause remains unverified.

## Archived evaluations

The [evaluation archive](bb84-monitoring-study.zip) includes aggregate results by channel, threshold comparisons, paired statistical estimates, and a result-checking script. Extract the ZIP, open the extracted project directory, and run:

```bash
python scripts/check_results.py
```

The checker verifies archived counts and percentages. To refit the baseline, use the quick-start command above.

## Scope

The [simulator](bb84.py) calculates telemetry from both endpoints' sifted records. The detector measures monitoring performance on simulated sessions from known channel regimes. Evaluation on physical hardware and estimation of final secret-key leakage are outside its scope.
