import sys
from pathlib import Path

import joblib
import numpy as np

model = joblib.load(Path("models/ticket_classifier.joblib"))
vec = model.named_steps["tfidf"]
clf = model.named_steps["clf"]
vocab = vec.get_feature_names_out()

text = " ".join(sys.argv[1:])

# The pipeline expects raw text, so pass the string here
probs = model.predict_proba([text])[0]
pred_idx = int(np.argmax(probs))
print(f"Prediction: {clf.classes_[pred_idx]} (confidence {probs[pred_idx]:.2f})")

# Only for explaining: the vectorized form of the same text
x = vec.transform([text])
print(f"Known vocabulary features matched: {x.nnz}")
print("Words pushing toward the prediction:")

idx = x.indices
contrib = x.data * clf.coef_[pred_idx][idx]
for i in np.argsort(contrib)[::-1][:5]:
    print(f"  {vocab[idx[i]]:<20} {contrib[i]:+.3f}")