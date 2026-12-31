import numpy as np

from scio.metrics import choose_threshold, mae, wape


def test_wape_and_mae():
    actual = np.array([10.0, 0.0, 30.0])
    predicted = np.array([12.0, 1.0, 27.0])
    assert mae(actual, predicted) == 2.0
    assert wape(actual, predicted) == 6.0 / 40.0


def test_threshold_separates_obvious_scores():
    y = np.array([0, 0, 0, 1, 1, 1])
    scores = np.array([0.1, 0.2, 0.2, 0.8, 0.9, 0.7])
    threshold = choose_threshold(y, scores)
    assert 0.2 < threshold <= 0.8
