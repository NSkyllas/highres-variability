import numpy as np

from src.highres_variability.robustness import block_weights, moments


def test_block_sample():
    w = block_weights(7, 3, 8)
    np.testing.assert_array_equal(w.sum(axis=1), 7)
    np.testing.assert_array_equal(block_weights(7, 3, 8), w)
    x = np.arange(14).reshape(7, 2).astype(float)
    means, sds = moments(x, w)
    for i, row in enumerate(w):
        sample = np.repeat(x, row.astype(int), axis=0)
        np.testing.assert_allclose(means[i], sample.mean(axis=0))
        np.testing.assert_allclose(sds[i], sample.std(axis=0, ddof=1))
