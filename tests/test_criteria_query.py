"""Test truy vấn C1–C8: rubric quy đổi (thuần) và ma trận từ PostgreSQL (cần `docker compose up -d`)."""
import pandas as pd
import psycopg
import pytest

from src.criteria_query import load_decision_matrix, score_c3, score_c4, score_c7, score_c8
from src.data_loader import connect_from_env
from src.scoring import CRITERIA


@pytest.mark.parametrize("density,score", [(14_999, 1), (15_000, 2), (24_999, 2), (25_000, 3), (34_999, 3),
                                           (35_000, 4), (44_999, 4), (45_000, 5), (90_000, 5)])
def test_c3_thresholds(density, score):
    assert score_c3(density, 1) == score
    assert score_c3(density * 2, 2) == score  # chia diện tích km²


@pytest.mark.parametrize("flow,score", [(0, 1), (199, 1), (200, 2), (499, 2), (500, 3), (999, 3), (1000, 4),
                                        (1999, 4), (2000, 5)])
def test_c4_thresholds(flow, score):
    assert score_c4(flow) == score


@pytest.mark.parametrize("area,score", [(None, 1), (0, 1), (5.9, 1), (6, 2), (9.9, 2), (10, 3), (15.9, 3),
                                        (16, 4), (23.9, 4), (24, 5)])
def test_c7_thresholds(area, score):
    assert score_c7(area) == score


def test_c8_averages_components_and_rounds_half_up():
    assert score_c8("SAN_DUNG", 3, True) == 4        # (4 + 4 + 5) / 3 = 4,33
    assert score_c8("BAN_GIAO_NGAY", 5, True) == 5
    assert score_c8("XUONG_CAP_NANG", 0.5, False) == 1  # (1 + 1 + 2) / 3 = 1,33
    assert score_c8("SAN_DUNG", None, True) == 5     # (4 + 5) / 2 = 4,5 làm tròn lên
    assert score_c8(None, None, False) == 2          # chỉ còn một thành phần
    assert score_c8(None, 2, None) == 3


def test_c8_all_missing_raises():
    with pytest.raises(ValueError, match="thiếu cả"):
        score_c8(None, None, None)


@pytest.fixture
def conn():
    try:
        c = connect_from_env()
    except Exception as e:
        pytest.skip(f"không kết nối được PostgreSQL: {e}")
    yield c
    c.rollback()
    c.close()


@pytest.fixture
def data(conn):
    """Hai mặt bằng thử trong một phường TEST (mật độ 30.000 người/km²) và một bộ ưu tiên P* = 25, A* = 80."""
    ma_nd = conn.execute("INSERT INTO nguoi_dung (ho_ten) VALUES ('TEST:criteria') RETURNING ma_nd").fetchone()[0]
    ma_bo = conn.execute(
        "INSERT INTO bo_uu_tien (ma_nd, ten_kich_ban, gia_mong_muon, dien_tich_mong_muon) "
        "VALUES (%s, 'TEST:criteria', 25, 80) RETURNING ma_bo", (ma_nd,)).fetchone()[0]
    ma_kv = conn.execute("INSERT INTO khu_vuc (ten_phuong, quan_huyen, dan_so, dien_tich_km2) "
                         "VALUES ('TEST:criteria', 'Cầu Giấy', 30000, 1) RETURNING ma_kv").fetchone()[0]
    a = conn.execute(
        "INSERT INTO mat_bang (ma_kv, ten_mat_bang, dia_chi, gia_thue_tr, dien_tich_m2, dien_tich_de_xe_m2, "
        "luot_qua_lai_gio, tinh_trang_nha, thoi_han_hd_nam, la_chinh_chu) "
        "VALUES (%s, 'TEST:A', 'TEST', 25, 80, 12, 600, 'SAN_DUNG', 3, TRUE) RETURNING ma_mb", (ma_kv,)).fetchone()[0]
    b = conn.execute(
        "INSERT INTO mat_bang (ma_kv, ten_mat_bang, dia_chi, gia_thue_tr, dien_tich_m2, luot_qua_lai_gio, "
        "la_chinh_chu) VALUES (%s, 'TEST:B', 'TEST', 30, 60, 50, FALSE) RETURNING ma_mb", (ma_kv,)).fetchone()[0]
    dts = [conn.execute("INSERT INTO doi_thu (ten_chuoi) VALUES ('TEST:criteria') RETURNING ma_dt").fetchone()[0]
           for _ in range(2)]
    tis = [conn.execute("INSERT INTO tien_ich (ten_ti, loai_ti) VALUES ('TEST:criteria', 'TRUONG_HOC') "
                        "RETURNING ma_ti").fetchone()[0] for _ in range(3)]
    for dt, d in zip(dts, (300, 700)):
        conn.execute("INSERT INTO mat_bang_doi_thu (ma_mb, ma_dt, khoang_cach_m) VALUES (%s, %s, %s)", (a, dt, d))
    for ti, d in zip(tis, (100, 500, 501)):  # đúng 500 m vẫn tính
        conn.execute("INSERT INTO mat_bang_tien_ich (ma_mb, ma_ti, khoang_cach_di_bo_m) VALUES (%s, %s, %s)",
                     (a, ti, d))
    conn.commit()
    yield {"ma_bo": ma_bo, "a": a, "b": b}
    conn.rollback()
    conn.execute("DELETE FROM mat_bang WHERE ma_mb IN (%s, %s)", (a, b))  # cascade bảng liên kết
    conn.execute("DELETE FROM doi_thu WHERE ten_chuoi = 'TEST:criteria'")
    conn.execute("DELETE FROM tien_ich WHERE ten_ti = 'TEST:criteria'")
    conn.execute("DELETE FROM khu_vuc WHERE ma_kv = %s", (ma_kv,))
    conn.execute("DELETE FROM bo_uu_tien WHERE ma_bo = %s", (ma_bo,))
    conn.execute("DELETE FROM nguoi_dung WHERE ma_nd = %s", (ma_nd,))
    conn.commit()


def test_matrix_has_eight_criteria_and_every_site(conn, data):
    m = load_decision_matrix(conn, data["ma_bo"])
    assert list(m.columns[3:]) == CRITERIA
    assert len(m) == conn.execute("SELECT count(*) FROM mat_bang").fetchone()[0]
    assert {"gia_thue_tr", "dien_tich_m2", "ten_mat_bang"} <= set(m.columns)
    assert not m[CRITERIA].isna().any().any()


def test_values_follow_measurement_rules(conn, data):
    m = load_decision_matrix(conn, data["ma_bo"])
    a, b = m.loc[data["a"]], m.loc[data["b"]]
    assert (a["C1"], a["C2"]) == (0.0, 0.0)
    assert (a["C3"], a["C4"], a["C5"], a["C6"], a["C7"], a["C8"]) == (3, 3, 1, 2, 3, 4)
    assert b["C1"] == pytest.approx(0.2) and b["C2"] == pytest.approx(0.25)
    assert (b["C3"], b["C4"], b["C7"], b["C8"]) == (3, 1, 1, 2)
    assert a["gia_thue_tr"] == 25.0 and b["dien_tich_m2"] == 60.0  # cột gốc giữ nguyên


def test_site_without_competitors_or_amenities_is_kept_with_zero_counts(conn, data):
    b = load_decision_matrix(conn, data["ma_bo"]).loc[data["b"]]
    assert b["C5"] == 0 and b["C6"] == 0


def test_override_need_parameters_changes_only_deviations(conn, data):
    base = load_decision_matrix(conn, data["ma_bo"])
    alt = load_decision_matrix(conn, data["ma_bo"], p_star=30, a_star=60)
    assert alt.loc[data["b"], ["C1", "C2"]].tolist() == [0.0, 0.0]
    pd.testing.assert_frame_equal(base[["C3", "C4", "C5", "C6", "C7", "C8"]], alt[["C3", "C4", "C5", "C6", "C7", "C8"]])


def test_unknown_ma_bo_is_error(conn, data):
    with pytest.raises(ValueError, match="không có bộ ưu tiên"):
        load_decision_matrix(conn, -1)


def test_db_rejects_missing_traffic(conn, data):
    """C4 bắt buộc: CSDL từ chối luot_qua_lai_gio NULL nên ma trận quyết định không bao giờ thiếu C4."""
    with pytest.raises(psycopg.errors.NotNullViolation):
        conn.execute("UPDATE mat_bang SET luot_qua_lai_gio = NULL WHERE ma_mb = %s", (data["b"],))
    conn.rollback()


# --- run_ranking: luồng trọn gói và nhánh tạo bộ ưu tiên mẫu ---

SAMPLE_ID = 987654


@pytest.fixture
def sample_id(conn):
    seq = conn.execute("SELECT pg_get_serial_sequence('bo_uu_tien', 'ma_bo')").fetchone()[0]
    last, called = conn.execute(f"SELECT last_value, is_called FROM {seq}").fetchone()
    yield SAMPLE_ID
    conn.rollback()
    ma_nd = conn.execute("SELECT ma_nd FROM bo_uu_tien WHERE ma_bo = %s", (SAMPLE_ID,)).fetchone()
    conn.execute("DELETE FROM bo_uu_tien WHERE ma_bo = %s", (SAMPLE_ID,))
    if ma_nd:
        conn.execute("DELETE FROM nguoi_dung WHERE ma_nd = %s", (ma_nd[0],))
    conn.execute("SELECT setval(%s, %s, %s)", (seq, last, called))  # trả sequence về như cũ
    conn.commit()


def test_ensure_priority_set_creates_synthetic_sample_with_median_need(conn, sample_id):
    from src.run_ranking import ensure_priority_set
    assert ensure_priority_set(conn, sample_id) is True
    ten, p, a, ho_ten = conn.execute(
        "SELECT b.ten_kich_ban, b.gia_mong_muon, b.dien_tich_mong_muon, n.ho_ten FROM bo_uu_tien b "
        "JOIN nguoi_dung n USING (ma_nd) WHERE b.ma_bo = %s", (sample_id,)).fetchone()
    p_med, a_med = conn.execute("SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY gia_thue_tr), "
                                "percentile_cont(0.5) WITHIN GROUP (ORDER BY dien_tich_m2) FROM mat_bang").fetchone()
    assert ten.startswith("SYNTHETIC:") and ho_ten.startswith("SYNTHETIC:")
    assert float(p) == pytest.approx(float(p_med), abs=0.005) and float(a) == pytest.approx(float(a_med), abs=0.005)
    assert ensure_priority_set(conn, sample_id) is False  # lần hai không tạo thêm
    assert conn.execute("SELECT count(*) FROM bo_uu_tien WHERE ma_bo = %s", (sample_id,)).fetchone()[0] == 1


def test_auto_generated_id_does_not_collide_after_manual_insert(conn, sample_id):
    from src.run_ranking import ensure_priority_set
    ensure_priority_set(conn, sample_id)
    ma_nd = conn.execute("INSERT INTO nguoi_dung (ho_ten) VALUES ('TEST:criteria') RETURNING ma_nd").fetchone()[0]
    new = conn.execute("INSERT INTO bo_uu_tien (ma_nd, ten_kich_ban, gia_mong_muon, dien_tich_mong_muon) "
                       "VALUES (%s, 'TEST:criteria', 25, 80) RETURNING ma_bo", (ma_nd,)).fetchone()[0]
    conn.rollback()  # không giữ dòng thử; sequence được trả lại ở fixture
    assert new > sample_id


def test_run_ranking_ranks_every_site_and_saves_weights(conn, data):
    from src.run_ranking import run_ranking
    table = run_ranking(conn, data["ma_bo"])
    assert len(table) == conn.execute("SELECT count(*) FROM mat_bang").fetchone()[0]
    assert table["rank"].tolist() == sorted(table["rank"].tolist()) and table["rank"].min() == 1
    assert table["score"].between(0, 1).all()
    assert {"ten_mat_bang", "gia_thue_tr", "dien_tich_m2", "lech_gia", "lech_dt"} <= set(table.columns)
    total = conn.execute("SELECT sum(trong_so_w) FROM trong_so WHERE ma_bo = %s", (data["ma_bo"],)).fetchone()[0]
    assert float(total) == pytest.approx(1.0, abs=1e-6)
    assert conn.execute("SELECT count(*) FROM so_sanh_cap WHERE ma_bo = %s", (data["ma_bo"],)).fetchone()[0] == 28


def test_run_ranking_changes_with_need_override_without_saving(conn, data):
    from src.run_ranking import run_ranking
    base = run_ranking(conn, data["ma_bo"], save=False)
    alt = run_ranking(conn, data["ma_bo"], p_star=60, a_star=30, save=False)
    assert base.loc[data["a"], "lech_gia"] == 0.0 and alt.loc[data["a"], "lech_gia"] > 0.5
    assert conn.execute("SELECT count(*) FROM trong_so WHERE ma_bo = %s", (data["ma_bo"],)).fetchone()[0] == 0


def test_run_ranking_refuses_inconsistent_ahp_matrix(conn, data, tmp_path):
    import numpy as np
    from src.ahp import ahp_weights
    from src.run_ranking import run_ranking
    bad = np.ones((8, 8))
    for i, j, v in ((0, 1, 9), (1, 2, 9), (0, 2, 1 / 9)):  # vòng ưu tiên A>B>C>A
        bad[i, j], bad[j, i] = v, 1 / v
    assert ahp_weights(bad).cr > 0.10
    path = tmp_path / "bad.csv"
    np.savetxt(path, bad, delimiter=",")
    with pytest.raises(ValueError, match="chưa nhất quán"):
        run_ranking(conn, data["ma_bo"], matrix_path=path)
