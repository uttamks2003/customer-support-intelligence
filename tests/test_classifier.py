from pathlib import Path

import pandas as pd
import pytest

from app.classifier import build_pipeline

DATA_PATH = Path("data_sample/training_tickets_synthetic.csv")
MODEL_PATH = Path("models/ticket_classifier.joblib")


def load_split():
    df = pd.read_csv(DATA_PATH)
    train = df[df["split"] == "train"]
    test = df[df["split"] == "test"]
    return train, test


def test_dataset_is_labelled_synthetic():
    df = pd.read_csv(DATA_PATH)
    assert df["is_synthetic"].all()


def test_no_empty_text():
    df = pd.read_csv(DATA_PATH)
    assert df["text"].str.strip().ne("").all()


def test_every_category_in_train_and_test():
    train, test = load_split()
    categories = set(pd.read_csv(DATA_PATH)["category"])
    assert set(train["category"]) == categories
    assert set(test["category"]) == categories


def test_train_and_test_phrasings_do_not_overlap():
    train, test = load_split()
    # Compare with digits removed, since order numbers differ between rows
    strip = lambda s: s.str.replace(r"\d+", "", regex=True).str.strip()
    overlap = set(strip(train["text"])) & set(strip(test["text"]))
    assert not overlap, f"phrasings leaked from train into test: {overlap}"


def test_pipeline_learns_a_clear_billing_example():
    train, _ = load_split()
    model = build_pipeline().fit(train["text"], train["category"])
    assert model.predict(["I was charged twice for my order"])[0] == "billing"


@pytest.mark.skipif(not MODEL_PATH.exists(), reason="run train_classifier.py first")
def test_saved_model_predicts_technical_for_app_crash():
    import joblib

    model = joblib.load(MODEL_PATH)
    assert model.predict(["the app crashes when I press pay"])[0] == "technical"