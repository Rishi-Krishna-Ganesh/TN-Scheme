# Hybrid AI/ML Recommendation Engine — Model Evaluation Results

## 1. Architectural Role & Safety Invariant
- **Stage 1 (Mandatory Statutory Rule Engine)**: Enforces 100% deterministic compliance on hard statutory conditions (`Eligible`, `Potentially Eligible`, `Requires Additional Information`, `Ineligible`). **Zero false-positive statutory overrides** are permitted.
- **Stage 2 (TF-IDF + Supervised ML Priority Models)**: Ranks non-ineligible schemes by socio-economic welfare impact and citizen domain fit.

## 2. Dataset Summary
- **Total Citizen–Scheme Interaction Pairs**: `8000` (`6000` Train / `2000` Test)
- **Verified Schemes Evaluated**: `70` across 18 Tamil Nadu & Central welfare sectors
- **Positive High-Relevance Ratio**: `16.59%`

## 3. Supervised Classifier Performance Comparison

| Metric | Decision Tree Classifier | Random Forest Classifier (Ensemble) |
| :--- | :---: | :---: |
| **Accuracy** | 89.45% | **92.70%** |
| **Precision** | 71.38% | **71.63%** |
| **Recall** | 60.84% | **92.77%** |
| **F1-Score** | 65.69% | **80.84%** |
| **ROC-AUC** | 0.9109 | **0.9761** |
| **5-Fold Stratified CV F1** | 0.6948 ± 0.0348 | **0.8065 ± 0.0201** |

## 4. Confusion Matrices (Test Split)
- **Decision Tree**: `TN=1587, FP=81, FN=130, TP=202`
- **Random Forest**: `TN=1546, FP=122, FN=24, TP=308`

## 5. Random Forest Feature Importance Ranking

| Rank | Feature Name | Importance Weight |
| :---: | :--- | :---: |
| 1 | `tfidf_cosine_sim` | `0.2505` |
| 2 | `income_ratio` | `0.1938` |
| 3 | `rule_specificity_count` | `0.1009` |
| 4 | `subsidy_log_norm` | `0.0984` |
| 5 | `farmer_alignment` | `0.0967` |
| 6 | `is_rural_match` | `0.0580` |
| 7 | `age_norm` | `0.0453` |
| 8 | `land_alignment` | `0.0415` |
| 9 | `community_specific_match` | `0.0364` |
| 10 | `education_scholarship_alignment` | `0.0225` |
| 11 | `senior_citizen_alignment` | `0.0158` |
| 12 | `women_empowerment_alignment` | `0.0118` |
| 13 | `disability_alignment` | `0.0108` |
| 14 | `unemployed_skill_alignment` | `0.0103` |
| 15 | `is_regional_district_scheme` | `0.0040` |
| 16 | `housing_need_alignment` | `0.0033` |
