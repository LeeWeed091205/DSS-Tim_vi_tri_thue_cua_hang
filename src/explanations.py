"""Giải thích kết quả xếp hạng bằng câu có số cụ thể: độ lệch so với nhu cầu, điểm mạnh, điểm yếu, lý do đề xuất.

Điểm mạnh/yếu của một mặt bằng: so từng tiêu chí với trung vị các mặt bằng theo đúng chiều lợi ích/chi phí, chuẩn hóa
theo biên độ của cột rồi nhân trọng số; tác động dương là điểm mạnh, âm là điểm yếu, xếp theo độ lớn.
Độ lệch C1, C2 lấy từ bảng quyết định (đã tính bằng `src/scoring.py`), không tính lại công thức ở đây.
"""
from __future__ import annotations

import pandas as pd

from src.scoring import CRITERIA, KINDS

CRITERIA_NAMES = {
    "C1": "Lệch giá thuê", "C2": "Lệch diện tích", "C3": "Mật độ dân cư", "C4": "Lưu lượng người qua lại",
    "C5": "Đối thủ trong 500 m", "C6": "Tiện ích trong 500 m", "C7": "Chỗ để xe", "C8": "Tình trạng và pháp lý",
}
WARNING = ("Lưu ý: quyết định cuối cùng thuộc người dùng; kết quả chỉ là gợi ý của mô hình dựa trên dữ liệu "
           "và trọng số đã chọn.")
MAX_LISTED = 3


def _percent(d: float) -> str:
    return f"{d * 100:.1f}%" if d < 0.1 else f"{d * 100:.0f}%"


def _value_text(criterion: str, value: float) -> str:
    if criterion in ("C1", "C2"):
        return f"lệch {_percent(value)}"
    if criterion == "C5":
        return f"{value:g} đối thủ trong 500 m"
    if criterion == "C6":
        return f"{value:g} tiện ích trong 500 m"
    return f"{value:g} điểm (thang 1–5)"


def _need_sentence(label, x, p, unit, d, above, below) -> str:
    if d == 0:
        return f"{label} {x:g} {unit}, đúng nhu cầu ({p:g} {unit})"
    direction = above if x > p else below
    return f"{label} {x:g} {unit}, lệch {_percent(d)} so với mong muốn {p:g} {unit} ({direction})"


def deviation_sentences(row, p_star, a_star) -> dict:
    """Hai câu về độ lệch giá thuê và diện tích so với P*, A* (có số thật)."""
    return {
        "gia": _need_sentence("giá", float(row["gia_thue_tr"]), p_star, "triệu", float(row["C1"]), "cao hơn", "thấp hơn"),
        "dien_tich": _need_sentence("diện tích", float(row["dien_tich_m2"]), a_star, "m²", float(row["C2"]),
                                    "lớn hơn", "nhỏ hơn"),
    }


def criterion_impacts(row, matrix_df, weights) -> pd.Series:
    """Tác động có trọng số của từng tiêu chí lên mặt bằng `row` so với trung vị (dương = tốt hơn trung vị)."""
    impacts = {}
    for c in CRITERIA:
        column = matrix_df[c].astype(float)
        spread = float(column.max() - column.min())
        diff = float(row[c]) - float(column.median())
        if KINDS[c] == "cost":
            diff = -diff
        impacts[c] = 0.0 if spread == 0 else weights[c] * diff / spread
    return pd.Series(impacts)


def explain_site(row, matrix_df, p_star, a_star, weights) -> dict:
    """{"deviation": {gia, dien_tich}, "strengths": [câu], "weaknesses": [câu], "note": chuỗi hoặc None}.

    Trả tối đa 3 điểm mạnh và 3 điểm yếu; ít hơn hai thì trả những gì có và ghi rõ trong `note`.
    """
    impacts = criterion_impacts(row, matrix_df, weights)
    medians = matrix_df[CRITERIA].astype(float).median()

    def sentence(c: str, better: bool) -> str:
        word = "tốt hơn" if better else "kém hơn"
        return f"{CRITERIA_NAMES[c]}: {_value_text(c, float(row[c]))}, {word} trung vị các mặt bằng ({_value_text(c, medians[c])})"

    strong = impacts[impacts > 0].sort_values(ascending=False).index[:MAX_LISTED]
    weak = impacts[impacts < 0].sort_values().index[:MAX_LISTED]
    notes = []
    if len(matrix_df) < 2:
        notes.append("Chỉ có một mặt bằng nên chưa so sánh được điểm mạnh, điểm yếu.")
    else:
        if len(strong) < 2:
            notes.append(f"Chỉ có {len(strong)} tiêu chí tốt hơn trung vị.")
        if len(weak) < 2:
            notes.append(f"Chỉ có {len(weak)} tiêu chí kém hơn trung vị.")
    return {
        "deviation": deviation_sentences(row, p_star, a_star),
        "strengths": [sentence(c, True) for c in strong],
        "weaknesses": [sentence(c, False) for c in weak],
        "note": " ".join(notes) or None,
    }


def explain_top(ranked, matrix_df, p_star, a_star, weights) -> str:
    """Lý do đề xuất mặt bằng hạng 1 (2–3 tiêu chí làm nên điểm cao) kèm cảnh báo quyết định thuộc người dùng."""
    best = ranked.sort_values("rank").index[0]
    row = matrix_df.loc[best]
    site = explain_site(row, matrix_df, p_star, a_star, weights)
    score = ranked.loc[best, "score"]
    score_text = "" if pd.isna(score) else f" (điểm {float(score):.4f})"
    dev = site["deviation"]
    lines = [f"{row['ten_mat_bang']} đứng hạng 1{score_text}: {dev['gia']}; {dev['dien_tich']}."]
    if site["strengths"]:
        lines.append("Lý do chính: " + "; ".join(site["strengths"]) + ".")
    elif site["note"]:
        lines.append(site["note"])
    lines.append(WARNING)
    return " ".join(lines)
