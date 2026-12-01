"""Bộ ưu tiên (bo_uu_tien): liệt kê, xem, tạo, sửa nhu cầu P*, A*.

Dữ liệu mặt bằng dùng chung; mỗi bộ có tên, P*, A* và (qua `weights_store`) trọng số AHP riêng.
Bộ mới gán cho người dùng chung `DEFAULT_USER` vì CSDL bắt buộc `ma_nd` (form không hỏi người tạo).
"""
from __future__ import annotations

import pandas as pd

from src.data_loader import commit_if_needed
from src.scoring import check_param

DEFAULT_USER = "Người dùng chung"
MAX_NAME = 150
_COLUMNS = ["ma_bo", "ten_kich_ban", "gia_mong_muon", "dien_tich_mong_muon", "ty_so_cr", "ngay_tao"]
_SELECT = ("SELECT ma_bo, ten_kich_ban, gia_mong_muon, dien_tich_mong_muon, ty_so_cr, ngay_tao FROM bo_uu_tien")


def clean_name(name) -> str:
    """Tên bộ: bỏ khoảng trắng thừa; rỗng hoặc dài quá 150 ký tự thì ValueError."""
    text = " ".join(str(name or "").split())
    if not text:
        raise ValueError("Tên bộ đang để trống")
    if len(text) > MAX_NAME:
        raise ValueError(f"Tên bộ dài quá {MAX_NAME} ký tự")
    return text


def _row_to_dict(row) -> dict:
    d = dict(zip(_COLUMNS, row))
    for k in ("gia_mong_muon", "dien_tich_mong_muon", "ty_so_cr"):
        d[k] = None if d[k] is None else float(d[k])
    return d


def list_bo(conn) -> pd.DataFrame:
    """Mọi bộ ưu tiên theo thứ tự tạo (cột: ma_bo, ten_kich_ban, gia_mong_muon, dien_tich_mong_muon, ty_so_cr, ngay_tao)."""
    rows = conn.execute(_SELECT + " ORDER BY ma_bo").fetchall()
    return pd.DataFrame([_row_to_dict(r) for r in rows], columns=_COLUMNS)


def get_bo(conn, ma_bo: int):
    """Thông tin một bộ (dict) hoặc None nếu không có."""
    row = conn.execute(_SELECT + " WHERE ma_bo = %s", (ma_bo,)).fetchone()
    return None if row is None else _row_to_dict(row)


def create_bo(conn, ten, p_star, a_star) -> int:
    """Tạo bộ mới gán cho người dùng chung; trả `ma_bo`. Tên rỗng/trùng hoặc P*, A* ≤ 0 thì ValueError."""
    name = clean_name(ten)
    p, a = check_param(p_star, "P*"), check_param(a_star, "A*")
    with conn.transaction():
        if conn.execute("SELECT 1 FROM bo_uu_tien WHERE lower(ten_kich_ban) = lower(%s)", (name,)).fetchone():
            raise ValueError(f"Đã có bộ tên {name!r}, hãy đặt tên khác")
        row = conn.execute("SELECT ma_nd FROM nguoi_dung WHERE ho_ten = %s ORDER BY ma_nd LIMIT 1",
                           (DEFAULT_USER,)).fetchone()
        ma_nd = row[0] if row else conn.execute(
            "INSERT INTO nguoi_dung (ho_ten) VALUES (%s) RETURNING ma_nd", (DEFAULT_USER,)).fetchone()[0]
        ma_bo = conn.execute(
            "INSERT INTO bo_uu_tien (ma_nd, ten_kich_ban, gia_mong_muon, dien_tich_mong_muon) "
            "VALUES (%s, %s, %s, %s) RETURNING ma_bo", (ma_nd, name, p, a)).fetchone()[0]
    commit_if_needed(conn)
    return ma_bo


def update_needs(conn, ma_bo: int, p_star, a_star) -> None:
    """Ghi P*, A* mới cho bộ; P*, A* ≤ 0 hoặc không có bộ thì ValueError."""
    p, a = check_param(p_star, "P*"), check_param(a_star, "A*")
    with conn.transaction():
        row = conn.execute("UPDATE bo_uu_tien SET gia_mong_muon = %s, dien_tich_mong_muon = %s "
                           "WHERE ma_bo = %s RETURNING ma_bo", (p, a, ma_bo)).fetchone()
        if row is None:
            raise ValueError(f"Không có bộ ưu tiên ma_bo = {ma_bo}")
    commit_if_needed(conn)
