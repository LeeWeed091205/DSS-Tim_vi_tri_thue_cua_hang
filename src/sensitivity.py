"""Phân tích độ nhạy: tính lại xếp hạng theo kịch bản rồi so với xếp hạng gốc.

Hai loại kịch bản: đổi trọng số (what-if, không phải kết quả AHP) và đổi nhu cầu P*, A* theo mức % (mặc định 20%,
là mức thực nghiệm, không do mô hình quy định). Dùng lại `build_matrix` (độ lệch) và `topsis`, không viết lại thuật toán.
"""
from __future__ import annotations

import math

import pandas as pd

from src.explanations import CRITERIA_NAMES
from src.scoring import CRITERIA, KINDS, build_matrix
from src.topsis import topsis

WHAT_IF = "what-if (không phải kết quả AHP)"
CHANGE_COLUMNS = ["hang_goc", "hang_moi", "doi", "yeu_to"]
PRIORITY_SHARE = 0.6  # tổng trọng số của nhóm tiêu chí được ưu tiên


def _check_weights(weights, name: str = "trọng số") -> dict:
    missing = [c for c in CRITERIA if c not in weights]
    if missing:
        raise ValueError(f"{name} thiếu tiêu chí {missing}")
    values = {c: float(weights[c]) for c in CRITERIA}
    if any(not math.isfinite(v) or v <= 0 for v in values.values()):
        raise ValueError(f"{name} phải là số dương hữu hạn")
    if abs(sum(values.values()) - 1) > 1e-6:
        raise ValueError(f"{name} phải có tổng bằng 1, nhận {sum(values.values()):.6f}")
    return values


def _check_pct(pct) -> float:
    if isinstance(pct, bool) or not isinstance(pct, (int, float)) or not 0 < pct < 1:
        raise ValueError(f"mức thay đổi pct phải nằm trong khoảng (0, 1), nhận {pct!r}")
    return float(pct)


def _rank(matrix_inputs, weights, p_star, a_star):
    """(ma trận quyết định, xếp hạng topsis) với P*, A* và trọng số cho trước."""
    matrix = build_matrix(matrix_inputs, p_star, a_star)
    ranking = topsis(matrix, [weights[c] for c in CRITERIA], [KINDS[c] for c in CRITERIA])
    return matrix, ranking


def prioritize(base_weights, group, share: float = PRIORITY_SHARE) -> dict:
    """Trọng số mới: nhóm `group` chiếm tổng `share`, các tiêu chí còn lại chiếm `1 - share`; giữ tỷ lệ trong từng phần."""
    base = _check_weights(base_weights)
    inside = sum(base[c] for c in group)
    outside = 1 - inside
    return {c: base[c] / inside * share if c in group else base[c] / outside * (1 - share) for c in CRITERIA}


def _weight_factor(old: dict, new: dict, top: int = 2) -> str:
    changed = sorted(CRITERIA, key=lambda c: abs(new[c] - old[c]), reverse=True)[:top]
    return "đổi trọng số: " + "; ".join(
        f"{c} {CRITERIA_NAMES[c]} {old[c]:.3f} → {new[c]:.3f}" for c in changed if abs(new[c] - old[c]) > 1e-9)


def default_scenarios(base_weights, p_star, a_star, pct: float = 0.20) -> list[dict]:
    """Bảy kịch bản mặc định: ba kịch bản trọng số (what-if) và bốn kịch bản P*, A* ± pct."""
    base, pct = _check_weights(base_weights), _check_pct(pct)
    scenarios = []
    share = f"{PRIORITY_SHARE:.0%}"
    for name, weights, description in (
        ("Cân bằng", {c: 1 / len(CRITERIA) for c in CRITERIA},
         "Coi cả 8 tiêu chí quan trọng như nhau (mỗi tiêu chí 0,125), không phụ thuộc ma trận AHP. "
         "Câu hỏi: nếu bỏ qua mức ưu tiên bạn đã chọn thì thứ hạng đổi thế nào?"),
        ("Ưu tiên nhu cầu (C1, C2)", prioritize(base, ["C1", "C2"]),
         f"C1 và C2 (độ lệch giá thuê và diện tích) chiếm tổng {share} trọng số; 6 tiêu chí còn lại chia phần còn lại "
         "theo đúng tỷ lệ trọng số AHP hiện tại. Câu hỏi: nếu coi trọng việc sát nhu cầu hơn AHP của bạn thì sao?"),
        ("Ưu tiên vị trí (C3, C4)", prioritize(base, ["C3", "C4"]),
         f"C3 và C4 (mật độ dân cư, lưu lượng người qua lại) chiếm tổng {share} trọng số; 6 tiêu chí còn lại chia phần "
         "còn lại theo đúng tỷ lệ trọng số AHP hiện tại. Câu hỏi: nếu coi trọng vị trí hơn AHP của bạn thì sao?"),
    ):
        scenarios.append({"name": f"{name} · what-if", "kind": "weights", "label": WHAT_IF, "weights": weights,
                          "p_star": p_star, "a_star": a_star, "factor": _weight_factor(base, weights),
                          "description": description})
    for param, value, sign in (("P*", p_star, -1), ("P*", p_star, 1), ("A*", a_star, -1), ("A*", a_star, 1)):
        new = value * (1 + sign * pct)
        unit = "triệu/tháng" if param == "P*" else "m²"
        column = "C1" if param == "P*" else "C2"
        scenarios.append({
            "description": (f"Giữ nguyên trọng số AHP; thay {param} bằng {new:g} {unit} ({'−' if sign < 0 else '+'}{pct:.0%}) "
                            f"rồi tính lại độ lệch {column}. Câu hỏi: nếu mong muốn của bạn về "
                            f"{'giá thuê' if param == 'P*' else 'diện tích'} {'thấp' if sign < 0 else 'cao'} hơn thì thứ hạng đổi thế nào?"),
            "name": f"{param} {'−' if sign < 0 else '+'}{pct:.0%}", "kind": "need", "label": "đổi nhu cầu", "weights": None,
            "p_star": new if param == "P*" else p_star, "a_star": new if param == "A*" else a_star,
            "factor": f"{param} {value:g} → {new:g} {unit} (đổi cột độ lệch {'C1' if param == 'P*' else 'C2'})"})
    return scenarios


def rank_changes(base_ranking, scenario_ranking, factor: str = "") -> pd.DataFrame:
    """Các mặt bằng đổi hạng: hạng gốc, hạng mới, chênh lệch (mới − gốc) và yếu tố gây ra; rỗng nếu không đổi."""
    base = base_ranking["rank"]
    new = scenario_ranking["rank"].reindex(base.index)
    changed = base.index[(base != new).to_numpy()]
    frame = pd.DataFrame({"hang_goc": base[changed].astype(int), "hang_moi": new[changed].astype(int)},
                         columns=CHANGE_COLUMNS[:2])
    frame["doi"] = frame["hang_moi"] - frame["hang_goc"]
    frame["yeu_to"] = factor
    return frame.loc[frame["doi"].abs().sort_values(ascending=False, kind="stable").index][CHANGE_COLUMNS]


def run_scenarios(matrix_inputs, base_weights, p_star, a_star, scenarios=None, pct: float = 0.20) -> dict:
    """Tính lại xếp hạng cho từng kịch bản.

    `matrix_inputs`: bảng quyết định (gia_thue_tr, dien_tich_m2 gốc và C3..C8). Trả
    {"base": xếp hạng gốc, "scenarios": [{"scenario", "matrix", "ranking", "changes"}, ...]}; `scenarios` mặc định là
    `default_scenarios(...)` với mức `pct` (ngoài (0, 1) thì ValueError).
    """
    weights, pct = _check_weights(base_weights), _check_pct(pct)
    scenarios = default_scenarios(weights, p_star, a_star, pct) if scenarios is None else scenarios
    base_matrix, base_ranking = _rank(matrix_inputs, weights, p_star, a_star)
    results = []
    for scenario in scenarios:
        scenario_weights = _check_weights(scenario["weights"], scenario["name"]) if scenario.get("weights") else weights
        matrix, ranking = _rank(matrix_inputs, scenario_weights, scenario.get("p_star", p_star),
                                scenario.get("a_star", a_star))
        results.append({"scenario": scenario, "matrix": matrix, "ranking": ranking,
                        "changes": rank_changes(base_ranking, ranking, scenario.get("factor", ""))})
    return {"base": base_ranking, "base_matrix": base_matrix, "scenarios": results}
