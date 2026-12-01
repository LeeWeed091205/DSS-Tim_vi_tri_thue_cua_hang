"""Test độ lệch hai phía và dựng ma trận quyết định."""
import numpy as np
import pandas as pd
import pytest

from src.scoring import BENEFIT, COST, CRITERIA, KINDS, build_matrix, deviation


def sites(**over):
    base = {"gia_thue_tr": [30.0, 12.0, 25.0], "dien_tich_m2": [60.0, 80.0, 100.0],
            "C3": [3, 4, 5], "C4": [2, 3, 4], "C5": [1, 0, 2], "C6": [4, 5, 3], "C7": [1, 2, 3], "C8": [3, 4, 5]}
    base.update(over)
    return pd.DataFrame(base, index=["a", "b", "c"])


def test_deviation_is_zero_when_exact():
    assert deviation(25, 25) == 0.0
    assert deviation(60.0, 60) == 0.0


def test_deviation_two_sided_symmetric():
    assert deviation(30, 25) == pytest.approx(0.2)
    assert deviation(20, 25) == pytest.approx(0.2)
    # cùng tỷ lệ lệch ở hai phía cho cùng d
    assert deviation(125, 100) == pytest.approx(deviation(75, 100))


def test_deviation_matches_design_example():
    # DESIGN: gia_mong_muon = 25 -> gia 30 cho C1 = 0,20; gia 12 cho C1 = 0,52
    assert deviation(30, 25) == pytest.approx(0.20)
    assert deviation(12, 25) == pytest.approx(0.52)


def test_deviation_accepts_series_and_array():
    s = pd.Series([30.0, 20.0, 25.0], index=["x", "y", "z"])
    out = deviation(s, 25)
    assert list(out.index) == ["x", "y", "z"]
    assert out.tolist() == pytest.approx([0.2, 0.2, 0.0])
    assert deviation(np.array([30, 20]), 25).tolist() == pytest.approx([0.2, 0.2])


@pytest.mark.parametrize("bad", [0, -1, -0.5, float("nan"), float("inf"), "abc", None, True, [1]])
def test_deviation_rejects_bad_parameter(bad):
    with pytest.raises(ValueError):
        deviation(10, bad)


def test_deviation_rejects_non_numeric_values():
    with pytest.raises(ValueError):
        deviation(pd.Series(["a", "b"]), 10)
    with pytest.raises(ValueError):
        deviation("abc", 10)


def test_error_message_names_the_parameter():
    with pytest.raises(ValueError, match=r"P\*"):
        build_matrix(sites(), 0, 80)
    with pytest.raises(ValueError, match=r"A\*"):
        build_matrix(sites(), 25, "abc")


def test_criteria_kinds_follow_design():
    assert CRITERIA == ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"]
    assert COST == ["C1", "C2", "C5"]
    assert BENEFIT == ["C3", "C4", "C6", "C7", "C8"]
    assert KINDS["C6"] == "benefit" and KINDS["C5"] == "cost"


def test_build_matrix_has_eight_columns_and_all_sites():
    df = sites()
    m = build_matrix(df, 25, 80)
    assert list(m.columns) == CRITERIA
    assert list(m.index) == ["a", "b", "c"]
    assert m["C1"].tolist() == pytest.approx([0.2, 0.52, 0.0])
    assert m["C2"].tolist() == pytest.approx([0.25, 0.0, 0.25])
    assert m["C5"].tolist() == [1, 0, 2]


def test_build_matrix_does_not_modify_raw_columns():
    df = sites()
    before = df.copy(deep=True)
    build_matrix(df, 25, 80)
    pd.testing.assert_frame_equal(df, before)


def test_no_site_is_dropped_even_when_far_from_need():
    m = build_matrix(sites(gia_thue_tr=[500.0, 1.0, 25.0]), 25, 80)
    assert len(m) == 3


def test_build_matrix_rejects_missing_column_and_missing_value():
    with pytest.raises(ValueError, match="thiếu cột"):
        build_matrix(sites().drop(columns=["C6"]), 25, 80)
    with pytest.raises(ValueError, match="thiếu"):
        build_matrix(sites(C4=[2, None, 4]), 25, 80)
