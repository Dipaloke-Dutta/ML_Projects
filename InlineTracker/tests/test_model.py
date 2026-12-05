import model


def test_predict_returns_known_category_and_valid_confidence():
    m = model.train(model.SEED)
    category, confidence = model.predict(m, "Uber to office")
    assert category in {"Transport", "Food", "Bills"}
    assert 0.0 <= confidence <= 1.0


def test_model_learns_from_a_correction():
    m = model.train(model.SEED + [("Icecream cone", "Food")])
    category, _ = model.predict(m, "Icecream sundae")
    assert category == "Food"