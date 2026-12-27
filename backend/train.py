from pathlib import Path
import json
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    precision_score, recall_score, f1_score, confusion_matrix,
    classification_report
)

ROOT = Path(__file__).resolve().parent
data = pd.read_csv(ROOT / "data" / "synthetic_jobs.csv")
X_train, X_test, y_train, y_test = train_test_split(
    data["text"], data["label"], test_size=0.25,
    random_state=42, stratify=data["label"]
)
model = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1, strip_accents="unicode")),
    ("classifier", LogisticRegression(class_weight="balanced", max_iter=1000))
])
model.fit(X_train, y_train)
pred = model.predict(X_test)
tn, fp, fn, tp = confusion_matrix(y_test, pred, labels=[0, 1]).ravel()
report = {
    "status": "trained_on_synthetic_data",
    "test_samples": int(len(y_test)),
    "precision": round(float(precision_score(y_test, pred, zero_division=0)), 3),
    "recall": round(float(recall_score(y_test, pred, zero_division=0)), 3),
    "f1": round(float(f1_score(y_test, pred, zero_division=0)), 3),
    "confusion_matrix": {"true_negative": int(tn), "false_positive": int(fp), "false_negative": int(fn), "true_positive": int(tp)},
    "classification_report": classification_report(y_test, pred, output_dict=True, zero_division=0),
    "warning": "These metrics are from a small synthetic dataset and must not be presented as real-world model performance."
}
joblib.dump(model, ROOT / "app" / "model.joblib")
(ROOT / "app" / "metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
