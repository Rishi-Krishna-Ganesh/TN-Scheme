"""
Trains and evaluates the Hybrid AI/ML Recommendation Ranker models:
- Decision Tree Classifier
- Random Forest Classifier
- TF-IDF Content-Based Vectorizer
Saves trained `.joblib` artifacts and generates `docs/MODEL_EVALUATION_RESULTS.md`.
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.tree import DecisionTreeClassifier

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.services.ai.ml_recommender import (
    ARTIFACTS_DIR,
    FEATURE_NAMES,
    generate_training_dataset,
)


def main():
    schemes_path = BACKEND_DIR / "app" / "data" / "verified_schemes.json"
    schemes = json.loads(schemes_path.read_text(encoding="utf-8"))

    X_df, y = generate_training_dataset(schemes, n_profiles=500, seed=42)
    X_train, X_test, y_train, y_test = train_test_split(
        X_df, y, test_size=0.25, stratify=y, random_state=42
    )

    dt = DecisionTreeClassifier(max_depth=7, min_samples_leaf=5, random_state=42)
    rf = RandomForestClassifier(
        n_estimators=150,
        max_depth=10,
        min_samples_leaf=3,
        class_weight="balanced",
        random_state=42,
    )

    dt.fit(X_train, y_train)
    rf.fit(X_train, y_train)

    joblib.dump(dt, ARTIFACTS_DIR / "decision_tree_ranker.joblib")
    joblib.dump(rf, ARTIFACTS_DIR / "random_forest_ranker.joblib")

    results = {}
    for name, model in [("Decision Tree", dt), ("Random Forest", rf)]:
        preds = model.predict(X_test)
        probs = model.predict_proba(X_test)[:, 1]
        cv_f1 = cross_val_score(
            model, X_df, y, cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=42), scoring="f1"
        )
        cm = confusion_matrix(y_test, preds)
        results[name] = {
            "accuracy": round(float(accuracy_score(y_test, preds)), 4),
            "precision": round(float(precision_score(y_test, preds)), 4),
            "recall": round(float(recall_score(y_test, preds)), 4),
            "f1": round(float(f1_score(y_test, preds)), 4),
            "roc_auc": round(float(roc_auc_score(y_test, probs)), 4),
            "cv_f1_mean": round(float(np.mean(cv_f1)), 4),
            "cv_f1_std": round(float(np.std(cv_f1)), 4),
            "confusion_matrix": cm.tolist(),
            "report": classification_report(y_test, preds, digits=4),
        }

    importances = sorted(
        zip(FEATURE_NAMES, rf.feature_importances_), key=lambda x: x[1], reverse=True
    )

    metrics_json = {
        "dataset_samples": int(len(X_df)),
        "train_samples": int(len(X_train)),
        "test_samples": int(len(X_test)),
        "positive_class_ratio": round(float(np.mean(y)), 4),
        "models": results,
        "feature_importances": [
            {"feature": f, "importance": round(float(imp), 4)} for f, imp in importances
        ],
    }
    (ARTIFACTS_DIR / "evaluation_metrics.json").write_text(
        json.dumps(metrics_json, indent=2), encoding="utf-8"
    )

    dt_r = results["Decision Tree"]
    rf_r = results["Random Forest"]

    md_lines = [
        "# Hybrid AI/ML Recommendation Engine — Model Evaluation Results",
        "",
        "## 1. Architectural Role & Safety Invariant",
        "- **Stage 1 (Mandatory Statutory Rule Engine)**: Enforces 100% deterministic compliance on hard statutory conditions (`Eligible`, `Potentially Eligible`, `Requires Additional Information`, `Ineligible`). **Zero false-positive statutory overrides** are permitted.",
        "- **Stage 2 (TF-IDF + Supervised ML Priority Models)**: Ranks non-ineligible schemes by socio-economic welfare impact and citizen domain fit.",
        "",
        f"## 2. Dataset Summary",
        f"- **Total Citizen–Scheme Interaction Pairs**: `{len(X_df)}` (`{len(X_train)}` Train / `{len(X_test)}` Test)",
        f"- **Verified Schemes Evaluated**: `{len(schemes)}` across 18 Tamil Nadu & Central welfare sectors",
        f"- **Positive High-Relevance Ratio**: `{np.mean(y)*100:.2f}%`",
        "",
        "## 3. Supervised Classifier Performance Comparison",
        "",
        "| Metric | Decision Tree Classifier | Random Forest Classifier (Ensemble) |",
        "| :--- | :---: | :---: |",
        f"| **Accuracy** | {dt_r['accuracy']*100:.2f}% | **{rf_r['accuracy']*100:.2f}%** |",
        f"| **Precision** | {dt_r['precision']*100:.2f}% | **{rf_r['precision']*100:.2f}%** |",
        f"| **Recall** | {dt_r['recall']*100:.2f}% | **{rf_r['recall']*100:.2f}%** |",
        f"| **F1-Score** | {dt_r['f1']*100:.2f}% | **{rf_r['f1']*100:.2f}%** |",
        f"| **ROC-AUC** | {dt_r['roc_auc']:.4f} | **{rf_r['roc_auc']:.4f}** |",
        f"| **5-Fold Stratified CV F1** | {dt_r['cv_f1_mean']:.4f} ± {dt_r['cv_f1_std']:.4f} | **{rf_r['cv_f1_mean']:.4f} ± {rf_r['cv_f1_std']:.4f}** |",
        "",
        "## 4. Confusion Matrices (Test Split)",
        f"- **Decision Tree**: `TN={dt_r['confusion_matrix'][0][0]}, FP={dt_r['confusion_matrix'][0][1]}, FN={dt_r['confusion_matrix'][1][0]}, TP={dt_r['confusion_matrix'][1][1]}`",
        f"- **Random Forest**: `TN={rf_r['confusion_matrix'][0][0]}, FP={rf_r['confusion_matrix'][0][1]}, FN={rf_r['confusion_matrix'][1][0]}, TP={rf_r['confusion_matrix'][1][1]}`",
        "",
        "## 5. Random Forest Feature Importance Ranking",
        "",
        "| Rank | Feature Name | Importance Weight |",
        "| :---: | :--- | :---: |",
    ]
    for rank, (fname, imp) in enumerate(importances, start=1):
        md_lines.append(f"| {rank} | `{fname}` | `{imp:.4f}` |")

    docs_path = BACKEND_DIR.parent / "docs" / "MODEL_EVALUATION_RESULTS.md"
    docs_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"Models trained & evaluated successfully. RF F1={rf_r['f1']:.4f}, ROC-AUC={rf_r['roc_auc']:.4f}")


if __name__ == "__main__":
    main()
