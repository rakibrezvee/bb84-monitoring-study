"""Fit the clean baseline forest and evaluate its validation-selected threshold."""
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

ROOT = Path(__file__).resolve().parent
FEATURES = ["qber", "detection_rate", "sifted_ratio", "qber_z", "qber_x",
            "qber_block_std", "detection_block_std", "sifted_entropy"]

def main():
    train = pd.read_csv(ROOT / "known_v2_train.csv")
    validation = pd.read_csv(ROOT / "known_v2_validation.csv")
    model = RandomForestClassifier(n_estimators=300, random_state=20261004, n_jobs=-1)
    model.fit(train[FEATURES], train["label"])
    scores = model.predict_proba(validation[FEATURES])[:, 1]
    attack = validation["label"].to_numpy() == 1
    candidates = []
    for step in range(10, 191):
        threshold = step / 200
        alerts = scores >= threshold
        if alerts[~attack].mean() <= 0.20:
            candidates.append((alerts[attack].mean(), f1_score(attack, alerts), threshold))
    if not candidates:
        raise ValueError("No validation threshold meets the false-positive constraint")
    # Preserve ascending-grid order for ties in both recall and F1.
    threshold = max(candidates, key=lambda item: item[:2])[2]
    print(f"Validation-selected threshold: {threshold:.3f}")
    for filename in ["known_v2_test.csv", "paper_v3_fresh_confirmatory_test.csv"]:
        test = pd.read_csv(ROOT / filename)
        alerts = model.predict_proba(test[FEATURES])[:, 1] >= threshold
        attack = test["label"].to_numpy() == 1
        print(f"{filename}: detected {alerts[attack].sum()}/{attack.sum()}, "
              f"false alarms {alerts[~attack].sum()}/{(~attack).sum()}")

if __name__ == "__main__":
    main()
