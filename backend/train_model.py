"""Train the fake review detector (TF-IDF + Logistic Regression).
Data: Salminen et al. Fake Reviews Dataset (CG = computer-generated fake, OR = original)."""
import joblib, pandas as pd, sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

df = pd.read_csv("Dataset/reviews.csv").dropna().drop_duplicates("text_")
X_train, X_test, y_train, y_test = train_test_split(
    df.text_, (df.label == "CG").astype(int), test_size=0.2, random_state=42, stratify=df.label)
model = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), max_features=40000, sublinear_tf=True),
                      LogisticRegression(C=5, max_iter=1000))
model.fit(X_train, y_train)
pred = model.predict(X_test)
report = f"Test accuracy: {accuracy_score(y_test, pred):.4f}  (scikit-learn {sklearn.__version__})\n" + \
    classification_report(y_test, pred, target_names=["Real", "Fake"])
print(report)
open("saved_models/metrics.txt", "w").write(report)
joblib.dump(model, "saved_models/fake_review_model.pkl", compress=3)
