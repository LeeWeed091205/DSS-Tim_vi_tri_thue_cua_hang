"""Độ lệch so với nhu cầu và dựng ma trận quyết định 8 tiêu chí.

Giá thuê và diện tích không đánh giá "càng rẻ/càng lớn càng tốt" mà theo độ lệch so với tham số nhu cầu:
    d(x, p) = abs(x - p) / p        (hai phía, quyết định 2026-11-26, chờ giảng viên xác nhận)
Nếu giảng viên không chấp nhận hai phía cho giá thuê: đổi công thức ở `deviation` (một chỗ), ví dụ
    max(0, x - p) / p               (một phía, chỉ phạt phần vượt)
Cột gốc (gia_thue_tr, dien_tich_m2) không bị ghi đè; không mặt bằng nào bị loại.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

CRITERIA = ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"]
# Chiều tiêu chí: C1, C2 (độ lệch) và C5 (đối thủ) là chi phí; C3, C4, C6, C7, C8 là lợi ích.
KINDS = {"C1": "cost", "C2": "cost", "C3": "benefit", "C4": "benefit",
         "C5": "cost", "C6": "benefit", "C7": "benefit", "C8": "benefit"}
BENEFIT = [c for c in CRITERIA if KINDS[c] == "benefit"]
COST = [c for c in CRITERIA if KINDS[c] == "cost"]
RAW_COLUMNS = ["gia_thue_tr", "dien_tich_m2"]
INPUT_COLUMNS = RAW_COLUMNS + ["C3", "C4", "C5", "C6", "C7", "C8"]


def check_param(p, name: str = "p") -> float:
    """Tham số nhu cầu phải là số hữu hạn > 0; ngược lại ValueError có thông báo cụ thể."""
    if isinstance(p, bool) or not isinstance(p, (int, float, np.integer, np.floating)):
        raise ValueError(f"{name} phải là số, nhận {p!r}")
    value = float(p)
    if not math.isfinite(value):
        raise ValueError(f"{name} phải là số hữu hạn, nhận {p!r}")
    if value <= 0:
        raise ValueError(f"{name} phải lớn hơn 0, nhận {p!r}")
    return value


def deviation(x, p, name: str = "p"):
    """Độ lệch tương đối hai phía |x - p| / p cho số, mảng hoặc Series (giữ nguyên kiểu và chỉ mục)."""
    p = check_param(p, name)
    if isinstance(x, pd.Series):
        values = pd.to_numeric(x, errors="coerce")
        if values.isna().any() and not x.isna().any():
            raise ValueError("x có giá trị không phải số")
        return (values - p).abs() / p
    try:
        arr = np.asarray(x, dtype=float)
    except (TypeError, ValueError) as e:
        raise ValueError(f"x phải là số hoặc mảng số: {e}") from e
    result = np.abs(arr - p) / p
    return float(result) if result.ndim == 0 else result


def build_matrix(df: pd.DataFrame, p_star, a_star) -> pd.DataFrame:
    """Ma trận quyết định 8 cột C1..C8 từ bảng mặt bằng.

    `df` cần: gia_thue_tr, dien_tich_m2 (giá trị gốc) và C3..C8 (đã quy đổi). C1, C2 là độ lệch so với
    P*, A*; các cột C3..C8 lấy nguyên. Không sửa `df`; giữ chỉ mục để nối lại với mặt bằng.
    """
    missing = [c for c in INPUT_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"thiếu cột đầu vào: {missing}")
    p_star = check_param(p_star, "P*")
    a_star = check_param(a_star, "A*")
    out = pd.DataFrame(index=df.index)
    out["C1"] = deviation(df["gia_thue_tr"], p_star, "P*")
    out["C2"] = deviation(df["dien_tich_m2"], a_star, "A*")
    for c in ["C3", "C4", "C5", "C6", "C7", "C8"]:
        out[c] = pd.to_numeric(df[c], errors="coerce")
    bad = out.columns[out.isna().any()].tolist()
    if bad:
        raise ValueError(f"cột có giá trị thiếu hoặc không phải số: {bad}")
    return out[CRITERIA]
