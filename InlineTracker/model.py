from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from seed_data import SEED

THRESHOLD = 0.6


def build():
    return Pipeline([
        ("tfidf", TfidfVectorizer()),
        ("clf", LogisticRegression(max_iter=1000)),
    ])


def train(examples):
    texts = [text for text, _ in examples]
    labels = [label for _, label in examples]
    model = build()
    model.fit(texts, labels)
    return model


def predict(model, description):
    probs = model.predict_proba([description])[0]
    best = probs.argmax()
    return model.classes_[best], probs[best]
