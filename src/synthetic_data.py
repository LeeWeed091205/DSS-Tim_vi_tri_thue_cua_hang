"""Dữ liệu giả lập đúng ERD, nạp thẳng vào PostgreSQL.

KHÔNG phải dữ liệu thật: mọi mặt bằng có nguon_url bắt đầu bằng 'SYNTHETIC:'; phường, đối thủ và
tiện ích giả lập cũng có tiền tố 'SYNTHETIC:' nên `purge_synthetic` gỡ sạch mà không chạm dữ liệu thật.
Dải giá thuê (8-60 triệu/tháng) và diện tích (30-200 m²) là giả định, không phải số liệu thị trường.
Cột thô theo ERD (không phải điểm 1-5): điểm 1-5 được quy đổi khi truy vấn ở decision-engine.

CLI: python -m src.synthetic_data load [--n 16] [--seed 2026]   |   python -m src.synthetic_data purge
"""
from __future__ import annotations

import argparse
import sys
from datetime import date

import numpy as np
import pandas as pd

from src.data_loader import (
    DOI_THU_COLS, MAT_BANG_COLS, TIEN_ICH_COLS, LoaderError, connect_from_env, format_errors,
    commit_if_needed, load_frames, validate_mat_bang,
)

PREFIX = "SYNTHETIC:"
DEFAULT_N = 16
DEFAULT_SEED = 2026
RENT_RANGE = (8.0, 60.0)   # triệu đồng/tháng, giả định
AREA_RANGE = (30.0, 200.0)  # m², giả định
DENSITIES = [12000, 22000, 30000, 40000, 52000]  # người/km², phủ các mức rubric C3
TINH_TRANG = ["XUONG_CAP_NANG", "SUA_CHUA_LON", "SON_SUA_CO_BAN", "SAN_DUNG", "BAN_GIAO_NGAY"]
LOAI_TI = ["CHUNG_CU", "TRUONG_HOC", "VAN_PHONG", "KHU_DAN_CU"]


def generate_synthetic(n: int = DEFAULT_N, seed: int = DEFAULT_SEED, today: date | None = None):
    """Sinh `n` mặt bằng cùng đối thủ và tiện ích quanh mặt bằng. Cùng (n, seed) cho cùng kết quả."""
    if n < 1:
        raise ValueError("n phải >= 1")
    rng = np.random.default_rng(seed)
    day = (today or date(2026, 11, 26)).isoformat()
    wards = []
    for k, density in enumerate(DENSITIES, start=1):
        area = round(float(rng.uniform(0.8, 2.0)), 2)
        wards.append((f"{PREFIX} Phường {k}", f"{PREFIX} Quận", round(density * area), area))

    mb_rows, dt_rows, ti_rows = [], [], []
    for k in range(1, n + 1):
        ten_phuong, quan, dan_so, dien_tich_km2 = wards[(k - 1) % len(wards)]
        dia_chi = f"{PREFIX} địa chỉ giả lập {k:02d}"
        mb_rows.append({
            "ten_mat_bang": f"{PREFIX} Mặt bằng giả lập {k:02d}",
            "dia_chi": dia_chi, "ten_phuong": ten_phuong, "quan_huyen": quan,
            "dan_so": str(dan_so), "dien_tich_km2": str(dien_tich_km2),
            "vi_do": "", "kinh_do": "",
            "gia_thue_tr": f"{rng.uniform(*RENT_RANGE):.1f}",
            "dien_tich_m2": f"{rng.uniform(*AREA_RANGE):.0f}",
            "dien_tich_de_xe_m2": f"{rng.choice([0, 3, 8, 15, 25]):d}",
            "luot_qua_lai_gio": str(int(rng.integers(60, 1000))),
            "tinh_trang_nha": str(rng.choice(TINH_TRANG)),
            "thoi_han_hd_nam": f"{rng.uniform(0.5, 8.0):.1f}",
            "la_chinh_chu": "true" if rng.random() < 0.5 else "false",
            "nguon_url": f"{PREFIX} seed={seed} mat_bang={k:02d} (không phải dữ liệu thật)",
            "ngay_thu_thap": day,
        })
        for j in range(1, max(1, int(rng.poisson(3))) + 1):
            dt_rows.append({
                "dia_chi": dia_chi, "ten_chuoi": f"{PREFIX} đối thủ {k:02d}-{j}",
                "loai_hinh": str(rng.choice(["Cửa hàng tiện lợi", "Siêu thị mini"])),
                "vi_do": "", "kinh_do": "", "khoang_cach_m": f"{rng.uniform(40, 900):.0f}",
            })
        for j in range(1, max(1, int(rng.poisson(4))) + 1):
            ti_rows.append({
                "dia_chi": dia_chi, "ten_ti": f"{PREFIX} tiện ích {k:02d}-{j}",
                "loai_ti": str(rng.choice(LOAI_TI)), "quy_mo": str(rng.choice(["nhỏ", "vừa", "lớn"])),
                "vi_do": "", "kinh_do": "", "khoang_cach_di_bo_m": f"{rng.uniform(40, 900):.0f}",
            })
    return (
        pd.DataFrame(mb_rows, columns=MAT_BANG_COLS, dtype=str),
        pd.DataFrame(dt_rows, columns=DOI_THU_COLS, dtype=str),
        pd.DataFrame(ti_rows, columns=TIEN_ICH_COLS, dtype=str),
    )


def purge_synthetic(conn) -> dict:
    """Gỡ mọi dòng giả lập (và các dòng nối tương ứng); không chạm dữ liệu thật."""
    pattern = f"{PREFIX}%"
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("delete from mat_bang where nguon_url like %s", (pattern,))
            mat_bang = cur.rowcount
            cur.execute("delete from doi_thu d where ten_chuoi like %s and not exists "
                        "(select 1 from mat_bang_doi_thu x where x.ma_dt = d.ma_dt)", (pattern,))
            doi_thu = cur.rowcount
            cur.execute("delete from tien_ich t where ten_ti like %s and not exists "
                        "(select 1 from mat_bang_tien_ich x where x.ma_ti = t.ma_ti)", (pattern,))
            tien_ich = cur.rowcount
            cur.execute("delete from khu_vuc k where ten_phuong like %s and not exists "
                        "(select 1 from mat_bang m where m.ma_kv = k.ma_kv)", (pattern,))
            khu_vuc = cur.rowcount
    commit_if_needed(conn)
    return {"mat_bang": mat_bang, "doi_thu": doi_thu, "tien_ich": tien_ich, "khu_vuc": khu_vuc}


def load_synthetic(conn, n: int = DEFAULT_N, seed: int = DEFAULT_SEED) -> dict:
    """Sinh dữ liệu giả lập, kiểm bằng validate_mat_bang rồi nạp. Gỡ dữ liệu giả lập cũ trước (nạp lặp không nhân đôi)."""
    mat_bang, doi_thu, tien_ich = generate_synthetic(n, seed)
    errors = validate_mat_bang(mat_bang)
    if errors:
        raise LoaderError(errors)
    purge_synthetic(conn)
    return load_frames(conn, mat_bang, doi_thu, tien_ich)


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Nạp hoặc gỡ dữ liệu giả lập (SYNTHETIC:) trong PostgreSQL")
    sub = parser.add_subparsers(dest="cmd", required=True)
    load = sub.add_parser("load", help="sinh và nạp dữ liệu giả lập")
    load.add_argument("--n", type=int, default=DEFAULT_N)
    load.add_argument("--seed", type=int, default=DEFAULT_SEED)
    sub.add_parser("purge", help="gỡ toàn bộ dữ liệu giả lập")
    args = parser.parse_args(argv)
    try:
        with connect_from_env() as conn:
            if args.cmd == "load":
                counts = load_synthetic(conn, args.n, args.seed)
                print(f"Đã nạp dữ liệu giả lập: n={args.n}, seed={args.seed}, {counts}")
            else:
                print(f"Đã gỡ dữ liệu giả lập: {purge_synthetic(conn)}")
    except LoaderError as e:
        print(format_errors(e.errors), file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Không thực hiện được: {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
