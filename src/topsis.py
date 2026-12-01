"""TOPSIS thuần (nhận DataFrame hoặc ma trận), không phụ thuộc CSDL hay giao diện.

Các bước: chuẩn hóa vector r = x / sqrt(sum x^2); v = w * r; A+ / A- theo min/max của từng cột
(quyết định 2026-11-26, chuẩn TOPSIS): lợi ích -> A+ = max, A- = min; chi phí -> ngược lại;
D+ / D- = khoảng cách Euclid tới A+ / A-; C = D- / (D+ + D-) trong [0, 1].

Ca biên:
- cột có chuẩn bằng 0: r = 0, cột đó không đóng góp (không chia cho 0);
- cột mọi giá trị bằng nhau: A+ = A- nên không phân biệt được phương án;
- D+ + D- = 0 (mọi phương án như nhau): điểm 0,5 cho tất cả [đề xuất];
- chỉ 1 phương án: trả phương án đó với hạng 1, điểm None (không tính TOPSIS).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

TIE_SCORE = 0.5
_KIND_ALIASES = {"benefit": "benefit", "loi_ich": "benefit", "cost": "cost", "chi_phi": "cost"}


def _normalize_kinds(kinds, n: int) -> list[str]:
    if len(kinds) != n:
        raise ValueError(f"kinds có {len(kinds)} phần tử, cần {n}")
    out = []
    for k in kinds:
        key = str(k).strip().lower()
        if key not in _KIND_ALIASES:
            raise ValueError(f"kind không hợp lệ {k!r}, cho phép benefit/cost (hoặc Loi_ich/Chi_phi)")
        out.append(_KIND_ALIASES[key])
    return out


def _check_weights(weights, n: int) -> np.ndarray:
    try:
        w = np.asarray(weights, dtype=float)
    except (TypeError, ValueError) as e:
        raise ValueError(f"weights phải là số: {e}") from e
    if w.shape != (n,):
        raise ValueError(f"weights có {w.size} phần tử, cần {n}")
    if not np.isfinite(w).all() or (w <= 0).any():
        raise ValueError("weights phải hữu hạn và dương")
    if not math.isclose(float(w.sum()), 1.0, abs_tol=1e-6):
        raise ValueError(f"weights phải có tổng bằng 1, tổng là {w.sum():.8f}")
    return w


def topsis(matrix, weights, kinds, return_details: bool = False):
    """Xếp hạng phương án.

    matrix: DataFrame hoặc mảng (m phương án x n tiêu chí); weights: n trọng số dương, tổng 1;
    kinds: n phần tử "benefit"/"cost". Trả DataFrame (index như `matrix`) với cột
    d_plus, d_minus, score, rank (hạng 1 = tốt nhất, đồng điểm đồng hạng). Nếu return_details,
    trả thêm dict gồm normalized, weighted, a_plus, a_minus.
    """
    index = matrix.index if isinstance(matrix, pd.DataFrame) else None
    try:
        x = np.asarray(matrix, dtype=float)
    except (TypeError, ValueError) as e:
        raise ValueError(f"matrix phải là số: {e}") from e
    if x.ndim != 2 or x.shape[0] == 0 or x.shape[1] == 0:
        raise ValueError("matrix phải là mảng 2 chiều không rỗng")
    if not np.isfinite(x).all():
        raise ValueError("matrix có giá trị thiếu hoặc không hữu hạn")
    m, n = x.shape
    w = _check_weights(weights, n)
    kinds = _normalize_kinds(kinds, n)
    if index is None:
        index = pd.RangeIndex(m)

    if m == 1:
        result = pd.DataFrame({"d_plus": [None], "d_minus": [None], "score": [None], "rank": [1]},
                              index=index, dtype=object)
        details = {"normalized": None, "weighted": None, "a_plus": None, "a_minus": None}
        return (result, details) if return_details else result

    norms = np.sqrt((x ** 2).sum(axis=0))
    r = np.divide(x, norms, out=np.zeros_like(x), where=norms > 0)
    v = r * w
    is_benefit = np.array([k == "benefit" for k in kinds])
    a_plus = np.where(is_benefit, v.max(axis=0), v.min(axis=0))
    a_minus = np.where(is_benefit, v.min(axis=0), v.max(axis=0))
    d_plus = np.sqrt(((v - a_plus) ** 2).sum(axis=1))
    d_minus = np.sqrt(((v - a_minus) ** 2).sum(axis=1))
    total = d_plus + d_minus
    score = np.full(m, TIE_SCORE)
    nonzero = total > 0
    score[nonzero] = d_minus[nonzero] / total[nonzero]
    rank = pd.Series(score).rank(ascending=False, method="min").astype(int).to_numpy()
    result = pd.DataFrame({"d_plus": d_plus, "d_minus": d_minus, "score": score, "rank": rank}, index=index)
    details = {"normalized": r, "weighted": v, "a_plus": a_plus, "a_minus": a_minus}
    return (result, details) if return_details else result
