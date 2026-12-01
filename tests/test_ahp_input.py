"""Test đọc ma trận AHP sửa trên bảng và giải thích nguyên nhân CR vượt ngưỡng (thuần, không cần CSDL)."""
import numpy as np
import pandas as pd
import pytest

from src.ahp import ahp_weights, can_run_topsis
from src.ahp_input import explain_inconsistency, matrix_from_table, worst_pairs
from src.scoring import CRITERIA

BASE = np.loadtxt("data/ahp/default_matrix.csv", delimiter=",")


def table(matrix=BASE):
    return pd.DataFrame(np.array(matrix, dtype=float), index=CRITERIA, columns=CRITERIA)


def test_unchanged_table_returns_the_base_matrix():
    matrix, errors = matrix_from_table(table(), BASE)
    assert errors == [] and np.allclose(matrix, BASE)


def test_editing_an_upper_cell_sets_the_reciprocal_below():
    t = table()
    t.loc["C1", "C2"] = 9
    matrix, errors = matrix_from_table(t, BASE)
    assert errors == []
    assert matrix[0, 1] == 9 and matrix[1, 0] == pytest.approx(1 / 9)
    assert np.allclose(np.delete(np.delete(matrix, [0, 1], 0), [0, 1], 1), np.delete(np.delete(BASE, [0, 1], 0), [0, 1], 1))


def test_editing_a_lower_cell_updates_the_upper_cell_with_its_reciprocal():
    t = table()
    t.loc["C2", "C1"] = 0.25
    matrix, errors = matrix_from_table(t, BASE)
    assert errors == []
    assert matrix[0, 1] == pytest.approx(4) and matrix[1, 0] == pytest.approx(0.25)


def test_when_both_cells_of_a_pair_change_the_upper_one_wins():
    t = table()
    t.loc["C1", "C2"] = 5
    t.loc["C2", "C1"] = 0.5
    matrix, _ = matrix_from_table(t, BASE)
    assert matrix[0, 1] == 5 and matrix[1, 0] == pytest.approx(0.2)


def test_result_is_always_reciprocal_with_unit_diagonal():
    t = table()
    t.loc["C3", "C7"], t.loc["C8", "C2"] = 3, 0.5
    matrix, errors = matrix_from_table(t, BASE)
    assert errors == [] and np.allclose(matrix * matrix.T, 1) and np.allclose(np.diag(matrix), 1)


def test_diagonal_edit_is_rejected_with_a_clear_reason():
    t = table()
    t.loc["C4", "C4"] = 2
    _, errors = matrix_from_table(t, BASE)
    assert len(errors) == 1 and "đường chéo" in errors[0] and "C4" in errors[0]


@pytest.mark.parametrize("bad", [0, -1, float("nan"), float("inf")])
def test_non_positive_or_blank_cell_names_the_cell(bad):
    t = table()
    t.loc["C1", "C2"] = bad
    _, errors = matrix_from_table(t, BASE)
    assert len(errors) == 1 and "(C1, C2)" in errors[0] and "lớn hơn 0" in errors[0]


def test_bad_lower_cell_names_the_lower_cell():
    t = table()
    t.loc["C2", "C1"] = 0
    _, errors = matrix_from_table(t, BASE)
    assert len(errors) == 1 and "(C2, C1)" in errors[0]


def test_wrong_shape_is_reported():
    _, errors = matrix_from_table(table().iloc[:7], BASE)
    assert errors and "8×8" in errors[0]


def contradictory():
    t = table()
    t.loc["C1", "C2"], t.loc["C2", "C3"], t.loc["C1", "C3"] = 9, 9, 1 / 9
    matrix, errors = matrix_from_table(t, BASE)
    assert errors == []
    return matrix


def test_explanation_names_the_most_contradictory_pairs_and_the_cr():
    matrix = contradictory()
    result = ahp_weights(matrix)
    ok, _ = can_run_topsis(result.cr)
    assert not ok
    message, rows = explain_inconsistency(matrix, result.weights, result.cr)
    assert f"{result.cr:.4f}" in message and "Nguyên nhân" in message and "mâu thuẫn" in message
    assert len(rows) == 3
    assert {r["Cặp"] for r in rows} & {"C1 so với C2", "C2 so với C3", "C1 so với C3"}
    assert rows[0]["Lệch (lần)"] >= rows[1]["Lệch (lần)"] >= rows[2]["Lệch (lần)"] >= 1
    assert rows[0]["Cặp"] in message


def test_worst_pairs_have_unit_deviation_for_a_perfectly_consistent_matrix():
    w = np.array([8, 7, 6, 5, 4, 3, 2, 1], dtype=float)
    consistent = np.outer(w, 1 / w)
    assert all(r["Lệch (lần)"] == pytest.approx(1) for r in worst_pairs(consistent, w / w.sum()))
