"""Download, clean, explore, train and save the dropout model. Run: python train.py"""
import json
from pathlib import Path

import joblib
import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from sklearn.model_selection import cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path.cwd()
DATA, MODELS, PLOTS = ROOT / "dataset", ROOT / "models", ROOT / "eda"
for folder in (DATA, MODELS, PLOTS):
    folder.mkdir(exist_ok=True)

COLUMNS = {
    "course": "course",
    "daytime/evening attendance": "daytime_attendance",
    "previous qualification (grade)": "previous_grade",
    "admission grade": "admission_grade",
    "age at enrollment": "age",
    "scholarship holder": "scholarship_holder",
    "tuition fees up to date": "fees_up_to_date",
    "debtor": "debtor",
    "curricular units 1st sem (enrolled)": "units_enrolled",
    "curricular units 1st sem (evaluations)": "units_evaluations",
    "curricular units 1st sem (approved)": "units_approved",
    "curricular units 1st sem (grade)": "sem1_grade",
    "target": "target",
}

# 1. Load: use dataset/data.csv if you downloaded it manually, else fetch from UCI
if (DATA / "data.csv").exists():
    df = pd.read_csv(DATA / "data.csv", sep=";", encoding="utf-8-sig")
else:
    from ucimlrepo import fetch_ucirepo
    data = fetch_ucirepo(id=697)
    df = pd.concat([data.data.features, data.data.targets], axis=1)

# 2. Clean
df.columns = [" ".join(c.split()).lower() for c in df.columns]
print("Raw shape:", df.shape, "| Missing:", df.isna().sum().sum(),
      "| Duplicates:", df.duplicated().sum())
df = df.drop_duplicates()[list(COLUMNS)].rename(columns=COLUMNS)
df = df[df["target"].isin(["Dropout", "Graduate"])].copy()
df["target"] = (df["target"] == "Dropout").astype(int)
assert df["sem1_grade"].between(0, 20).all()
assert df["admission_grade"].between(0, 200).all()
df.to_csv(DATA / "dataset.csv", index=False)

# 3. Split (before EDA, so the test set stays unseen)
train, test = train_test_split(df, test_size=0.2, random_state=42, stratify=df["target"])
X_train, y_train = train.drop(columns="target"), train["target"]
X_test, y_test = test.drop(columns="target"), test["target"]

# 4. EDA on training data
print("\nShape:", df.shape, "\n", train.describe().T.round(2))
print("\nTarget share:\n", train["target"].value_counts(normalize=True).round(3))
print("\nCorrelation with dropout:\n",
      train.drop(columns="course").corr()["target"].sort_values().round(2))
train["target"].value_counts().plot.bar(title="Target (1 = Dropout)")
plt.tight_layout(); plt.savefig(PLOTS / "target.png"); plt.show(); plt.close()
train.hist(figsize=(14, 10), bins=20)
plt.tight_layout(); plt.savefig(PLOTS / "distributions.png"); plt.show(); plt.close()
corr = train.drop(columns="course").corr()
plt.figure(figsize=(9, 8)); plt.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
plt.xticks(range(len(corr)), corr.columns, rotation=90)
plt.yticks(range(len(corr)), corr.columns); plt.colorbar()
plt.tight_layout(); plt.savefig(PLOTS / "correlation.png"); plt.show(); plt.close()

# 5. Compare models with 5-fold cross-validation (training data only)
def build(model, columns):
    numeric = [c for c in columns if c != "course"]
    prep = ColumnTransformer([
        ("course", OneHotEncoder(handle_unknown="ignore"), ["course"]),
        ("num", StandardScaler(), numeric),
    ])
    return Pipeline([("prep", prep), ("model", model)])

models = {
    "LogisticRegression": LogisticRegression(max_iter=2000),
    "RandomForest": RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=42),
    "GradientBoosting": GradientBoostingClassifier(random_state=42),
}
scores = {}
print("\nModel comparison (ROC-AUC)")
for name, model in models.items():
    cv = cross_validate(build(model, X_train.columns), X_train, y_train, cv=5,
                        scoring="roc_auc", return_train_score=True)
    scores[name] = cv["test_score"].mean()
    print(f"{name:20s} train={cv['train_score'].mean():.3f} validation={scores[name]:.3f}")

# 6. Final evaluation and leakage check
best = max(scores, key=scores.get)
pipeline = build(models[best], X_train.columns).fit(X_train, y_train)
print("\nBest model:", best)
print("Test ROC-AUC:", round(roc_auc_score(y_test, pipeline.predict_proba(X_test)[:, 1]), 3))
print(confusion_matrix(y_test, pipeline.predict(X_test)))
print(classification_report(y_test, pipeline.predict(X_test), target_names=["Graduate", "Dropout"]))

reduced = [c for c in X_train.columns if c not in ("fees_up_to_date", "debtor")]
score = cross_validate(build(models[best], reduced), X_train[reduced], y_train,
                       cv=5, scoring="roc_auc")["test_score"].mean()
print(f"Validation ROC-AUC without fee/debtor columns: {score:.3f}")

# 7. Save (preprocessing is inside the pipeline, so one model file is enough)
joblib.dump(pipeline, MODELS / "model.pkl")
courses = sorted(int(c) for c in X_train["course"].unique())
(MODELS / "metadata.json").write_text(json.dumps({"model": best, "courses": courses}))

loaded = joblib.load(MODELS / "model.pkl")
sample = X_test.iloc[[0]]
print("\nSample input:", sample.to_dict("records")[0])
print("Dropout probability:", round(float(loaded.predict_proba(sample)[0, 1]), 3),
      "| Actual:", int(y_test.iloc[0]))
