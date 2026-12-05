from collections import Counter

import numpy as np
from sklearn.model_selection import cross_val_predict

import db
import model

conn = db.connect()
examples = model.SEED + db.labeled_examples(conn)
conn.close()

texts = [t for t, _ in examples]
labels = [l for _, l in examples]

folds = min(5, min(Counter(labels).values()))
if folds < 2:
    raise SystemExit("Need at least 2 examples in every category to evaluate.")

probs = cross_val_predict(model.build(), texts, labels, cv=folds,
                          method="predict_proba")
classes = np.array(sorted(set(labels)))
pred = classes[probs.argmax(axis=1)]
conf = probs.max(axis=1)
correct = pred == np.array(labels)

print(f"{len(labels)} examples, {folds}-fold cross-validation")
print(f"Overall accuracy: {correct.mean():.2f}\n")
print("threshold  handled-without-asking  accuracy-when-trusted")
for t in (0.4, 0.5, 0.6, 0.7, 0.8):
    mask = conf >= t
    if mask.any():
        print(f"{t:>9.1f}  {mask.mean():>22.0%}  {correct[mask].mean():>21.2f}")
    else:
        print(f"{t:>9.1f}  {0:>22.0%}  {'n/a':>21}")