"""Test dữ liệu giả lập. Phần DB cần PostgreSQL đang chạy (docker compose up -d) và tự bỏ qua nếu không kết nối được.

Lưu ý: các test DB gỡ dữ liệu giả lập đang có trong CSDL; nạp lại bằng `python -m src.synthetic_data load`.
"""
import pandas as pd
import pytest

from src.data_loader import connect_from_env, load_frames, validate_all, validate_mat_bang
from src.synthetic_data import PREFIX, generate_synthetic, load_synthetic, purge_synthetic


def test_same_seed_same_result():
    a = generate_synthetic(16, 7)
    b = generate_synthetic(16, 7)
    for x, y in zip(a, b):
        pd.testing.assert_frame_equal(x, y)


def test_different_seed_differs():
    a, _, _ = generate_synthetic(16, 1)
    b, _, _ = generate_synthetic(16, 2)
    assert not a["gia_thue_tr"].equals(b["gia_thue_tr"])


def test_every_row_is_marked_synthetic_and_valid():
    mb, dt, ti = generate_synthetic(16, 2026)
    assert len(mb) == 16
    assert mb["nguon_url"].str.startswith(PREFIX).all()
    assert mb["ten_phuong"].str.startswith(PREFIX).all()
    assert dt["ten_chuoi"].str.startswith(PREFIX).all()
    assert ti["ten_ti"].str.startswith(PREFIX).all()
    assert validate_all(mb, dt, ti) == []


def test_ranges_are_assumptions_in_code_and_raw_columns_only():
    mb, _, _ = generate_synthetic(40, 3)
    assert mb["gia_thue_tr"].astype(float).between(8, 60).all()
    assert mb["dien_tich_m2"].astype(float).between(30, 200).all()
    assert "diem" not in "".join(mb.columns)


def test_multiple_wards_for_different_density():
    mb, _, _ = generate_synthetic(16, 2026)
    assert mb["ten_phuong"].nunique() > 1


def test_each_site_has_competitors_and_amenities():
    mb, dt, ti = generate_synthetic(16, 2026)
    assert set(mb["dia_chi"]) == set(dt["dia_chi"]) == set(ti["dia_chi"])


def test_invalid_n_is_rejected():
    with pytest.raises(ValueError):
        generate_synthetic(0)


def test_generated_data_passes_validate_mat_bang():
    mb, _, _ = generate_synthetic(16, 2026)
    assert validate_mat_bang(mb) == []


# ------------------------------------------------------------------ cần PostgreSQL

@pytest.fixture()
def conn():
    try:
        c = connect_from_env()
    except Exception as e:  # không có DB: bỏ qua test tích hợp
        pytest.skip(f"Không kết nối được PostgreSQL: {type(e).__name__}")
    try:
        purge_synthetic(c)
        yield c
    finally:
        with c.transaction():
            with c.cursor() as cur:
                cur.execute("delete from mat_bang where nguon_url like 'https://example.test/%'")
                cur.execute("delete from khu_vuc where ten_phuong like 'TEST-%'")
        purge_synthetic(c)
        c.close()


def count(conn, sql):
    with conn.cursor() as cur:
        cur.execute(sql)
        return cur.fetchone()[0]


def insert_real_site(conn):
    cols = ["ten_mat_bang", "dia_chi", "ten_phuong", "quan_huyen", "dan_so", "dien_tich_km2", "vi_do", "kinh_do",
            "gia_thue_tr", "dien_tich_m2", "dien_tich_de_xe_m2", "luot_qua_lai_gio", "tinh_trang_nha",
            "thoi_han_hd_nam", "la_chinh_chu", "nguon_url", "ngay_thu_thap"]
    row = dict(zip(cols, ["TEST", "TEST địa chỉ thật", "TEST-P", "TEST-Q", "1000", "1", "", "", "20", "50", "", "1500", "",
                          "", "", "https://example.test/real", "2026-11-26"]))
    empty_dt = pd.DataFrame(columns=["dia_chi", "ten_chuoi", "loai_hinh", "vi_do", "kinh_do", "khoang_cach_m"])
    empty_ti = pd.DataFrame(columns=["dia_chi", "ten_ti", "loai_ti", "quy_mo", "vi_do", "kinh_do",
                                     "khoang_cach_di_bo_m"])
    load_frames(conn, pd.DataFrame([row], dtype=str), empty_dt, empty_ti)


def test_load_then_purge_leaves_real_data_untouched(conn):
    insert_real_site(conn)
    real_before = count(conn, "select count(*) from mat_bang where nguon_url not like 'SYNTHETIC:%'")
    assert real_before >= 1
    load_synthetic(conn, 16, 2026)
    assert count(conn, "select count(*) from mat_bang where nguon_url like 'SYNTHETIC:%'") == 16
    assert count(conn, "select count(*) from mat_bang where nguon_url not like 'SYNTHETIC:%'") == real_before
    purge_synthetic(conn)
    assert count(conn, "select count(*) from mat_bang where nguon_url like 'SYNTHETIC:%'") == 0
    assert count(conn, "select count(*) from mat_bang where nguon_url not like 'SYNTHETIC:%'") == real_before
    for table, col in (("doi_thu", "ten_chuoi"), ("tien_ich", "ten_ti"), ("khu_vuc", "ten_phuong")):
        assert count(conn, f"select count(*) from {table} where {col} like 'SYNTHETIC:%'") == 0


def test_loading_twice_does_not_duplicate(conn):
    load_synthetic(conn, 16, 2026)
    load_synthetic(conn, 16, 2026)
    assert count(conn, "select count(*) from mat_bang where nguon_url like 'SYNTHETIC:%'") == 16


def test_every_synthetic_site_is_linked_in_db(conn):
    load_synthetic(conn, 16, 2026)
    missing = count(conn, """
        select count(*) from mat_bang m
        where m.nguon_url like 'SYNTHETIC:%'
          and (not exists (select 1 from mat_bang_doi_thu x where x.ma_mb = m.ma_mb)
               or not exists (select 1 from mat_bang_tien_ich y where y.ma_mb = m.ma_mb))""")
    assert missing == 0
