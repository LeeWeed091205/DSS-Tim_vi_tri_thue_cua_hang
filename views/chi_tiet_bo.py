"""Màn thông tin của một bộ ưu tiên: nhu cầu P*, A*, ma trận AHP và kết quả của riêng bộ đó."""
import psycopg
import streamlit as st

from src.bo_store import get_bo
from src.ui import open_db, render_ahp, render_need, render_result, render_sensitivity

LIST_PAGE = "views/danh_sach_bo.py"

if st.button("Danh sách bộ", icon=":material/arrow_back:", key="back_to_list"):
    st.switch_page(LIST_PAGE)

conn, db_error = open_db()
if db_error:
    st.error(db_error)
try:
    ma_bo = st.session_state.get("selected_bo")
    if conn is None:
        st.warning("Chưa có kết nối CSDL nên chưa xem được thông tin bộ.")
    elif ma_bo is None:
        st.info("Chọn một bộ ở trang Danh sách bộ để xem thông tin.")
    else:
        try:
            bo = get_bo(conn, int(ma_bo))
        except psycopg.Error as e:
            st.error(f"Không đọc được bộ ưu tiên: {e}")
            bo = None
        if bo is None:
            st.warning("Không tìm thấy bộ này (có thể đã bị xóa). Hãy chọn lại ở trang Danh sách bộ.")
        else:
            st.title(bo["ten_kich_ban"])
            cr = "chưa tính" if bo["ty_so_cr"] is None else f"{bo['ty_so_cr']:.4f}"
            st.caption(f"Tạo lúc {bo['ngay_tao']:%Y-%m-%d %H:%M} · CR đã lưu: {cr}")
            tab_need, tab_ahp, tab_result, tab_sensitivity = st.tabs(["Nhu cầu", "AHP", "Kết quả", "Độ nhạy"])
            with tab_need:
                render_need(conn, bo)
            with tab_ahp:
                render_ahp(conn, bo["ma_bo"])
            with tab_result:
                render_result(conn, bo)
            with tab_sensitivity:
                render_sensitivity(conn, bo)
finally:
    if conn is not None:
        conn.close()
