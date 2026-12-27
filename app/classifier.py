from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


def build_pipeline() -> Pipeline:
    """Raw ticket text -> TF-IDF features -> logistic regression.

    The vectorizer and model are one object, so the same preprocessing
    is applied at training time and prediction time.
    """
    return Pipeline([
        (
            "tfidf",
        TfidfVectorizer
        (
            analyzer="char_wb",
            ngram_range=(3, 5),
            lowercase=True),
        ),
        (
            "clf",
            LogisticRegression(
                max_iter=1000,
                class_weight="balanced",  # stops larger categories dominating
            ),
        ),
    ])