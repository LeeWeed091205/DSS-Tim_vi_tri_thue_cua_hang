"""Truy vấn C1–C8 từ PostgreSQL thành ma trận quyết định (quy tắc đo ở docs/data-dictionary.md).

C1, C2 là độ lệch so với P*, A* của bộ ưu tiên (tính qua `scoring.build_matrix`, không lưu cột);
C3, C4, C7, C8 quy đổi điểm 1–5 theo rubric của báo cáo (slide 9; cách kết hợp ba thành phần C8 là quy ước của nhóm);
C5, C6 là số đối thủ / tiện ích trong 500 m. Mặt bằng không có đối thủ hay tiện ích vẫn có mặt (đếm 0).
"""
from __future__ import annotations

import math
from bisect import bisect_right

import pandas as pd

from src.scoring import CRITERIA, build_matrix

RADIUS_M = 500  # bán kính đếm đối thủ và tiện ích (mét)

# Ngưỡng dưới của điểm 2, 3, 4, 5 (dưới ngưỡng đầu = điểm 1).
C3_THRESHOLDS = [15_000, 25_000, 35_000, 45_000]  # người/km², slide 9 của báo cáo
C4_THRESHOLDS = [200, 500, 1_000, 2_000]          # lượt/giờ, slide 9 của báo cáo
C7_THRESHOLDS = [6, 10, 16, 24]                   # m² vỉa hè/sân, slide 9 của báo cáo; thiếu = 1
C8_CONDITION = {"XUONG_CAP_NANG": 1, "SUA_CHUA_LON": 2, "SON_SUA_CO_BAN": 3, "SAN_DUNG": 4, "BAN_GIAO_NGAY": 5}
C8_TERM_THRESHOLDS = [1, 2, 3, 5]                 # năm hợp đồng [đề xuất]
C8_OWNER = {False: 2, True: 5}

_SQL = f"""
SELECT m.ma_mb, m.ten_mat_bang, m.gia_thue_tr, m.dien_tich_m2, m.dien_tich_de_xe_m2, m.luot_qua_lai_gio,
       m.tinh_trang_nha::text, m.thoi_han_hd_nam, m.la_chinh_chu, k.dan_so, k.dien_tich_km2,
       (SELECT count(*) FROM mat_bang_doi_thu d WHERE d.ma_mb = m.ma_mb AND d.khoang_cach_m <= {RADIUS_M}),
       (SELECT count(*) FROM mat_bang_tien_ich t WHERE t.ma_mb = m.ma_mb AND t.khoang_cach_di_bo_m <= {RADIUS_M})
FROM mat_bang m JOIN khu_vuc k ON k.ma_kv = m.ma_kv
ORDER BY m.ma_mb
"""
_COLUMNS = ["ma_mb", "ten_mat_bang", "gia_thue_tr", "dien_tich_m2", "dien_tich_de_xe_m2", "luot_qua_lai_gio",
            "tinh_trang_nha", "thoi_han_hd_nam", "la_chinh_chu", "dan_so", "dien_tich_km2", "C5", "C6"]


def _grade(value: float, thresholds: list[float]) -> int:
    """Điểm 1–5: 1 + số ngưỡng mà `value` đạt hoặc vượt."""
    return 1 + bisect_right(thresholds, value)


def score_c3(dan_so, dien_tich_km2) -> int:
    return _grade(float(dan_so) / float(dien_tich_km2), C3_THRESHOLDS)


def score_c4(luot_qua_lai_gio) -> int:
    return _grade(float(luot_qua_lai_gio), C4_THRESHOLDS)


def score_c7(dien_tich_de_xe_m2) -> int:
    return 1 if dien_tich_de_xe_m2 is None else _grade(float(dien_tich_de_xe_m2), C7_THRESHOLDS)


def score_c8(tinh_trang_nha, thoi_han_hd_nam, la_chinh_chu) -> int:
    """Trung bình (làm tròn nửa lên) của các thành phần có dữ liệu; thiếu cả ba thì ValueError."""
    parts = []
    if tinh_trang_nha is not None:
        parts.append(C8_CONDITION[tinh_trang_nha])
    if thoi_han_hd_nam is not None:
        parts.append(_grade(float(thoi_han_hd_nam), C8_TERM_THRESHOLDS))
    if la_chinh_chu is not None:
        parts.append(C8_OWNER[bool(la_chinh_chu)])
    if not parts:
        raise ValueError("thiếu cả tinh_trang_nha, thoi_han_hd_nam và la_chinh_chu")
    return math.floor(sum(parts) / len(parts) + 0.5)


def _none_if_na(value):
    return None if pd.isna(value) else value


def load_decision_matrix(conn, ma_bo: int, p_star=None, a_star=None) -> pd.DataFrame:
    """Bảng mọi mặt bằng (index ma_mb): ten_mat_bang, gia_thue_tr, dien_tich_m2 gốc và C1..C8.

    P*, A* lấy từ `bo_uu_tien` của `ma_bo`, hoặc dùng `p_star`/`a_star` nếu truyền vào (thử kịch bản)."""
    need = conn.execute("SELECT gia_mong_muon, dien_tich_mong_muon FROM bo_uu_tien WHERE ma_bo = %s",
                        (ma_bo,)).fetchone()
    if need is None:
        raise ValueError(f"không có bộ ưu tiên ma_bo = {ma_bo}")
    p_star = float(need[0]) if p_star is None else p_star
    a_star = float(need[1]) if a_star is None else a_star
    rows = conn.execute(_SQL).fetchall()
    if not rows:
        raise ValueError("chưa có mặt bằng nào trong CSDL")
    raw = pd.DataFrame(rows, columns=_COLUMNS).set_index("ma_mb")
    for col in ("gia_thue_tr", "dien_tich_m2"):
        raw[col] = raw[col].astype(float)
    scores = {"C3": [], "C4": [], "C7": [], "C8": []}
    for ma_mb, r in raw.iterrows():
        try:
            scores["C3"].append(score_c3(r["dan_so"], r["dien_tich_km2"]))
            scores["C4"].append(score_c4(r["luot_qua_lai_gio"]))
            scores["C7"].append(score_c7(_none_if_na(r["dien_tich_de_xe_m2"])))
            scores["C8"].append(score_c8(_none_if_na(r["tinh_trang_nha"]), _none_if_na(r["thoi_han_hd_nam"]),
                                         _none_if_na(r["la_chinh_chu"])))
        except ValueError as e:
            raise ValueError(f"mặt bằng ma_mb = {ma_mb}: {e}") from e
    for c, values in scores.items():
        raw[c] = values
    matrix = build_matrix(raw, p_star, a_star)
    out = raw[["ten_mat_bang", "gia_thue_tr", "dien_tich_m2"]].copy()
    for c in CRITERIA:
        out[c] = matrix[c]
    return out
