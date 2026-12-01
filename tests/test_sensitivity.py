"""Test phân tích độ nhạy (thuần, không cần CSDL): kịch bản, so sánh hạng, ca biên."""
import pandas as pd
import pytest

from src.scoring import CRITERIA
from src.sensitivity import (
    WHAT_IF, default_scenarios, prioritize, rank_changes, run_scenarios,
)

# C1, C2 giống nhau ở mọi mặt bằng và C4, C6–C8 hằng số, nên chỉ C3 (lợi ích) và C5 (chi phí) phân biệt được
INPUTS = pd.DataFrame(
    {"gia_thue_tr": [25.0] * 3, "dien_tich_m2": [100.0] * 3, "C3": [5, 3, 1], "C4": [3] * 3, "C5": [5, 3, 1],
     "C6": [3] * 3, "C7": [3] * 3, "C8": [3] * 3}, index=["X", "Y", "Z"])
BASE = {"C1": .05, "C2": .05, "C3": .5, "C4": .1, "C5": .1, "C6": .1, "C7": .05, "C8": .05}
C5_HEAVY = {"C1": .05, "C2": .05, "C3": .1, "C4": .1, "C5": .5, "C6": .1, "C7": .05, "C8": .05}


def same_scenario(**over):
    return {"name": "không đổi", "kind": "weights", "weights": None, "p_star": 25.0, "a_star": 100.0, "factor": "", **over}


def test_scenario_that_changes_nothing_gives_the_base_ranking_and_no_changes():
    out = run_scenarios(INPUTS, BASE, 25.0, 100.0, [same_scenario()])
    result = out["scenarios"][0]
    pd.testing.assert_series_equal(result["ranking"]["rank"], out["base"]["rank"])
    assert result["changes"].empty and list(result["changes"].columns) == ["hang_goc", "hang_moi", "doi", "yeu_to"]


def test_changing_weights_changes_ranks_as_expected_on_a_small_example():
    out = run_scenarios(INPUTS, BASE, 25.0, 100.0,
                        [same_scenario(name="C5 nặng", weights=C5_HEAVY, factor="đổi trọng số C5")])
    assert out["base"]["rank"].to_dict() == {"X": 1, "Y": 2, "Z": 3}
    assert out["scenarios"][0]["ranking"]["rank"].to_dict() == {"X": 3, "Y": 2, "Z": 1}
    changes = out["scenarios"][0]["changes"]
    assert set(changes.index) == {"X", "Z"}  # Y giữ hạng 2 nên không có trong danh sách đổi hạng
    assert changes.loc["X", ["hang_goc", "hang_moi", "doi"]].tolist() == [1, 3, 2]
    assert changes.loc["Z", ["hang_goc", "hang_moi", "doi"]].tolist() == [3, 1, -2]
    assert (changes["yeu_to"] == "đổi trọng số C5").all()


def test_need_scenarios_rebuild_the_deviation_columns():
    out = run_scenarios(INPUTS, BASE, 25.0, 100.0, pct=0.20)
    by_name = {r["scenario"]["name"]: r for r in out["scenarios"]}
    lower, upper = by_name["P* −20%"], by_name["P* +20%"]
    assert lower["matrix"]["C1"].iloc[0] == pytest.approx(abs(25 - 20) / 20)
    assert upper["matrix"]["C1"].iloc[0] == pytest.approx(abs(25 - 30) / 30)
    assert not lower["matrix"]["C1"].equals(out["base_matrix"]["C1"])
    assert by_name["A* −20%"]["matrix"]["C2"].iloc[0] == pytest.approx(abs(100 - 80) / 80)
    assert lower["scenario"]["p_star"] == pytest.approx(20) and lower["scenario"]["a_star"] == 100


def test_defaults_have_at_least_three_scenarios_with_weights_and_need_kinds():
    scenarios = default_scenarios(BASE, 25.0, 100.0)
    assert len(scenarios) >= 3
    kinds = {s["kind"] for s in scenarios}
    assert kinds == {"weights", "need"}
    assert all(s["label"] == WHAT_IF for s in scenarios if s["kind"] == "weights")
    assert all(abs(sum(s["weights"].values()) - 1) < 1e-9 for s in scenarios if s["kind"] == "weights")
    assert any("20%" in s["name"] for s in scenarios if s["kind"] == "need")


def test_every_default_scenario_explains_itself():
    for s in default_scenarios(BASE, 25.0, 100.0):
        assert s["description"] and s["factor"] and s["label"]
    need = {s["name"]: s for s in default_scenarios(BASE, 25.0, 100.0) if s["kind"] == "need"}
    assert "20 triệu/tháng" in need["P* −20%"]["description"] and "C1" in need["P* −20%"]["description"]
    assert "120 m²" in need["A* +20%"]["description"] and "C2" in need["A* +20%"]["description"]  # A* = 100 → +20% = 120


def test_pct_is_configurable_and_checked():
    names = [s["name"] for s in default_scenarios(BASE, 25.0, 100.0, pct=0.30)]
    assert "P* −30%" in names and "A* +30%" in names
    for bad in (0, 1, -0.1, 1.5, "0.2", None, True):
        with pytest.raises(ValueError, match="pct"):
            run_scenarios(INPUTS, BASE, 25.0, 100.0, pct=bad)


def test_prioritize_keeps_the_sum_at_one_and_raises_the_group():
    weights = prioritize(BASE, ["C1", "C2"])
    assert sum(weights.values()) == pytest.approx(1)
    assert weights["C1"] + weights["C2"] == pytest.approx(0.6)
    assert weights["C3"] / weights["C5"] == pytest.approx(BASE["C3"] / BASE["C5"])  # tỷ lệ phần còn lại giữ nguyên


def test_invalid_weights_are_rejected():
    for bad in ({**BASE, "C3": 0.0}, {**BASE, "C3": 0.9}, {c: BASE[c] for c in CRITERIA[:-1]}):
        with pytest.raises(ValueError):
            run_scenarios(INPUTS, bad, 25.0, 100.0)
    with pytest.raises(ValueError, match="tổng bằng 1"):
        run_scenarios(INPUTS, BASE, 25.0, 100.0, [same_scenario(weights={**BASE, "C3": 0.9})])


def test_a_single_site_does_not_break_and_has_no_changes():
    out = run_scenarios(INPUTS.iloc[:1], BASE, 25.0, 100.0)
    assert len(out["scenarios"]) >= 3 and all(r["changes"].empty for r in out["scenarios"])


def test_rank_changes_orders_by_size_of_the_move():
    base = pd.DataFrame({"rank": [1, 2, 3, 4]}, index=list("ABCD"))
    new = pd.DataFrame({"rank": [4, 1, 2, 3]}, index=list("ABCD"))
    changes = rank_changes(base, new, "thử")
    assert changes.index[0] == "A" and changes.loc["A", "doi"] == 3
    assert changes["doi"].abs().is_monotonic_decreasing
