# BB84 monitoring across channel conditions

Research companion for a study of Random Forest monitoring in simulated BB84 quantum key distribution. The experiment asks how reliably a detector recognizes interception when noise and loss vary across three known channel regimes. Held-out test sessions come from the same regimes represented in training.

## Code and datasets

[BB84 simulator](bb84.py) · [NumPy dependency](requirements.txt)

| Synthetic session data | Rows | Use |
|---|---:|---|
| [Training](known_v2_train.csv) | 5,400 | Fit detectors |
| [Validation](known_v2_validation.csv) | 1,800 | Select model and threshold |
| [Held-out test](known_v2_test.csv) | 1,800 | Original evaluation |
| [Fresh confirmatory test](paper_v3_fresh_confirmatory_test.csv) | 1,800 | Evaluate the frozen detector on new simulated sessions |

Each split contains equal numbers of benign (label 0) and interception (label 1) sessions. Each row represents one simulated session. Read columns by name, since the fresh file places the label earlier in the header.

The model inputs are qber, detection_rate, sifted_ratio, qber_z, qber_x, qber_block_std, detection_block_std and sifted_entropy. Session identifiers, seeds, configured rates and attack labels are metadata and should be excluded from the predictor matrix. The archive below contains the statistical tables and result checker.

## Train and evaluate the clean baseline

From the cloned repository root:

```bash
python -m pip install -r requirements.txt
python train_baseline.py
```

[Training script](train_baseline.py) fits the forest on the training split and chooses the threshold on validation only. In the pinned environment the threshold was 0.380. The original test produced 761/900 detections and 166/900 false alarms; the archived experiment reported 761 and 167. The fresh test produced 769/900 detections versus 770 in the archived run. The cause of these one-session differences has not been established. Use the archived estimates when quoting the paper.

## Run the archived result checks

Download and extract [the project archive](bb84-monitoring-study.zip). From the extracted project root, run the following with Python 3. The first command needs only the standard library. The simulator uses NumPy.

```bash
python scripts/check_results.py
python -m pip install -r requirements.txt
python -c "from src.bb84 import simulate_bb84_session; print(simulate_bb84_session(seed=42)['qber'])"
```

The simulator example produces the quantum bit error rate for an ideal session. The result checker reads the archived study tables and verifies their denominators and percentages. The separate training script covers the clean baseline forest.

## Study design

The V2 dataset comprised 9,000 balanced simulated sessions split into 5,400 training, 1,800 validation and 1,800 test sessions. Thresholds were selected on validation data. The baseline and robust forests used thresholds of 0.38 and 0.59. The simulated monitor had access to both endpoints' sifted records. Its outputs measure detector behavior. Final-key leakage and hardware performance were outside the evaluation.

## Results and supporting files

| Question | Observed result | Evidence |
|---|---|---|
| How often did initially detected attacks become misses at 10,000 pulses? | Original cohort 142/761 (18.66%); fresh cohort 142/770 (18.44%). | ASR estimates and 95% intervals (<code>results/statistical_results.csv</code> in the archive) |
| Did longer sessions change initial detection? | Recall rose from 84.56% to 88.33%; the false-positive rate rose from 18.56% to 23.56%. Post-modification ASR at 100,000 pulses remains unmeasured. | Length comparison (<code>results/session_length_frozen_detector_report.csv</code> in the archive) |
| What did random choice yield? | On 190 complete sessions the expected random ASR was 3.33%, compared with 20.53% for per-session selection. | Paired checkpoint estimates (<code>results/random_vs_selected_complete_subset_paired_ci.csv</code> in the archive) |
| How did a simpler detector compare? | At the 5% validation target, test recall was 74.56% for channel-calibrated QBER and 74.89% for RF. | Clean comparator results (<code>results/qber_vs_rf_clean_test.csv</code> in the archive) |

## Interpreting paired results

The 737-session per-session-selection analysis and the 737-session matched fixed-choice analysis answer different questions. The latter has aggregate totals of 85 and 71 misses, with unknown session overlap. Its exact paired p-value remains unresolved. The exact paired fixed-choice subset has 183 sessions. Multi-seed checks concern clean detection. Repeated independent adversarial-run variability remains open.

## Repository contents

- `src/bb84.py` contains the simulator and entropy helper extracted from the project notebook.
- `scripts/check_results.py` validates headline figures against the archived tables.
- `results/` contains aggregate results and frozen forest settings from the reviewer revision.

For a paper citation, identify the repository release or commit used for the reported results. During anonymous review, use a venue-permitted anonymous artifact link.
