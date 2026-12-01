"""Test lưu trọng số, CR và ma trận so sánh cặp vào PostgreSQL (cần `docker compose up -d`)."""
import numpy as np
import pytest

from src.ahp import aggregate_matrices
from src.data_loader import connect_from_env
from src.scoring import CRITERIA
from src.weights_store import load_matrix, save_weights

W = {c: 0.125 for c in CRITERIA}


def saaty_matrix():
    """Nửa trên toàn số nguyên Saaty (lưu NUMERIC(10,6) không mất độ chính xác)."""
    m = np.ones((8, 8))
    for i in range(8):
        for j in range(i + 1, 8):
            m[i, j] = 1 + (i + j) % 3
            m[j, i] = 1 / m[i, j]
    return m


@pytest.fixture
def conn():
    try:
        c = connect_from_env()
    except Exception as e:  # CSDL chưa chạy hoặc thiếu .env
        pytest.skip(f"không kết nối được PostgreSQL: {e}")
    yield c
    c.rollback()
    c.close()


@pytest.fixture
def ma_bo(conn):
    ma_nd = conn.execute("INSERT INTO nguoi_dung (ho_ten) VALUES ('TEST:weights_store') RETURNING ma_nd").fetchone()[0]
    bo = conn.execute(
        "INSERT INTO bo_uu_tien (ma_nd, ten_kich_ban, gia_mong_muon, dien_tich_mong_muon) "
        "VALUES (%s, 'TEST:weights_store', 25, 80) RETURNING ma_bo", (ma_nd,)).fetchone()[0]
    conn.commit()
    yield bo
    conn.rollback()
    conn.execute("DELETE FROM bo_uu_tien WHERE ma_bo = %s", (bo,))  # cascade: trong_so, so_sanh_cap
    conn.execute("DELETE FROM nguoi_dung WHERE ma_nd = %s", (ma_nd,))
    conn.commit()


def check(sql, params):
    """Đọc bằng kết nối khác: chỉ thấy dữ liệu đã commit."""
    other = connect_from_env()
    try:
        return other.execute(sql, params).fetchone()[0]
    finally:
        other.close()


def test_save_weights_sums_to_one_and_updates_cr(conn, ma_bo):
    save_weights(conn, ma_bo, W, 0.05)
    assert check("SELECT sum(trong_so_w) FROM trong_so WHERE ma_bo = %s", (ma_bo,)) == pytest.approx(1.0, abs=1e-6)
    assert check("SELECT count(*) FROM trong_so WHERE ma_bo = %s", (ma_bo,)) == 8
    assert float(check("SELECT ty_so_cr FROM bo_uu_tien WHERE ma_bo = %s", (ma_bo,))) == pytest.approx(0.05)


def test_save_weights_overwrites_previous(conn, ma_bo):
    save_weights(conn, ma_bo, W, 0.05)
    new = {c: 0.1 for c in CRITERIA[:6]}
    new.update({"C7": 0.2, "C8": 0.2})
    save_weights(conn, ma_bo, new, 0.02)
    assert check("SELECT count(*) FROM trong_so WHERE ma_bo = %s", (ma_bo,)) == 8
    assert check("SELECT sum(trong_so_w) FROM trong_so WHERE ma_bo = %s", (ma_bo,)) == pytest.approx(1.0, abs=1e-6)
    assert float(check("SELECT ty_so_cr FROM bo_uu_tien WHERE ma_bo = %s", (ma_bo,))) == pytest.approx(0.02)


@pytest.mark.parametrize("weights,cr", [
    ({**W, "C1": 0.0, "C2": 0.25}, 0.05),                    # trọng số 0 (ngoài (0,1))
    ({**W, "C1": 1.0}, 0.05),                                # trọng số 1, tổng ≠ 1
    ({c: 0.125 for c in CRITERIA[:7]}, 0.05),                # thiếu tiêu chí
    ({**W, "C9": 0.0}, 0.05),                                # thừa tiêu chí
    ({**W, "C1": 0.2}, 0.05),                                # tổng 1,075
    ({**W, "C1": float("nan")}, 0.05),
    (W, 0.1001),                                             # CR vượt ngưỡng
    (W, float("nan")),
])
def test_invalid_input_writes_nothing(conn, ma_bo, weights, cr):
    with pytest.raises(ValueError):
        save_weights(conn, ma_bo, weights, cr, matrix=saaty_matrix())
    assert check("SELECT count(*) FROM trong_so WHERE ma_bo = %s", (ma_bo,)) == 0
    assert check("SELECT count(*) FROM so_sanh_cap WHERE ma_bo = %s", (ma_bo,)) == 0
    assert check("SELECT ty_so_cr FROM bo_uu_tien WHERE ma_bo = %s", (ma_bo,)) is None


def test_invalid_matrix_writes_nothing(conn, ma_bo):
    bad = saaty_matrix()
    bad[0, 1] = 5.0  # phá nghịch đảo
    with pytest.raises(ValueError):
        save_weights(conn, ma_bo, W, 0.05, matrix=bad)
    with pytest.raises(ValueError, match="8×8"):
        save_weights(conn, ma_bo, W, 0.05, matrix=np.ones((3, 3)))
    assert check("SELECT count(*) FROM trong_so WHERE ma_bo = %s", (ma_bo,)) == 0
    assert check("SELECT count(*) FROM so_sanh_cap WHERE ma_bo = %s", (ma_bo,)) == 0


def test_unknown_ma_bo_is_rejected(conn):
    with pytest.raises(ValueError, match="không có bộ ưu tiên"):
        save_weights(conn, -1, W, 0.05)
    assert check("SELECT count(*) FROM trong_so WHERE ma_bo = %s", (-1,)) == 0


def test_matrix_roundtrip_has_28_rows(conn, ma_bo):
    m = saaty_matrix()
    save_weights(conn, ma_bo, W, 0.05, matrix=m)
    assert check("SELECT count(*) FROM so_sanh_cap WHERE ma_bo = %s", (ma_bo,)) == 28
    loaded = load_matrix(conn, ma_bo)
    np.testing.assert_allclose(loaded, m, atol=1e-9)
    np.testing.assert_allclose(loaded * loaded.T, np.ones((8, 8)), atol=1e-9)


def test_matrix_overwrite_keeps_28_rows(conn, ma_bo):
    save_weights(conn, ma_bo, W, 0.05, matrix=saaty_matrix())
    second = np.ones((8, 8))
    second[0, 1], second[1, 0] = 3.0, 1 / 3
    save_weights(conn, ma_bo, W, 0.05, matrix=second)
    assert check("SELECT count(*) FROM so_sanh_cap WHERE ma_bo = %s", (ma_bo,)) == 28
    assert load_matrix(conn, ma_bo)[0, 1] == pytest.approx(3.0, abs=1e-6)


def test_weights_without_matrix_keep_existing_matrix(conn, ma_bo):
    save_weights(conn, ma_bo, W, 0.05, matrix=saaty_matrix())
    save_weights(conn, ma_bo, W, 0.04)
    assert check("SELECT count(*) FROM so_sanh_cap WHERE ma_bo = %s", (ma_bo,)) == 28


def test_load_matrix_returns_none_when_missing(conn, ma_bo):
    assert load_matrix(conn, ma_bo) is None


def test_aggregated_matrix_roundtrips_within_storage_precision(conn, ma_bo):
    g = aggregate_matrices([saaty_matrix(), np.ones((8, 8))])
    save_weights(conn, ma_bo, W, 0.05, matrix=g)
    np.testing.assert_allclose(load_matrix(conn, ma_bo), g, atol=1e-5)  # NUMERIC(10,6)
