"""AHP: trọng số từ ma trận so sánh cặp, λmax, CI, CR và cổng CR ≤ 0,10.

Trọng số là vector riêng chính (chuẩn hóa tổng 1) của ma trận so sánh cặp theo thang Saaty;
CI = (λmax − n) / (n − 1); CR = CI / RI(n); n = 8 thì RI = 1,41. Chỉ cho chạy TOPSIS khi CR ≤ 0,10.
"""
from __future__ import annotations

import math
from typing import NamedTuple

import numpy as np

# Chỉ số ngẫu nhiên RI của Saaty theo n (1..10); n = 8 -> 1,41.
RI = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}
CR_LIMIT = 0.10
_TOL = 1e-6


class AhpResult(NamedTuple):
    weights: np.ndarray
    lambda_max: float
    ci: float
    cr: float


def check_matrix(matrix) -> np.ndarray:
    """Kiểm ma trận so sánh cặp: vuông, hữu hạn, dương, đường chéo 1, nghịch đảo. Trả mảng float."""
    try:
        a = np.asarray(matrix, dtype=float)
    except (TypeError, ValueError) as e:
        raise ValueError(f"ma trận phải là số: {e}") from e
    if a.ndim != 2 or a.shape[0] != a.shape[1] or a.shape[0] == 0:
        raise ValueError(f"ma trận phải vuông và không rỗng, nhận hình dạng {a.shape}")
    n = a.shape[0]
    if n not in RI:
        raise ValueError(f"chỉ hỗ trợ n từ 1 đến {max(RI)}, nhận n = {n}")
    if not np.isfinite(a).all() or (a <= 0).any():
        raise ValueError("ma trận phải hữu hạn và mọi ô dương")
    if not np.allclose(np.diag(a), 1.0, atol=_TOL):
        raise ValueError("đường chéo ma trận phải bằng 1")
    if not np.allclose(a * a.T, 1.0, rtol=_TOL, atol=_TOL):
        i, j = np.unravel_index(np.argmax(np.abs(a * a.T - 1.0)), a.shape)
        raise ValueError(f"ma trận không nghịch đảo: a[{i}][{j}] · a[{j}][{i}] ≠ 1")
    return a


def ahp_weights(matrix) -> AhpResult:
    """Trọng số dương tổng 1, λmax, CI, CR của ma trận so sánh cặp."""
    a = check_matrix(matrix)
    n = a.shape[0]
    values, vectors = np.linalg.eig(a)
    k = int(np.argmax(values.real))
    w = np.abs(vectors[:, k].real)
    w = w / w.sum()
    lambda_max = float(values[k].real)
    ci = 0.0 if n <= 2 else max(0.0, (lambda_max - n) / (n - 1))
    cr = 0.0 if n <= 2 else ci / RI[n]
    return AhpResult(w, lambda_max, ci, cr)


def consistency_ratio(matrix) -> float:
    """CR của ma trận (CR = CI / RI; n ≤ 2 thì 0)."""
    return ahp_weights(matrix).cr


def aggregate_matrices(matrices) -> np.ndarray:
    """Gộp ý kiến nhiều người bằng trung bình nhân từng ô (giữ tính nghịch đảo)."""
    checked = [check_matrix(m) for m in matrices]
    if not checked:
        raise ValueError("cần ít nhất một ma trận để gộp")
    if len({m.shape for m in checked}) != 1:
        raise ValueError("các ma trận phải cùng kích thước")
    return np.exp(np.mean([np.log(m) for m in checked], axis=0))


def can_run_topsis(cr) -> tuple[bool, str]:
    """Cổng CR: (True, "") khi CR ≤ 0,10; ngược lại (False, thông báo ma trận chưa nhất quán)."""
    if isinstance(cr, bool) or not isinstance(cr, (int, float, np.integer, np.floating)) or not math.isfinite(cr):
        return False, f"CR không hợp lệ: {cr!r}"
    if cr <= CR_LIMIT + 1e-12:
        return True, ""
    return False, f"Ma trận chưa nhất quán: CR = {cr:.4f} > {CR_LIMIT:.2f}, hãy xem lại các cặp so sánh lệch nhất"
