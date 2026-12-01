"""Test TOPSIS: đối chiếu bộ tính tay/phân số, ca biên và tích hợp với build_matrix."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.scoring import CRITERIA, KINDS, build_matrix
from src.topsis import TIE_SCORE, topsis

REF = json.loads((Path(__file__).parent / "fixtures" / "topsis_reference.json").read_text(encoding="utf-8"))
TOL = 1e-6


def test_matches_reference_step_by_step():
    result, d = topsis(np.array(REF["matrix"], dtype=float), REF["weights"], REF["kinds"], return_details=True)
    np.testing.assert_allclose(d["normalized"], REF["normalized"], atol=TOL)
    np.testing.assert_allclose(d["weighted"], REF["weighted"], atol=TOL)
    np.testing.assert_allclose(d["a_plus"], REF["a_plus"], atol=TOL)
    np.testing.assert_allclose(d["a_minus"], REF["a_minus"], atol=TOL)
    np.testing.assert_allclose(result["d_plus"], REF["d_plus"], atol=TOL)
    np.testing.assert_allclose(result["d_minus"], REF["d_minus"], atol=TOL)
    np.testing.assert_allclose(result["score"], REF["score"], atol=TOL)
    assert result["rank"].tolist() == REF["rank"]


def test_scores_are_in_unit_interval_and_keep_dataframe_index():
    df = pd.DataFrame(REF["matrix"], index=REF["phuong_an"])
    result = topsis(df, REF["weights"], REF["kinds"])
    assert list(result.index) == REF["phuong_an"]
    assert result["score"].between(0, 1).all()


def test_swapping_benefit_and_cost_reverses_order_on_one_criterion():
    x = [[1.0], [2.0], [3.0]]
    benefit = topsis(x, [1.0], ["benefit"])
    cost = topsis(x, [1.0], ["cost"])
    assert benefit["rank"].tolist() == [3, 2, 1]
    assert cost["rank"].tolist() == [1, 2, 3]
    assert benefit["score"].tolist() == pytest.approx([0.0, 0.5, 1.0])


def test_accepts_database_kind_names():
    a = topsis(REF["matrix"], REF["weights"], REF["kinds"])
    names = [{"cost": "Chi_phi", "benefit": "Loi_ich"}[k] for k in REF["kinds"]]
    b = topsis(REF["matrix"], REF["weights"], names)
    pd.testing.assert_frame_equal(a, b)


def test_constant_column_does_not_divide_by_zero_and_contributes_nothing():
    x = np.array([[0.0, 1.0], [0.0, 2.0], [0.0, 3.0]])  # cột 1: chuẩn bằng 0
    with_zero_col = topsis(x, [0.5, 0.5], ["cost", "benefit"])
    only_second = topsis(x[:, 1:], [1.0], ["benefit"])
    assert np.isfinite(with_zero_col["score"]).all()
    assert with_zero_col["rank"].tolist() == only_second["rank"].tolist()


def test_equal_nonzero_column_does_not_discriminate():
    x = np.array([[5.0, 1.0], [5.0, 2.0], [5.0, 3.0]])
    result = topsis(x, [0.5, 0.5], ["cost", "benefit"])
    assert result["rank"].tolist() == [3, 2, 1]


def test_all_identical_alternatives_get_tie_score():
    x = np.array([[0.0, 0.0], [0.0, 0.0]])  # mọi độ lệch bằng 0, D+ + D- = 0
    result = topsis(x, [0.5, 0.5], ["cost", "cost"])
    assert result["score"].tolist() == [TIE_SCORE, TIE_SCORE]
    assert result["rank"].tolist() == [1, 1]
    y = np.array([[3.0, 4.0], [3.0, 4.0], [3.0, 4.0]])
    assert topsis(y, [0.5, 0.5], ["benefit", "cost"])["score"].tolist() == [TIE_SCORE] * 3


def test_single_alternative_returns_it_without_score():
    result = topsis(pd.DataFrame([[1.0, 2.0]], index=["only"]), [0.5, 0.5], ["benefit", "cost"])
    assert list(result.index) == ["only"]
    assert result["rank"].tolist() == [1]
    assert result["score"].iloc[0] is None


@pytest.mark.parametrize("weights", [[0.5, 0.4], [0.5, 0.6], [1.0, 0.0], [-0.5, 1.5], [float("nan"), 1.0],
                                     [1.0], "ab", [0.5, 0.5, 0.0]])
def test_invalid_weights_are_rejected(weights):
    with pytest.raises(ValueError):
        topsis([[1.0, 2.0], [2.0, 1.0]], weights, ["benefit", "cost"])


@pytest.mark.parametrize("kinds", [["benefit"], ["benefit", "xyz"], ["benefit", "cost", "cost"]])
def test_invalid_kinds_are_rejected(kinds):
    with pytest.raises(ValueError):
        topsis([[1.0, 2.0], [2.0, 1.0]], [0.5, 0.5], kinds)


@pytest.mark.parametrize("matrix", [[[1.0, float("nan")], [2.0, 1.0]], [[1.0, "a"], [2.0, 1.0]], [], [1.0, 2.0]])
def test_invalid_matrix_is_rejected(matrix):
    with pytest.raises(ValueError):
        topsis(matrix, [0.5, 0.5], ["benefit", "cost"])


def test_pipeline_build_matrix_then_topsis():
    df = pd.DataFrame({
        "gia_thue_tr": [25.0, 40.0, 12.0], "dien_tich_m2": [80.0, 80.0, 30.0],
        "C3": [4, 4, 2], "C4": [4, 3, 2], "C5": [1, 1, 4], "C6": [3, 3, 0], "C7": [3, 3, 1], "C8": [4, 4, 2]},
        index=["dung_nhu_cau", "dat", "re_nho"])
    matrix = build_matrix(df, 25, 80)
    weights = [0.125] * 8
    result = topsis(matrix, weights, [KINDS[c] for c in CRITERIA])
    assert list(result.index) == ["dung_nhu_cau", "dat", "re_nho"]
    assert result.loc["dung_nhu_cau", "rank"] == 1
    assert result["score"].between(0, 1).all()


def test_changing_need_parameter_can_change_the_winner():
    df = pd.DataFrame({
        "gia_thue_tr": [22.0, 30.0], "dien_tich_m2": [70.0, 70.0],
        "C3": [3, 3], "C4": [3, 3], "C5": [2, 2], "C6": [2, 2], "C7": [3, 3], "C8": [3, 3]}, index=["r", "d"])
    kinds = [KINDS[c] for c in CRITERIA]
    low = topsis(build_matrix(df, 22, 70), [0.125] * 8, kinds)
    high = topsis(build_matrix(df, 30, 70), [0.125] * 8, kinds)
    assert low["rank"].idxmin() == "r"
    assert high["rank"].idxmin() == "d"
