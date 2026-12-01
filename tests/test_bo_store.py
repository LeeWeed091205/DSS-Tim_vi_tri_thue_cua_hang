"""Test bộ ưu tiên (bo_store): tạo, liệt kê, đọc, sửa nhu cầu (cần `docker compose up -d`)."""
import pytest

from src.bo_store import DEFAULT_USER, MAX_NAME, clean_name, create_bo, get_bo, list_bo, update_needs
from src.data_loader import connect_from_env

PREFIX = "TEST:bo_store"


@pytest.fixture
def conn():
    try:
        c = connect_from_env()
    except Exception as e:  # CSDL chưa chạy
        pytest.skip(f"CSDL chưa chạy: {e}")
    yield c
    c.rollback()
    c.execute("DELETE FROM bo_uu_tien WHERE ten_kich_ban LIKE 'TEST:%'")
    c.commit()
    c.close()


def test_clean_name_trims_and_rejects_bad_names():
    assert clean_name("  Bộ   thử  ") == "Bộ thử"
    for bad in ("", "   ", None, "x" * (MAX_NAME + 1)):
        with pytest.raises(ValueError):
            clean_name(bad)


def test_create_bo_stores_fields_and_is_committed(conn):
    ma_bo = create_bo(conn, f"{PREFIX} tạo", 27.5, 80)
    other = connect_from_env()  # kết nối thứ hai chỉ thấy dữ liệu đã commit
    try:
        row = other.execute("SELECT ten_kich_ban, gia_mong_muon, dien_tich_mong_muon, ty_so_cr FROM bo_uu_tien "
                            "WHERE ma_bo = %s", (ma_bo,)).fetchone()
    finally:
        other.close()
    assert row[0] == f"{PREFIX} tạo" and float(row[1]) == 27.5 and float(row[2]) == 80 and row[3] is None


def test_get_and_list_return_names_and_floats(conn):
    ma_bo = create_bo(conn, f"{PREFIX} đọc", 25, 120)
    bo = get_bo(conn, ma_bo)
    assert bo["ten_kich_ban"] == f"{PREFIX} đọc" and bo["gia_mong_muon"] == 25.0 and bo["dien_tich_mong_muon"] == 120.0
    assert bo["ty_so_cr"] is None and bo["ngay_tao"] is not None
    listing = list_bo(conn)
    assert ma_bo in listing["ma_bo"].tolist() and f"{PREFIX} đọc" in listing["ten_kich_ban"].tolist()
    assert listing["ma_bo"].is_monotonic_increasing
    assert get_bo(conn, -1) is None


def test_new_bo_use_the_shared_default_user(conn):
    a = create_bo(conn, f"{PREFIX} một", 25, 120)
    b = create_bo(conn, f"{PREFIX} hai", 26, 121)
    users = conn.execute("SELECT DISTINCT ma_nd FROM bo_uu_tien WHERE ma_bo IN (%s, %s)", (a, b)).fetchall()
    assert len(users) == 1
    name = conn.execute("SELECT ho_ten FROM nguoi_dung WHERE ma_nd = %s", (users[0][0],)).fetchone()[0]
    assert name == DEFAULT_USER


def test_duplicate_name_is_rejected_case_insensitively(conn):
    create_bo(conn, f"{PREFIX} trùng", 25, 120)
    before = len(list_bo(conn))
    with pytest.raises(ValueError, match="Đã có bộ"):
        create_bo(conn, f"{PREFIX.lower()} TRÙNG", 30, 100)
    assert len(list_bo(conn)) == before


@pytest.mark.parametrize("p,a", [(0, 120), (-1, 120), (25, 0), ("abc", 120), (25, None)])
def test_invalid_needs_are_rejected_and_nothing_is_saved(conn, p, a):
    before = len(list_bo(conn))
    with pytest.raises(ValueError):
        create_bo(conn, f"{PREFIX} sai", p, a)
    assert len(list_bo(conn)) == before


def test_update_needs_changes_values_and_rejects_bad_input(conn):
    ma_bo = create_bo(conn, f"{PREFIX} sửa", 25, 120)
    update_needs(conn, ma_bo, 31.5, 95)
    bo = get_bo(conn, ma_bo)
    assert bo["gia_mong_muon"] == 31.5 and bo["dien_tich_mong_muon"] == 95.0
    with pytest.raises(ValueError):
        update_needs(conn, ma_bo, 0, 95)
    with pytest.raises(ValueError, match="Không có bộ"):
        update_needs(conn, -1, 25, 120)
    assert get_bo(conn, ma_bo)["gia_mong_muon"] == 31.5
