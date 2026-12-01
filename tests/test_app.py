"""Test giao diện Streamlit bằng AppTest: chạy từng trang trong views/ và app.py (cần `docker compose up -d`)."""
import uuid
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from src.ahp import ahp_weights
from src.bo_store import create_bo, get_bo
from src.run_ranking import run_ranking
from src.sensitivity import run_scenarios
from src.data_loader import connect_from_env
from src.ui import bo_card_html

ROOT = Path(__file__).resolve().parents[1]  # AppTest tính đường dẫn tương đối theo thư mục của file test
APP = str(ROOT / "app.py")
LIST_PAGE, DATA_PAGE, DETAIL_PAGE = (str(ROOT / "views" / f) for f in ("danh_sach_bo.py", "du_lieu.py", "chi_tiet_bo.py"))
TABS = ["Nhu cầu", "AHP", "Kết quả", "Độ nhạy"]
P_COL, GIA_COL = "C1 lệch giá (%)", "Giá thuê gốc (triệu)"


def run(script, **state):
    at = AppTest.from_file(script, default_timeout=30)
    for key, value in state.items():
        at.session_state[key] = value
    return at.run()


@pytest.fixture(scope="module")
def db():
    try:
        conn = connect_from_env()
    except Exception as e:  # CSDL chưa chạy
        pytest.skip(f"CSDL chưa chạy: {e}")
    yield conn
    conn.close()


@pytest.fixture
def bo(db):
    """Một bộ thử (P* = 30, A* = 90), dọn sau test."""
    name = f"TEST:app {uuid.uuid4().hex[:8]}"
    ma_bo = create_bo(db, name, 30, 90)
    yield {"ma_bo": ma_bo, "name": name}
    db.rollback()
    for table in ("trong_so", "so_sanh_cap"):
        db.execute(f"DELETE FROM {table} WHERE ma_bo = %s", (ma_bo,))
    db.execute("DELETE FROM bo_uu_tien WHERE ma_bo = %s", (ma_bo,))
    db.commit()


@pytest.fixture
def site_count(db):
    return db.execute("SELECT count(*) FROM mat_bang").fetchone()[0]


def table_with_column(at, column):
    for df in at.dataframe:
        if column in df.value.columns:
            return df.value
    raise AssertionError(f"không có bảng nào có cột {column!r}")


# --- trang Danh sách bộ ---

def test_list_page_shows_one_card_per_bo_with_its_info(bo):
    at = run(LIST_PAGE)
    assert not at.exception
    card = next(m.value for m in at.markdown if bo["name"] in m.value)  # HTML của thẻ bộ
    assert 'class="bo-value">30 ' in card and 'class="bo-value">90 ' in card and ">chưa tính<" in card
    assert "ma_bo" not in card and "color:" in card  # không lộ mã bộ, tên bộ có màu
    assert at.button(key=f"open_bo_{bo['ma_bo']}") is not None  # nút trong suốt phủ cả thẻ
    assert at.button(key="add_bo") is not None


def test_card_html_escapes_the_name_and_puts_the_date_at_the_top_right():
    info = {"ten_kich_ban": '<b>Bộ</b> (P*=25, "A*")', "gia_mong_muon": 25.0, "dien_tich_mong_muon": 120.0,
            "ty_so_cr": 0.0123, "ngay_tao": __import__("datetime").datetime(2026, 12, 1, 9, 0)}
    card = bo_card_html(info, "#7ed5b0")
    assert "<b>" not in card and "&lt;b&gt;Bộ&lt;/b&gt;" in card and "&quot;A*&quot;" in card  # tên không chèn được HTML
    assert 'style="color:#7ed5b0"' in card
    head, grid = card.split('<div class="bo-grid">')
    assert 'class="bo-date">01/12/2026<' in head and head.index("bo-name") < head.index("bo-date")  # ngày ở đầu, bên phải tên
    assert [card.index(f'bo-label">{x}<') for x in ("P*", "A*", "CR")] == sorted(
        card.index(f'bo-label">{x}<') for x in ("P*", "A*", "CR"))  # ba cột theo thứ tự P*, A*, CR
    assert ">0.0123<" in grid


# --- trang Dữ liệu ---

def test_data_page_lists_every_site(site_count):
    at = run(DATA_PAGE)
    assert not at.exception
    assert len(at.dataframe[0].value) == site_count and site_count > 0


# --- màn thông tin của bộ ---

def test_detail_without_selection_shows_hint(db):
    at = run(DETAIL_PAGE)
    assert not at.exception
    assert any("Chọn một bộ" in i.value for i in at.info)


def test_detail_of_unknown_bo_shows_warning(db):
    at = run(DETAIL_PAGE, selected_bo=-1)
    assert not at.exception
    assert any("Không tìm thấy" in w.value for w in at.warning)


def test_detail_shows_bo_name_tabs_and_saved_needs(bo):
    at = run(DETAIL_PAGE, selected_bo=bo["ma_bo"])
    assert not at.exception
    assert at.title[0].value == bo["name"]
    assert [t.label for t in at.tabs] == TABS
    assert at.text_input(key=f"p_star_{bo['ma_bo']}").value == "30"
    assert at.text_input(key=f"a_star_{bo['ma_bo']}").value == "90"


@pytest.mark.parametrize("bad", ["0", "-5", "abc", ""])
def test_invalid_p_star_shows_error_and_app_keeps_running(bo, bad):
    at = run(DETAIL_PAGE, selected_bo=bo["ma_bo"])
    at.text_input(key=f"p_star_{bo['ma_bo']}").set_value(bad).run()
    assert not at.exception
    assert any("P*" in e.value for e in at.error)


def test_invalid_a_star_shows_error(bo):
    at = run(DETAIL_PAGE, selected_bo=bo["ma_bo"])
    at.text_input(key=f"a_star_{bo['ma_bo']}").set_value("0").run()
    assert not at.exception
    assert any("A*" in e.value for e in at.error)


def test_valid_needs_show_deviation_for_every_site(bo, site_count):
    at = run(DETAIL_PAGE, selected_bo=bo["ma_bo"])
    at.text_input(key=f"p_star_{bo['ma_bo']}").set_value("28")
    at.text_input(key=f"a_star_{bo['ma_bo']}").set_value("100").run()
    assert not at.exception and not at.error
    table = table_with_column(at, P_COL)
    assert len(table) == site_count
    expected = (table[GIA_COL] - 28).abs() / 28 * 100
    assert (table[P_COL] - expected).abs().max() < 1e-9


def test_save_button_is_disabled_until_needs_change_then_saves(bo, db):
    at = run(DETAIL_PAGE, selected_bo=bo["ma_bo"])
    assert at.button(key=f"save_need_{bo['ma_bo']}").disabled
    at.text_input(key=f"p_star_{bo['ma_bo']}").set_value("35").run()
    assert not at.button(key=f"save_need_{bo['ma_bo']}").disabled
    at.button(key=f"save_need_{bo['ma_bo']}").click().run()
    assert not at.exception
    assert get_bo(db, bo["ma_bo"])["gia_mong_muon"] == 35.0


def test_default_ahp_matrix_is_consistent_and_weights_sum_to_one(bo):
    at = run(DETAIL_PAGE, selected_bo=bo["ma_bo"])
    assert at.session_state["ahp_ok"] is True
    weights = at.session_state["ahp_weights"]
    assert len(weights) == 8 and abs(sum(weights.values()) - 1) < 1e-9
    assert [m.label for m in at.metric][:2] == ["λmax", "CI"]
    assert at.session_state["ahp_cr"] <= 0.10


DEFAULT_MATRIX = np.loadtxt(ROOT / "data" / "ahp" / "default_matrix.csv", delimiter=",")


def edit_ahp_table(at, ma_bo, edits, version=0):
    """Giả lập người dùng sửa ô trên bảng ma trận: edits = {chỉ số hàng: {cột: giá trị mới}}."""
    at.session_state[f"ahp_editor_{ma_bo}_{version}"] = {"edited_rows": edits, "added_rows": [], "deleted_rows": []}
    return at.run()


def test_valid_edit_is_accepted_and_the_symmetric_cell_follows(bo):
    ma = bo["ma_bo"]
    at = run(DETAIL_PAGE, selected_bo=ma)
    edit_ahp_table(at, ma, {0: {"C2": 3.0}})  # C1 so với C2 = 3
    assert not at.exception and not at.error
    valid = at.session_state[f"ahp_valid_{ma}"]
    assert valid[0, 1] == 3 and valid[1, 0] == pytest.approx(1 / 3)
    assert at.session_state[f"ahp_version_{ma}"] == 1  # bảng sửa được nạp lại để ô đối xứng hiện giá trị mới
    assert at.session_state["ahp_ok"] is True and at.session_state["ahp_weights"]["C1"] > 0.17
    assert not at.button(key="ahp_save").disabled


def test_inconsistent_edit_is_reverted_with_the_cause(bo):
    ma = bo["ma_bo"]
    at = run(DETAIL_PAGE, selected_bo=ma)
    edit_ahp_table(at, ma, {0: {"C2": 9.0, "C3": 0.111111}, 1: {"C3": 9.0}})
    assert not at.exception
    text = " ".join(e.value for e in at.error)
    assert "chưa nhất quán" in text and "Nguyên nhân" in text and "so với" in text
    assert any("trả về giá trị hợp lệ trước đó" in i.value for i in at.info)
    assert np.allclose(at.session_state[f"ahp_valid_{ma}"], DEFAULT_MATRIX)  # bảng quay về ma trận hợp lệ cũ
    assert at.session_state["ahp_ok"] is True and not at.button(key="ahp_save").disabled


@pytest.mark.parametrize("edits,expected", [({0: {"C2": 0.0}}, "(C1, C2)"), ({0: {"C1": 2.0}}, "đường chéo")])
def test_invalid_ahp_cell_is_reverted_and_names_the_cause(bo, edits, expected):
    ma = bo["ma_bo"]
    at = run(DETAIL_PAGE, selected_bo=ma)
    edit_ahp_table(at, ma, edits)
    assert not at.exception
    assert any(expected in e.value for e in at.error)
    assert np.allclose(at.session_state[f"ahp_valid_{ma}"], DEFAULT_MATRIX)
    assert any("trả về giá trị hợp lệ trước đó" in i.value for i in at.info)


def test_after_a_revert_the_next_valid_edit_still_works(bo):
    ma = bo["ma_bo"]
    at = run(DETAIL_PAGE, selected_bo=ma)
    edit_ahp_table(at, ma, {0: {"C2": 9.0, "C3": 0.111111}, 1: {"C3": 9.0}})  # bị trả về, phiên bản bảng tăng lên 1
    edit_ahp_table(at, ma, {0: {"C2": 3.0}}, version=1)
    assert not at.exception and not at.error
    assert at.session_state[f"ahp_valid_{ma}"][0, 1] == 3


def test_saving_the_ahp_matrix_stores_weights_for_this_bo_only(bo, db):
    at = run(DETAIL_PAGE, selected_bo=bo["ma_bo"])
    at.button(key="ahp_save").click().run()
    assert not at.exception
    assert any("Đã lưu" in s.value for s in at.success)
    count = db.execute("SELECT count(*) FROM trong_so WHERE ma_bo = %s", (bo["ma_bo"],)).fetchone()[0]
    assert count == 8
    assert get_bo(db, bo["ma_bo"])["ty_so_cr"] is not None


# --- tab Kết quả ---

def click_run(at):
    return at.button(key="run_ranking").click().run()


def test_run_ranking_shows_table_charts_and_explanations(bo, site_count):
    at = click_run(run(DETAIL_PAGE, selected_bo=bo["ma_bo"]))
    assert not at.exception and not at.error
    result = at.session_state[f"ranking_{bo['ma_bo']}"]
    assert len(result["table"]) == site_count and result["table"]["rank"].tolist() == sorted(result["table"]["rank"])
    assert len(table_with_column(at, "Hạng")) == site_count
    assert len(at.get("plotly_chart")) >= 2  # biểu đồ điểm và biểu đồ tiêu chí top 3
    assert any("quyết định cuối cùng thuộc người dùng" in s.value for s in at.success)
    assert len(at.expander) == site_count  # mỗi mặt bằng có phần giải thích riêng


def test_ranking_on_the_ui_matches_run_ranking(bo, db):
    at = click_run(run(DETAIL_PAGE, selected_bo=bo["ma_bo"]))
    shown = at.session_state[f"ranking_{bo['ma_bo']}"]["table"]
    expected = run_ranking(db, bo["ma_bo"], 30, 90, save=False)  # bộ mới dùng ma trận mặc định
    assert shown.index.tolist() == expected.index.tolist()
    assert shown["score"].tolist() == pytest.approx(expected["score"].tolist())


def test_changed_needs_warn_that_the_result_is_out_of_date(bo):
    ma = bo["ma_bo"]
    at = click_run(run(DETAIL_PAGE, selected_bo=ma))
    assert not any("đã đổi" in w.value for w in at.warning)
    at.text_input(key=f"p_star_{ma}").set_value("28").run()
    assert any("đã đổi sau lần chạy" in w.value for w in at.warning)


def test_invalid_needs_block_the_ranking_with_a_message(bo):
    ma = bo["ma_bo"]
    at = run(DETAIL_PAGE, selected_bo=ma)
    at.text_input(key=f"p_star_{ma}").set_value("abc").run()
    click_run(at)
    assert not at.exception and any("P*" in e.value for e in at.error)
    assert f"ranking_{ma}" not in at.session_state


def insert_inconsistent_matrix(db, ma_bo):
    """Ghi thẳng vào so_sanh_cap một ma trận có CR > 0,10 (save_weights từ chối nên phải chèn tay)."""
    ids = [r[0] for r in db.execute("SELECT ma_tc FROM tieu_chi ORDER BY ma_ky_hieu").fetchall()]
    rng = np.random.default_rng(1)
    matrix = np.eye(8)
    for i in range(8):
        for j in range(i + 1, 8):
            matrix[i, j] = 9 ** rng.uniform(-1, 1)
            matrix[j, i] = 1 / matrix[i, j]
    assert ahp_weights(matrix).cr > 0.10  # dữ liệu thử phải thật sự không nhất quán
    for i in range(8):
        for j in range(i + 1, 8):
            db.execute("INSERT INTO so_sanh_cap (ma_bo, ma_tc_i, ma_tc_j, gia_tri_saaty) VALUES (%s, %s, %s, %s)",
                       (ma_bo, ids[i], ids[j], float(matrix[i, j])))
    db.commit()


def test_ranking_is_blocked_when_the_saved_matrix_is_inconsistent(bo, db):
    ma = bo["ma_bo"]
    insert_inconsistent_matrix(db, ma)
    at = click_run(run(DETAIL_PAGE, selected_bo=ma))
    assert not at.exception and at.session_state["ahp_ok"] is False
    assert any("chưa nhất quán" in e.value for e in at.error)
    assert f"ranking_{ma}" not in at.session_state


def test_a_single_site_is_shown_without_score_or_charts(bo):
    ma = bo["ma_bo"]
    at = run(DETAIL_PAGE, selected_bo=ma)
    weights = at.session_state["ahp_weights"]
    decision = pd.DataFrame([dict(ten_mat_bang="Chỉ một mặt bằng", gia_thue_tr=30.0, dien_tich_m2=90.0,
                                  C1=0.0, C2=0.0, C3=3, C4=3, C5=2, C6=4, C7=3, C8=3)], index=[1])
    table = pd.DataFrame([dict(ten_mat_bang="Chỉ một mặt bằng", gia_thue_tr=30.0, dien_tich_m2=90.0, lech_gia=0.0,
                               lech_dt=0.0, score=np.nan, rank=1)], index=[1])
    at.session_state[f"ranking_{ma}"] = {"table": table, "decision": decision, "weights": weights, "p": 30.0, "a": 90.0}
    at.run()
    assert not at.exception and not at.error
    assert any("Chỉ có một mặt bằng" in i.value for i in at.info)
    assert len(at.get("plotly_chart")) == 0
    assert any("quyết định cuối cùng thuộc người dùng" in s.value for s in at.success)


# --- tab Độ nhạy ---

def click_sensitivity(at):
    return at.button(key="run_sensitivity").click().run()


def test_sensitivity_runs_the_default_scenarios_from_the_ui(bo, site_count):
    ma = bo["ma_bo"]
    at = run(DETAIL_PAGE, selected_bo=ma)
    assert any("mức thực nghiệm" in c.value for c in at.caption) or any("mức thực nghiệm" in s.label for s in at.slider)
    click_sensitivity(at)
    assert not at.exception and not at.error
    res = at.session_state[f"sensitivity_{ma}"]
    names = [r["scenario"]["name"] for r in res["out"]["scenarios"]]
    assert len(names) >= 3 and any("what-if" in n for n in names) and "P* −20%" in names and "A* +20%" in names
    ranks = table_with_column(at, "Hạng gốc")
    assert len(ranks) == site_count and all(n in ranks.columns for n in names)
    assert len(at.get("plotly_chart")) >= 1
    assert any("what-if" in c.value for c in at.caption)  # nhãn kịch bản trọng số


def test_sensitivity_shows_changes_of_one_scenario_chosen_by_dropdown(bo):
    ma = bo["ma_bo"]
    at = click_sensitivity(run(DETAIL_PAGE, selected_bo=ma))
    names = [r["scenario"]["name"] for r in at.session_state[f"sensitivity_{ma}"]["out"]["scenarios"]]
    dropdown = at.selectbox(key=f"change_scenario_{ma}")
    assert list(dropdown.options)[0].startswith(dropdown.options[0].split(" · ")[0])  # nhãn gồm tên kịch bản và số mặt bằng đổi
    assert len(dropdown.options) == len(names)
    # chỉ một bảng "mặt bằng đổi hạng" cho kịch bản đang chọn, không liệt kê tất cả kịch bản
    assert sum("Hạng mới" in df.value.columns for df in at.dataframe) <= 1
    other = names[-1]
    at.selectbox(key=f"change_scenario_{ma}").select(other).run()
    assert not at.exception
    assert any(c.value.startswith("Yếu tố gây ra:") and "A*" in c.value for c in at.caption)
    assert at.session_state[f"change_scenario_{ma}"] == other


def test_sensitivity_scenario_info_button_opens_without_error(bo):
    ma = bo["ma_bo"]
    at = run(DETAIL_PAGE, selected_bo=ma)
    assert not at.button(key="scenario_info").disabled
    at.button(key="scenario_info").click().run()
    assert not at.exception
    assert any("Cân bằng" in m.value for m in at.markdown)  # nội dung modal liệt kê từng kịch bản


def test_sensitivity_scenario_info_is_disabled_without_valid_inputs(bo):
    ma = bo["ma_bo"]
    at = run(DETAIL_PAGE, selected_bo=ma)
    at.text_input(key=f"p_star_{ma}").set_value("abc").run()
    assert at.button(key="scenario_info").disabled


def test_sensitivity_pct_is_set_by_the_slider(bo):
    ma = bo["ma_bo"]
    at = run(DETAIL_PAGE, selected_bo=ma)
    at.slider(key=f"pct_{ma}").set_value(30).run()
    click_sensitivity(at)
    assert not at.exception
    res = at.session_state[f"sensitivity_{ma}"]
    assert res["pct"] == 30
    assert "P* −30%" in [r["scenario"]["name"] for r in res["out"]["scenarios"]]


def test_sensitivity_needs_at_least_one_scenario(bo):
    ma = bo["ma_bo"]
    at = run(DETAIL_PAGE, selected_bo=ma)
    at.multiselect(key=f"scenarios_{ma}_20").set_value([]).run()
    click_sensitivity(at)
    assert not at.exception and any("ít nhất một kịch bản" in e.value for e in at.error)
    assert f"sensitivity_{ma}" not in at.session_state


def test_sensitivity_invalid_needs_block_with_a_message(bo):
    ma = bo["ma_bo"]
    at = run(DETAIL_PAGE, selected_bo=ma)
    at.text_input(key=f"p_star_{ma}").set_value("abc").run()
    click_sensitivity(at)
    assert not at.exception and any("P*" in e.value for e in at.error)
    assert f"sensitivity_{ma}" not in at.session_state


def test_sensitivity_is_blocked_when_the_saved_matrix_is_inconsistent(bo, db):
    ma = bo["ma_bo"]
    insert_inconsistent_matrix(db, ma)
    at = click_sensitivity(run(DETAIL_PAGE, selected_bo=ma))
    assert not at.exception and f"sensitivity_{ma}" not in at.session_state
    assert any("chưa nhất quán" in e.value for e in at.error)


def test_sensitivity_result_warns_when_needs_changed(bo):
    ma = bo["ma_bo"]
    at = click_sensitivity(run(DETAIL_PAGE, selected_bo=ma))
    at.text_input(key=f"p_star_{ma}").set_value("28").run()
    assert any("đã đổi sau lần chạy" in w.value for w in at.warning)


def test_sensitivity_with_a_single_site_shows_a_note_instead_of_a_chart(bo):
    ma = bo["ma_bo"]
    at = run(DETAIL_PAGE, selected_bo=ma)
    weights = at.session_state["ahp_weights"]
    decision = pd.DataFrame([dict(ten_mat_bang="Chỉ một mặt bằng", gia_thue_tr=30.0, dien_tich_m2=90.0,
                                  C1=0.0, C2=0.0, C3=3, C4=3, C5=2, C6=4, C7=3, C8=3)], index=[1])
    out = run_scenarios(decision, weights, 30.0, 90.0)
    at.session_state[f"sensitivity_{ma}"] = {"out": out, "decision": decision, "p": 30.0, "a": 90.0, "pct": 20}
    at.run()
    assert not at.exception and not at.error
    assert any("Chỉ có một mặt bằng" in i.value for i in at.info)
    assert len(at.get("plotly_chart")) == 0


# --- toàn app và mất kết nối ---

def test_full_app_opens_on_the_bo_list(db):
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert at.title[0].value == "Danh sách bộ ưu tiên"


@pytest.mark.parametrize("script", [LIST_PAGE, DATA_PAGE, DETAIL_PAGE])
def test_lost_database_connection_shows_error_not_crash(monkeypatch, script):
    monkeypatch.setenv("POSTGRES_PASSWORD", "x")
    monkeypatch.setenv("POSTGRES_PORT", "1")
    at = run(script, selected_bo=1)
    assert not at.exception
    assert any("docker compose up -d" in e.value for e in at.error)
