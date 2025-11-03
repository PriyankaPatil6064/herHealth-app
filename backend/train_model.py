# backend/train_model.py
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from imblearn.over_sampling import SMOTE
import joblib
import os

# --- CONFIG ---
CSV_PATH = "herHealth dataset.csv"   # place the CSV inside backend/ or adjust path
TARGET = "PCOS_Y/N"
RANDOM_STATE = 42

# --- SAVE PATHS (inside backend folder) --- # NEW
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_MODEL = os.path.join(BASE_DIR, "pcos_model.pkl")
OUTPUT_FEATURES = os.path.join(BASE_DIR, "pcos_features.pkl")
OUTPUT_MEDIANS = os.path.join(BASE_DIR, "pcos_medians.pkl")

# 1) Load & clean column names
df = pd.read_csv(CSV_PATH)
df.columns = df.columns.str.strip()  # remove stray spaces

# verify TARGET exists
if TARGET not in df.columns:
    raise SystemExit(f"Target column '{TARGET}' not found. Columns: {df.columns.tolist()}")

# 2) Drop fully empty columns if any (but don't drop acne etc.)
df = df.loc[:, df.columns.notna()]

# 3) Features and target
X = df.drop(columns=[TARGET])
y = df[TARGET].astype(int)  # ensure numeric

# 4) Basic numeric coercion (convert columns to numeric where possible)
for col in X.columns:
    X[col] = pd.to_numeric(X[col], errors="coerce")

# 5) Fill missing with median later, but compute medians from X now
medians = X.median().to_dict()

# 6) Train-test split (do NOT resample the test set)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
)

# 7) Fill missing values using medians on train & test (to avoid NaNs)
X_train = X_train.fillna(X_train.median())
X_test = X_test.fillna(X_train.median())  # use train median to avoid leakage

# 8) SMOTE oversampling on training set (helps imbalance)
smote = SMOTE(random_state=RANDOM_STATE)
X_res, y_res = smote.fit_resample(X_train, y_train)

print(f"Train before SMOTE: {y_train.value_counts().to_dict()}, after SMOTE: {pd.Series(y_res).value_counts().to_dict()}")

# 9) Train Random Forest
rf = RandomForestClassifier(
    n_estimators=300,
    max_depth=None,
    random_state=RANDOM_STATE,
    class_weight="balanced"
)
rf.fit(X_res, y_res)

# 10) Evaluate on held-out test set
y_pred = rf.predict(X_test)
y_proba = rf.predict_proba(X_test)[:, 1]

print("Confusion Matrix:\n", confusion_matrix(y_test, y_pred))
print("\nClassification Report:\n", classification_report(y_test, y_pred))
try:
    print("ROC-AUC:", roc_auc_score(y_test, y_proba))
except Exception:
    pass

# 11) Save model + metadata (inside backend folder)
joblib.dump(rf, OUTPUT_MODEL)
joblib.dump(list(X.columns), OUTPUT_FEATURES)   # exact feature order
joblib.dump(medians, OUTPUT_MEDIANS)

print(f"\nSaved files: {OUTPUT_MODEL}, {OUTPUT_FEATURES}, {OUTPUT_MEDIANS}")
