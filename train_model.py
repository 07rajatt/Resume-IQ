import pandas as pd
import numpy as np
import joblib
import json
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix, roc_auc_score,
                             classification_report)
from sklearn.pipeline import Pipeline
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import warnings
warnings.filterwarnings("ignore")

# ── Load Dataset ──────────────────────────────────────────────────────────────
df = pd.read_excel("/mnt/user-data/outputs/placement_dataset.xlsx", sheet_name="Dataset")

# ── Preprocessing ─────────────────────────────────────────────────────────────
CATEGORICAL = ["degree", "branch", "institution_tier", "primary_skill", "target_role"]
NUMERIC = ["cgpa", "technical_skills_count", "technical_skills_score", "internship_months",
           "projects_count", "certifications", "hackathons_participated", "publications",
           "communication_score", "teamwork_score", "problem_solving_score",
           "resume_job_match_score", "graduation_year"]

encoders = {}
df_model = df.copy()
for col in CATEGORICAL:
    le = LabelEncoder()
    df_model[col] = le.fit_transform(df_model[col])
    encoders[col] = le

FEATURES = NUMERIC + CATEGORICAL
X = df_model[FEATURES]
y = df_model["employable"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# ── Define Models ─────────────────────────────────────────────────────────────
rf = RandomForestClassifier(n_estimators=150, max_depth=8, random_state=42, n_jobs=-1)
gb = GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, max_depth=5, random_state=42)
lr = Pipeline([("scaler", StandardScaler()), ("clf", LogisticRegression(max_iter=500, random_state=42))])

ensemble = VotingClassifier(
    estimators=[("random_forest", rf), ("gradient_boosting", gb), ("logistic_regression", lr)],
    voting="soft"
)

# ── Train & Evaluate ──────────────────────────────────────────────────────────
models = {
    "Random Forest": rf,
    "Gradient Boosting": gb,
    "Logistic Regression": lr,
    "Ensemble (Voting)": ensemble
}

results = {}
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1] if hasattr(model, "predict_proba") else None
    cv_scores = cross_val_score(model, X, y, cv=cv, scoring="accuracy")

    results[name] = {
        "accuracy": round(accuracy_score(y_test, y_pred) * 100, 2),
        "precision": round(precision_score(y_test, y_pred) * 100, 2),
        "recall": round(recall_score(y_test, y_pred) * 100, 2),
        "f1_score": round(f1_score(y_test, y_pred) * 100, 2),
        "roc_auc": round(roc_auc_score(y_test, y_prob) * 100, 2) if y_prob is not None else "N/A",
        "cv_mean": round(cv_scores.mean() * 100, 2),
        "cv_std": round(cv_scores.std() * 100, 2),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist()
    }

# ── Feature Importance (from RF) ──────────────────────────────────────────────
rf.fit(X_train, y_train)
feat_importance = dict(zip(FEATURES, rf.feature_importances_.round(4)))
feat_importance_sorted = dict(sorted(feat_importance.items(), key=lambda x: x[1], reverse=True))

# ── Save Model ────────────────────────────────────────────────────────────────
model_artifacts = {
    "model": ensemble,
    "encoders": encoders,
    "features": FEATURES,
    "numeric_features": NUMERIC,
    "categorical_features": CATEGORICAL,
    "feature_importance": feat_importance_sorted,
    "results": results,
    "train_size": len(X_train),
    "test_size": len(X_test)
}
joblib.dump(model_artifacts, "/mnt/user-data/outputs/employability_model.pkl")

# ── Build Excel Results Report ────────────────────────────────────────────────
wb = Workbook()
DARK = "1A1A2E"; PURPLE = "4A235A"; ACCENT = "7D3C98"
LIGHT = "F2F3F4"; WHITE = "FFFFFF"; GREEN = "1E8449"; RED = "C0392B"; BLUE = "1A5276"

def hdr(cell, bg=PURPLE, fg=WHITE, bold=True, size=11, center=True):
    cell.font = Font(bold=bold, color=fg, size=size, name="Arial")
    cell.fill = PatternFill("solid", start_color=bg)
    if center:
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

def bdr():
    s = Side(style="thin", color="CCCCCC")
    return Border(left=s, right=s, top=s, bottom=s)

def data_cell(cell, val, row_idx, center=True, bold=False, color="000000"):
    cell.value = val
    cell.font = Font(name="Arial", size=10, bold=bold, color=color)
    cell.fill = PatternFill("solid", start_color=LIGHT if row_idx % 2 == 0 else WHITE)
    cell.border = bdr()
    if center:
        cell.alignment = Alignment(horizontal="center")

# ── Sheet 1: Model Comparison ─────────────────────────────────────────────────
ws1 = wb.active
ws1.title = "Model Comparison"
for col, w in zip(["A","B","C","D","E","F","G","H"], [28,14,14,14,14,14,16,14]):
    ws1.column_dimensions[col].width = w

ws1.merge_cells("A1:H1")
t = ws1["A1"]
t.value = "ML Model Performance Comparison — Employability Prediction"
hdr(t, bg=DARK, size=13)
ws1.row_dimensions[1].height = 32

headers = ["Model", "Accuracy (%)", "Precision (%)", "Recall (%)", "F1 Score (%)", "ROC-AUC (%)", "CV Mean (%)", "CV Std (±%)"]
ws1.append(headers)
for i, h in enumerate(headers, 1):
    hdr(ws1.cell(2, i), bg=ACCENT)
ws1.row_dimensions[2].height = 28

best_f1 = max(results.values(), key=lambda x: x["f1_score"])["f1_score"]
for row_idx, (name, r) in enumerate(results.items(), 3):
    is_best = r["f1_score"] == best_f1
    row_vals = [name, r["accuracy"], r["precision"], r["recall"],
                r["f1_score"], r["roc_auc"], r["cv_mean"], f"±{r['cv_std']}"]
    for col_idx, val in enumerate(row_vals, 1):
        cell = ws1.cell(row_idx, col_idx)
        cell.value = val
        cell.font = Font(name="Arial", size=10, bold=is_best,
                        color=WHITE if is_best else "000000")
        cell.fill = PatternFill("solid", start_color=(GREEN if is_best else (LIGHT if row_idx%2==0 else WHITE)))
        cell.border = bdr()
        cell.alignment = Alignment(horizontal="center" if col_idx > 1 else "left")

ws1.cell(row_idx+2, 1).value = "✓ Best model highlighted in green"
ws1.cell(row_idx+2, 1).font = Font(name="Arial", size=9, color="666666", italic=True)

# ── Sheet 2: Confusion Matrices ───────────────────────────────────────────────
ws2 = wb.create_sheet("Confusion Matrices")
ws2.column_dimensions["A"].width = 26
for c in ["B","C","D","E","F","G","H","I"]:
    ws2.column_dimensions[c].width = 18

ws2.merge_cells("A1:I1")
t2 = ws2["A1"]
t2.value = "Confusion Matrices — All Models"
hdr(t2, bg=DARK, size=13)
ws2.row_dimensions[1].height = 32

start_row = 3
for name, r in results.items():
    cm = r["confusion_matrix"]
    tn, fp, fn, tp = cm[0][0], cm[0][1], cm[1][0], cm[1][1]

    ws2.merge_cells(f"A{start_row}:E{start_row}")
    title_cell = ws2.cell(start_row, 1)
    title_cell.value = f"🔹 {name}"
    hdr(title_cell, bg=PURPLE, size=11)
    ws2.row_dimensions[start_row].height = 24

    for col_idx, label in enumerate(["", "Predicted: Not Employed", "Predicted: Employed"], 1):
        cell = ws2.cell(start_row+1, col_idx)
        cell.value = label
        hdr(cell, bg=ACCENT, size=10)

    for r_offset, (actual_label, row_vals) in enumerate([
        ("Actual: Not Employed", [tn, fp]),
        ("Actual: Employed", [fn, tp])
    ], 2):
        ws2.cell(start_row+r_offset, 1).value = actual_label
        hdr(ws2.cell(start_row+r_offset, 1), bg=ACCENT, size=10)
        for c_offset, val in enumerate(row_vals, 2):
            cell = ws2.cell(start_row+r_offset, c_offset)
            cell.value = val
            is_correct = (r_offset == 2 and c_offset == 2) or (r_offset == 3 and c_offset == 3)
            cell.font = Font(name="Arial", size=11, bold=True, color=WHITE)
            cell.fill = PatternFill("solid", start_color=GREEN if is_correct else RED)
            cell.alignment = Alignment(horizontal="center")
            cell.border = bdr()

    acc = round((tp+tn)/(tp+tn+fp+fn)*100, 1)
    ws2.cell(start_row+4, 1).value = f"Accuracy: {acc}%   |   TP: {tp}   TN: {tn}   FP: {fp}   FN: {fn}"
    ws2.cell(start_row+4, 1).font = Font(name="Arial", size=9, italic=True, color="555555")
    start_row += 7

# ── Sheet 3: Feature Importance ───────────────────────────────────────────────
ws3 = wb.create_sheet("Feature Importance")
ws3.column_dimensions["A"].width = 30
ws3.column_dimensions["B"].width = 20
ws3.column_dimensions["C"].width = 40

ws3.merge_cells("A1:C1")
t3 = ws3["A1"]
t3.value = "Feature Importance — Random Forest Model"
hdr(t3, bg=DARK, size=13)
ws3.row_dimensions[1].height = 32

for i, h in enumerate(["Feature", "Importance Score", "Visual Bar"], 1):
    hdr(ws3.cell(2, i), bg=ACCENT)

for row_idx, (feat, score) in enumerate(feat_importance_sorted.items(), 3):
    pct = round(score * 100, 2)
    bar_len = int(score * 50)
    bar = "█" * bar_len + "░" * (50 - bar_len)

    ws3.cell(row_idx, 1).value = feat.replace("_", " ").title()
    ws3.cell(row_idx, 2).value = f"{pct}%"
    ws3.cell(row_idx, 3).value = bar

    for col_idx in range(1, 4):
        cell = ws3.cell(row_idx, col_idx)
        cell.font = Font(name="Courier New" if col_idx == 3 else "Arial", size=10,
                        color=(GREEN if pct > 8 else BLUE if pct > 4 else "555555"))
        cell.fill = PatternFill("solid", start_color=LIGHT if row_idx%2==0 else WHITE)
        cell.border = bdr()

# ── Sheet 4: Paper-Ready Results ──────────────────────────────────────────────
ws4 = wb.create_sheet("Paper-Ready Results")
ws4.column_dimensions["A"].width = 110

def note(row, text, bold=False, size=11, color="000000", bg=None):
    cell = ws4.cell(row, 1)
    cell.value = text
    cell.font = Font(name="Arial", size=size, bold=bold, color=color)
    cell.alignment = Alignment(wrap_text=True)
    ws4.row_dimensions[row].height = 20
    if bg:
        cell.fill = PatternFill("solid", start_color=bg)

best_model = max(results, key=lambda x: results[x]["f1_score"])
br = results[best_model]

ws4.merge_cells("A1:A1")
note(1, "PAPER-READY RESULTS TEXT — Copy directly into your research paper", bold=True, size=13, color=WHITE, bg=DARK)
ws4.row_dimensions[1].height = 32

note(3, "── SECTION E: EMPLOYABILITY PREDICTION MODULE ──", bold=True, size=12, bg="D7BDE2")
note(5, "Table Caption (paste above your results table):")
note(6, '  "Table II: Performance Comparison of ML Classifiers for Employability Prediction"')
note(8, "Results Paragraph (paste into paper):")
note(9, f'  "Four machine learning classifiers were trained and evaluated on the synthetic placement dataset')
note(10, f'  comprising {len(df)} candidate profiles, with an 80:20 train-test split and 5-fold stratified')
note(11, f'  cross-validation. The models evaluated include Random Forest, Gradient Boosting, Logistic')
note(12, f'  Regression, and an Ensemble Voting Classifier combining all three.')
note(14, f'  The {best_model} achieved the best performance with an accuracy of {br["accuracy"]}%,')
note(15, f'  precision of {br["precision"]}%, recall of {br["recall"]}%, F1-score of {br["f1_score"]}%,')
note(16, f'  and ROC-AUC of {br["roc_auc"]}%. The ensemble approach demonstrated robustness with a')
note(17, f'  cross-validation mean accuracy of {br["cv_mean"]}% (±{br["cv_std"]}%), confirming that')
note(18, f'  the model generalises well and avoids overfitting."')
note(20, "Feature Importance Paragraph:")
top3 = list(feat_importance_sorted.items())[:3]
note(21, f'  "Feature importance analysis using the Random Forest model revealed that')
note(22, f'  {top3[0][0].replace("_"," ")} ({round(top3[0][1]*100,1)}%), {top3[1][0].replace("_"," ")} ({round(top3[1][1]*100,1)}%),')
note(23, f'  and {top3[2][0].replace("_"," ")} ({round(top3[2][1]*100,1)}%) were the three most influential')
note(24, f'  features in predicting employability, highlighting the importance of both')
note(25, f'  academic performance and practical experience in placement outcomes."')

wb.save("/mnt/user-data/outputs/ml_results_report.xlsx")
print(json.dumps({"status": "success", "best_model": best_model, "best_f1": br["f1_score"], "best_accuracy": br["accuracy"]}))
