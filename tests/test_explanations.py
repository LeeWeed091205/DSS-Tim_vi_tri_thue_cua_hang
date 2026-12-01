"""Test sinh giải thích kết quả (thuần, không cần CSDL): độ lệch có số thật, điểm mạnh/yếu, lý do đề xuất."""
import pandas as pd
import pytest

from src.explanations import (
    CRITERIA_NAMES, WARNING, criterion_impacts, deviation_sentences, explain_site, explain_top,
)
from src.scoring import CRITERIA, deviation

WEIGHTS = {c: 0.125 for c in CRITERIA}
# 4 mặt bằng có đáp án biết trước; D mạnh C1–C4, yếu C5–C8 so với trung vị
ROWS = {
    "A": dict(gia_thue_tr=30.0, dien_tich_m2=80.0, C1=0.10, C2=0.10, C3=5, C4=5, C5=1, C6=9, C7=5, C8=5),
    "B": dict(gia_thue_tr=40.0, dien_tich_m2=90.0, C1=0.50, C2=0.40, C3=3, C4=3, C5=3, C6=5, C7=3, C8=3),
    "C": dict(gia_thue_tr=50.0, dien_tich_m2=100.0, C1=0.90, C2=0.70, C3=1, C4=1, C5=5, C6=1, C7=1, C8=1),
    "D": dict(gia_thue_tr=22.0, dien_tich_m2=60.0, C1=0.05, C2=0.10, C3=4, C4=4, C5=6, C6=2, C7=1, C8=2),
}


def matrix():
    df = pd.DataFrame.from_dict(ROWS, orient="index")
    df.insert(0, "ten_mat_bang", [f"Mặt bằng {k}" for k in df.index])
    return df


def ranked(order):
    return pd.DataFrame({"score": [0.9 - 0.1 * i for i in range(len(order))], "rank": range(1, len(order) + 1)},
                        index=order)


def test_price_deviation_sentence_has_the_real_numbers():
    row = {"gia_thue_tr": 30.0, "dien_tich_m2": 80.0, "C1": float(deviation(30.0, 22.0)), "C2": float(deviation(80.0, 60.0))}
    sentences = deviation_sentences(row, 22.0, 60.0)
    assert sentences["gia"] == "giá 30 triệu, lệch 36% so với mong muốn 22 triệu (cao hơn)"
    assert sentences["dien_tich"] == "diện tích 80 m², lệch 33% so với mong muốn 60 m² (lớn hơn)"


def test_site_that_meets_the_need_is_described_as_exact():
    row = {"gia_thue_tr": 22.0, "dien_tich_m2": 60.0, "C1": 0.0, "C2": 0.0}
    sentences = deviation_sentences(row, 22.0, 60.0)
    assert "đúng nhu cầu" in sentences["gia"] and "đúng nhu cầu" in sentences["dien_tich"]


def test_cheaper_and_smaller_sites_are_described_in_the_right_direction():
    row = {"gia_thue_tr": 18.0, "dien_tich_m2": 40.0, "C1": float(deviation(18.0, 22.0)), "C2": float(deviation(40.0, 60.0))}
    sentences = deviation_sentences(row, 22.0, 60.0)
    assert "thấp hơn" in sentences["gia"] and "nhỏ hơn" in sentences["dien_tich"]


def test_site_with_enough_criteria_has_at_least_two_strengths_and_two_weaknesses():
    m = matrix()
    result = explain_site(m.loc["D"], m, 22.0, 60.0, WEIGHTS)
    assert len(result["strengths"]) >= 2 and len(result["weaknesses"]) >= 2
    assert result["note"] is None
    assert result["deviation"]["gia"].startswith("giá 22 triệu")


def test_strengths_and_weaknesses_are_ordered_by_weighted_impact():
    m = matrix()
    result = explain_site(m.loc["D"], m, 22.0, 60.0, WEIGHTS)
    assert result["strengths"][0].startswith(CRITERIA_NAMES["C1"])  # lệch giá thấp nhất so với trung vị, tác động lớn nhất
    assert result["weaknesses"][0].startswith(CRITERIA_NAMES["C5"])  # nhiều đối thủ nhất, chi phí
    assert all("trung vị" in s for s in result["strengths"] + result["weaknesses"])


def test_at_most_three_of_each_are_listed():
    m = matrix()
    result = explain_site(m.loc["D"], m, 22.0, 60.0, WEIGHTS)
    assert len(result["strengths"]) <= 3 and len(result["weaknesses"]) <= 3


def test_fewer_than_two_points_are_reported_with_a_note():
    m = matrix()
    result = explain_site(m.loc["B"], m, 40.0, 90.0, WEIGHTS)  # B nằm sát trung vị
    assert result["note"] is None or "Chỉ có" in result["note"]
    flat = matrix().assign(C3=3, C4=3)  # cột hằng số: không so sánh được, không chia cho 0
    assert explain_site(flat.loc["B"], flat, 40.0, 90.0, WEIGHTS)["strengths"] is not None


def test_a_single_site_is_explained_without_error():
    m = matrix().loc[["A"]]
    result = explain_site(m.loc["A"], m, 30.0, 80.0, WEIGHTS)
    assert result["strengths"] == [] and result["weaknesses"] == []
    assert "một mặt bằng" in result["note"]


def test_top_site_has_a_reason_and_the_user_decision_warning():
    m = matrix()
    text = explain_top(ranked(["D", "A", "B", "C"]), m, 22.0, 60.0, WEIGHTS)
    assert text.startswith("Mặt bằng D đứng hạng 1 (điểm 0.9000)")
    assert "quyết định cuối cùng thuộc người dùng" in text and WARNING in text
    assert "Lý do chính:" in text and text.count("trung vị các mặt bằng") >= 2


def test_top_explanation_works_for_one_site_without_a_score():
    m = matrix().loc[["A"]]
    one = pd.DataFrame({"score": [None], "rank": [1]}, index=["A"])
    text = explain_top(one, m, 30.0, 80.0, WEIGHTS)
    assert text.startswith("Mặt bằng A đứng hạng 1:") and "điểm" not in text.split(":")[0]
    assert "quyết định cuối cùng thuộc người dùng" in text


def test_impacts_follow_cost_and_benefit_direction():
    m = matrix()
    impacts = criterion_impacts(m.loc["D"], m, WEIGHTS)
    assert impacts["C1"] > 0 and impacts["C5"] < 0  # C1 thấp là tốt (chi phí); C5 nhiều đối thủ là xấu
    assert impacts["C3"] > 0 and impacts["C7"] < 0  # lợi ích: cao hơn trung vị tốt, thấp hơn xấu
    assert impacts["C1"] == pytest.approx(0.125 * (0.30 - 0.05) / 0.85)
