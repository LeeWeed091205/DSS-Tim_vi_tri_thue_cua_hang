"""Đọc ma trận AHP người dùng sửa trực tiếp trên bảng và giải thích vì sao ma trận chưa nhất quán.

Bảng 8×8 (hàng và cột là C1..C8): người dùng sửa ô phía trên đường chéo, hoặc ô phía dưới (khi đó ô đối xứng
phía trên lấy nghịch đảo). Cả hai ô của một cặp cùng bị sửa thì ô phía trên thắng. Đường chéo luôn bằng 1.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from src.ahp import CR_LIMIT
from src.scoring import CRITERIA

_TOL = 1e-9


def _same(a: float, b: float) -> bool:
    return math.isclose(a, b, rel_tol=_TOL, abs_tol=_TOL)  # NaN so sánh thì không bằng


def _fmt(v: float) -> str:
    return f"{v:.6g}" if math.isfinite(v) else "trống"


def matrix_from_table(table, base):
    """(ma trận nghịch đảo 8×8, danh sách lỗi) từ bảng đã sửa và ma trận gốc; có lỗi thì ma trận chỉ là đơn vị."""
    base = np.asarray(base, dtype=float)
    n = len(CRITERIA)
    values = pd.DataFrame(table).to_numpy(dtype=float)
    if values.shape != (n, n) or base.shape != (n, n):
        return base.copy(), [f"Bảng ma trận phải có kích thước {n}×{n}"]
    errors = []
    for i in range(n):
        if not _same(values[i, i], 1.0):
            errors.append(f"Ô đường chéo ({CRITERIA[i]}, {CRITERIA[i]}) luôn bằng 1 và không sửa được "
                          f"(đang là {_fmt(values[i, i])})")
    out = np.eye(n)
    for i in range(n):
        for j in range(i + 1, n):
            up, low = values[i, j], values[j, i]
            if not _same(up, base[i, j]):
                value, cell = up, (i, j)
            elif not _same(low, base[j, i]):
                value, cell = low, (j, i)
            else:
                value, cell = base[i, j], (i, j)
            if not math.isfinite(value) or value <= 0:
                errors.append(f"Ô ({CRITERIA[cell[0]]}, {CRITERIA[cell[1]]}) phải là số lớn hơn 0 "
                              f"(đang là {_fmt(value)})")
                continue
            a = value if cell == (i, j) else 1.0 / value
            out[i, j], out[j, i] = a, 1.0 / a
    return out, errors


def worst_pairs(matrix, weights, top: int = 3) -> list[dict]:
    """Các cặp lệch nhiều nhất so với tỷ lệ trọng số ngụ ý (w_i / w_j), lệch tính theo số lần (≥ 1)."""
    matrix = np.asarray(matrix, dtype=float)
    ranked = []
    for i in range(len(CRITERIA)):
        for j in range(i + 1, len(CRITERIA)):
            implied = float(weights[i] / weights[j])
            ratio = float(matrix[i, j]) / implied
            ranked.append((max(ratio, 1.0 / ratio), i, j, implied))
    ranked.sort(reverse=True)
    return [{"Cặp": f"{CRITERIA[i]} so với {CRITERIA[j]}", "Bạn nhập": float(matrix[i, j]),
             "Trọng số ngụ ý": implied, "Lệch (lần)": dev} for dev, i, j, implied in ranked[:top]]


def explain_inconsistency(matrix, weights, cr, top: int = 3):
    """(thông báo nguyên nhân, các cặp lệch nhất) khi CR vượt ngưỡng."""
    rows = worst_pairs(matrix, weights, top)
    detail = "; ".join(
        f"{r['Cặp']}: bạn nhập {r['Bạn nhập']:.4g} nhưng các cặp còn lại ngụ ý khoảng {r['Trọng số ngụ ý']:.4g} "
        f"(lệch {r['Lệch (lần)']:.1f} lần)" for r in rows)
    message = (f"Nguyên nhân: CR = {cr:.4f} vượt ngưỡng {CR_LIMIT:.2f} vì các cặp so sánh mâu thuẫn với nhau. "
               f"Lệch nhiều nhất: {detail}. Hãy sửa các cặp này.")
    return message, rows
