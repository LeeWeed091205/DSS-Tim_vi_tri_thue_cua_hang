"""Lưu trọng số AHP, CR và ma trận so sánh cặp vào PostgreSQL (trong_so, bo_uu_tien.ty_so_cr, so_sanh_cap).

Mọi kiểm tra đầu vào chạy trước khi mở giao dịch: dữ liệu sai thì không ghi gì. `gia_tri_saaty` lưu
NUMERIC(10, 6) nên ô nửa trên không phải số nguyên Saaty (vd 1/3) bị làm tròn đến 1e-6.
"""
from __future__ import annotations

import math

import numpy as np

from src.ahp import can_run_topsis, check_matrix
from src.data_loader import commit_if_needed
from src.scoring import CRITERIA

_SUM_TOL = 1e-6


def _check_weights(weights_by_ma_ky_hieu) -> dict[str, float]:
    if set(weights_by_ma_ky_hieu) != set(CRITERIA):
        raise ValueError(f"trọng số phải có đủ đúng các tiêu chí {CRITERIA}, nhận {sorted(weights_by_ma_ky_hieu)}")
    out = {}
    for c in CRITERIA:
        try:
            w = float(weights_by_ma_ky_hieu[c])
        except (TypeError, ValueError) as e:
            raise ValueError(f"trọng số {c} phải là số: {e}") from e
        if not math.isfinite(w) or not 0 < w < 1:
            raise ValueError(f"trọng số {c} phải nằm trong (0, 1), nhận {w!r}")
        out[c] = w
    total = sum(out.values())
    if not math.isclose(total, 1.0, abs_tol=_SUM_TOL):
        raise ValueError(f"tổng trọng số phải bằng 1, tổng là {total:.8f}")
    return out


def _criteria_ids(conn) -> dict[str, int]:
    ids = dict(conn.execute("SELECT ma_ky_hieu, ma_tc FROM tieu_chi").fetchall())
    missing = [c for c in CRITERIA if c not in ids]
    if missing:
        raise ValueError(f"CSDL thiếu tiêu chí {missing} (nạp db/seed_criteria.sql)")
    return ids


def save_weights(conn, ma_bo: int, weights_by_ma_ky_hieu, cr, matrix=None) -> None:
    """Ghi đè trọng số C1..C8 và CR của bộ ưu tiên `ma_bo`; có `matrix` (8×8, thứ tự C1..C8) thì ghi cả
    28 ô nửa trên vào so_sanh_cap. Một giao dịch; sai đầu vào hoặc CR > 0,10 → ValueError, không ghi gì."""
    weights = _check_weights(weights_by_ma_ky_hieu)
    ok, message = can_run_topsis(cr)
    if not ok:
        raise ValueError(message)
    a = None
    if matrix is not None:
        a = check_matrix(matrix)
        if a.shape != (len(CRITERIA), len(CRITERIA)):
            raise ValueError(f"ma trận phải 8×8, nhận {a.shape}")
    with conn.transaction():
        if conn.execute("SELECT 1 FROM bo_uu_tien WHERE ma_bo = %s", (ma_bo,)).fetchone() is None:
            raise ValueError(f"không có bộ ưu tiên ma_bo = {ma_bo}")
        ids = _criteria_ids(conn)
        conn.execute("DELETE FROM trong_so WHERE ma_bo = %s", (ma_bo,))
        for c in CRITERIA:
            conn.execute("INSERT INTO trong_so (ma_bo, ma_tc, trong_so_w) VALUES (%s, %s, %s)",
                         (ma_bo, ids[c], weights[c]))
        conn.execute("UPDATE bo_uu_tien SET ty_so_cr = %s WHERE ma_bo = %s", (float(cr), ma_bo))
        if a is not None:
            conn.execute("DELETE FROM so_sanh_cap WHERE ma_bo = %s", (ma_bo,))
            for i in range(len(CRITERIA)):
                for j in range(i + 1, len(CRITERIA)):
                    ti, tj, value = ids[CRITERIA[i]], ids[CRITERIA[j]], float(a[i, j])
                    if ti > tj:  # bảng chỉ giữ ma_tc_i < ma_tc_j: đổi chỗ thì lấy nghịch đảo
                        ti, tj, value = tj, ti, 1.0 / value
                    conn.execute("INSERT INTO so_sanh_cap (ma_bo, ma_tc_i, ma_tc_j, gia_tri_saaty) "
                                 "VALUES (%s, %s, %s, %s)", (ma_bo, ti, tj, value))
    commit_if_needed(conn)


def load_matrix(conn, ma_bo: int):
    """Dựng lại ma trận 8×8 (thứ tự C1..C8) từ so_sanh_cap: ô dưới = nghịch đảo, đường chéo = 1.
    Trả None nếu bộ này chưa có ma trận; thiếu ô thì ValueError."""
    rows = conn.execute(
        "SELECT ti.ma_ky_hieu, tj.ma_ky_hieu, s.gia_tri_saaty FROM so_sanh_cap s "
        "JOIN tieu_chi ti ON ti.ma_tc = s.ma_tc_i JOIN tieu_chi tj ON tj.ma_tc = s.ma_tc_j "
        "WHERE s.ma_bo = %s", (ma_bo,)).fetchall()
    if not rows:
        return None
    n = len(CRITERIA)
    if len(rows) != n * (n - 1) // 2:
        raise ValueError(f"so_sanh_cap của ma_bo = {ma_bo} có {len(rows)} ô, cần {n * (n - 1) // 2}")
    pos = {c: k for k, c in enumerate(CRITERIA)}
    m = np.eye(n)
    for ci, cj, value in rows:
        i, j = pos[ci], pos[cj]
        v = float(value)
        if i > j:  # ma_tc không tăng theo C1..C8: ô lưu là a_ji
            i, j, v = j, i, 1.0 / v
        m[i, j], m[j, i] = v, 1.0 / v
    return m
