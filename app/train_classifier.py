from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

DATA_PATH = Path("data_sample/tickets_synthetic.csv")

# 1. Load and combine subject and message into one text column
df = pd.read_csv(DATA_PATH)
df["text"] = df["subject"].fillna("") + " " + df["message"].fillna("")

print(f"Rows: {len(df)}")
print("Category counts:")
print(df["category"].value_counts(), "\n")

X = df["text"]
y = df["category"]

# 2. Split. No stratify: with 10 rows some classes have one member.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42, stratify=y
)
print(f"Train: {len(X_train)}  Test: {len(X_test)}\n")

# 3. Fit and evaluate
model = Pipeline([
    ("tfidf", TfidfVectorizer(stop_words="english")),
    ("clf", LogisticRegression(max_iter=1000)),
])
model.fit(X_train, y_train)
y_pred = model.predict(X_test)

print(f"Accuracy: {accuracy_score(y_test, y_pred):.3f}\n")
print(classification_report(y_test, y_pred, zero_division=0))

# 4. Predict on tickets the model has never seen
new_tickets = [
    "I need a refund on my credit card",
    "My package never arrived",
    "The app keeps logging me out",
]
for text, label in zip(new_tickets, model.predict(new_tickets)):
    print(f"{label:12} <- {text}")