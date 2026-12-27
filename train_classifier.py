from pathlib import Path

import joblib
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

from app.classifier import build_pipeline

DATA_PATH = Path("data_sample/training_tickets_synthetic.csv")
MODEL_PATH = Path("models/ticket_classifier.joblib")
REPORT_PATH = Path("reports/classifier_report.txt")
ERRORS_PATH = Path("reports/misclassified.csv")


def main() -> None:
    df = pd.read_csv(DATA_PATH)
    train = df[df["split"] == "train"]
    test = df[df["split"] == "test"]

    X_train, y_train = train["text"], train["category"]
    X_test, y_test = test["text"], test["category"]

    baseline = DummyClassifier(strategy="most_frequent")
    baseline.fit(X_train, y_train)
    baseline_pred = baseline.predict(X_test)

    model = build_pipeline()
    model.fit(X_train, y_train)
    pred = model.predict(X_test)

    labels = sorted(df["category"].unique())
    matrix = pd.DataFrame(
        confusion_matrix(y_test, pred, labels=labels),
        index=[f"actual_{c}" for c in labels],
        columns=[f"pred_{c}" for c in labels],
    )

    lines = [
        "SYNTHETIC DATA: test tickets use phrasings never seen in training.",
        "Scores measure generalisation to new wording, not real customer tickets.",
        "",
        f"Total rows: {len(df)}   Train: {len(train)}   Test: {len(test)}",
        "",
        f"Baseline accuracy (most frequent): {accuracy_score(y_test, baseline_pred):.3f}",
        "",
        "Baseline report:",
        classification_report(y_test, baseline_pred, zero_division=0, digits=3),
        f"Model accuracy: {accuracy_score(y_test, pred):.3f}",
        "",
        "Model report:",
        classification_report(y_test, pred, zero_division=0, digits=3),
        "Confusion matrix (rows = actual, columns = predicted):",
        matrix.to_string(),
    ]
    report = "\n".join(lines)
    print(report)

    for path in (MODEL_PATH, REPORT_PATH, ERRORS_PATH):
        path.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, MODEL_PATH)
    REPORT_PATH.write_text(report, encoding="utf-8")

    errors = pd.DataFrame({
        "text": X_test.values,
        "actual": y_test.values,
        "predicted": pred,
    })
    errors = errors[errors["actual"] != errors["predicted"]]
    errors.to_csv(ERRORS_PATH, index=False)

    print(f"\nSaved model to {MODEL_PATH}")
    print(f"Saved {len(errors)} misclassified tickets to {ERRORS_PATH}")


if __name__ == "__main__":
    main()