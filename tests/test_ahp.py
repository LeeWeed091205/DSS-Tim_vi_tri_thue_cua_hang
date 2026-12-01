"""Test AHP: trọng số, λmax, CI, CR, kiểm ma trận, gộp ý kiến và cổng CR."""
import numpy as np
import pytest

from src.ahp import RI, aggregate_matrices, ahp_weights, can_run_topsis, consistency_ratio


def consistent(w):
    w = np.asarray(w, dtype=float)
    return w[:, None] / w[None, :]


def test_identity_matrix_gives_equal_weights_and_zero_cr():
    r = ahp_weights(np.ones((8, 8)))
    np.testing.assert_allclose(r.weights, [0.125] * 8, atol=1e-9)
    assert r.lambda_max == pytest.approx(8.0)
    assert r.ci == pytest.approx(0.0, abs=1e-9)
    assert r.cr == pytest.approx(0.0, abs=1e-9)


def test_three_by_three_consistent_hand_computed():
    # a = w_i / w_j với w = (4, 2, 1)/7 -> trọng số 4/7, 2/7, 1/7; λmax = 3
    r = ahp_weights([[1, 2, 4], [1 / 2, 1, 2], [1 / 4, 1 / 2, 1]])
    np.testing.assert_allclose(r.weights, [4 / 7, 2 / 7, 1 / 7], atol=1e-9)
    assert r.lambda_max == pytest.approx(3.0)
    assert r.cr == pytest.approx(0.0, abs=1e-9)


def test_three_by_three_inconsistent_matches_power_iteration():
    m = np.array([[1, 3, 5], [1 / 3, 1, 3], [1 / 5, 1 / 3, 1]])
    v = np.ones(3)
    for _ in range(200):  # lặp lũy thừa: cách tính độc lập với np.linalg.eig
        v = m @ v
        v = v / v.sum()
    lam = float((m @ v / v).mean())
    r = ahp_weights(m)
    np.testing.assert_allclose(r.weights, v, atol=1e-9)
    assert r.lambda_max == pytest.approx(lam, abs=1e-9)
    assert r.ci == pytest.approx((lam - 3) / 2, abs=1e-9)
    assert r.cr == pytest.approx(r.ci / 0.58, abs=1e-9)
    assert 0 < r.cr < 0.10


def test_eight_by_eight_perfectly_consistent_recovers_weights():
    w = np.array([5, 4, 3, 3, 2, 2, 1, 1], dtype=float)
    w = w / w.sum()
    r = ahp_weights(consistent(w))
    np.testing.assert_allclose(r.weights, w, atol=1e-9)
    assert r.weights.sum() == pytest.approx(1.0)
    assert (r.weights > 0).all()
    assert r.cr == pytest.approx(0.0, abs=1e-9)


def test_ri_for_eight_criteria_is_1_41():
    assert RI[8] == 1.41
    m = consistent([1, 2, 3, 4, 5, 6, 7, 8]).copy()
    m[0, 7], m[7, 0] = 9.0, 1 / 9  # phá nhất quán một cặp
    r = ahp_weights(m)
    assert r.ci > 0
    assert r.cr == pytest.approx(r.ci / 1.41)
    assert consistency_ratio(m) == pytest.approx(r.cr)


def test_two_by_two_has_zero_cr():
    r = ahp_weights([[1, 3], [1 / 3, 1]])
    np.testing.assert_allclose(r.weights, [0.75, 0.25], atol=1e-9)
    assert r.cr == 0.0


def test_cyclic_preferences_have_high_cr():
    m = [[1, 9, 1 / 9], [1 / 9, 1, 9], [9, 1 / 9, 1]]
    r = ahp_weights(m)
    assert r.cr > 0.10
    ok, msg = can_run_topsis(r.cr)
    assert not ok and "chưa nhất quán" in msg


@pytest.mark.parametrize("bad", [
    [[1, 2], [2, 1]],                      # không nghịch đảo
    [[2, 1], [1, 2]],                      # đường chéo khác 1
    [[1, 2, 3], [0.5, 1, 2]],              # không vuông
    [[1, -2], [-0.5, 1]],                  # ô âm
    [[1, 0], [0, 1]],                      # ô bằng 0
    [[1, float("nan")], [float("nan"), 1]],
    [[1, "a"], ["b", 1]],
    [],
    [1, 2, 3],
])
def test_invalid_matrix_is_rejected(bad):
    with pytest.raises(ValueError):
        ahp_weights(bad)


def test_reciprocal_error_message_names_the_cell():
    with pytest.raises(ValueError, match="nghịch đảo"):
        ahp_weights([[1, 2, 4], [0.5, 1, 2], [0.2, 0.5, 1]])


def test_can_run_topsis_threshold():
    assert can_run_topsis(0.0) == (True, "")
    assert can_run_topsis(0.10) == (True, "")
    ok, msg = can_run_topsis(0.1001)
    assert not ok and "chưa nhất quán" in msg
    for bad in (float("nan"), float("inf"), None, "0.05", True):
        assert can_run_topsis(bad)[0] is False


def test_aggregate_single_matrix_returns_same():
    m = consistent([3, 2, 1])
    np.testing.assert_allclose(aggregate_matrices([m]), m, atol=1e-12)


def test_aggregate_uses_geometric_mean_and_stays_reciprocal():
    a = np.array([[1, 2, 8], [1 / 2, 1, 4], [1 / 8, 1 / 4, 1]])
    b = np.array([[1, 8, 2], [1 / 8, 1, 1 / 4], [1 / 2, 4, 1]])
    g = aggregate_matrices([a, b])
    assert g[0, 1] == pytest.approx(4.0)   # sqrt(2 * 8)
    assert g[0, 2] == pytest.approx(4.0)   # sqrt(8 * 2)
    np.testing.assert_allclose(g * g.T, np.ones((3, 3)), atol=1e-9)
    np.testing.assert_allclose(np.diag(g), 1.0)
    ahp_weights(g)  # ma trận gộp vẫn hợp lệ


def test_aggregate_rejects_empty_and_mismatched_sizes():
    with pytest.raises(ValueError):
        aggregate_matrices([])
    with pytest.raises(ValueError):
        aggregate_matrices([np.ones((2, 2)), np.ones((3, 3))])
