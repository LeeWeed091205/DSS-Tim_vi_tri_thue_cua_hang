"""Trang Danh sách bộ: liệt kê mọi bộ ưu tiên theo tên; bấm một hàng để vào màn thông tin của bộ."""
import psycopg
import streamlit as st

from src.bo_store import create_bo, list_bo
from src.ui import BO_CARD_CSS, CARD_COLORS, DEFAULT_A_STAR, DEFAULT_P_STAR, bo_card_html, open_db, parse_needs

DETAIL_PAGE = "views/chi_tiet_bo.py"


@st.dialog("Thêm bộ ưu tiên")
def add_bo_dialog() -> None:
    name = st.text_input("Tên bộ", key="new_bo_name")
    p_text = st.text_input("Giá thuê mong muốn P* (triệu đồng/tháng)", value=DEFAULT_P_STAR, key="new_bo_p")
    a_text = st.text_input("Diện tích mong muốn A* (m²)", value=DEFAULT_A_STAR, key="new_bo_a")
    if not st.button("Tạo bộ", key="new_bo_create", type="primary"):
        return
    p_star, a_star, errors = parse_needs(p_text, a_text)
    for message in errors:
        st.error(message)
    if errors:
        return
    conn, db_error = open_db()
    if db_error:
        st.error(db_error)
        return
    try:
        ma_bo = create_bo(conn, name, p_star, a_star)
    except (ValueError, psycopg.Error) as e:
        st.error(str(e))
        return
    finally:
        conn.close()
    st.session_state["selected_bo"] = ma_bo
    st.switch_page(DETAIL_PAGE)


st.title("Danh sách bộ ưu tiên")
st.caption("Bấm vào một thẻ để xem và sửa thông tin của bộ.")
if st.button("Thêm bộ", icon=":material/add:", key="add_bo"):
    add_bo_dialog()

conn, db_error = open_db()
if db_error:
    st.error(db_error)
selected = None
if conn is not None:
    try:
        bo = list_bo(conn)
    except psycopg.Error as e:
        st.error(f"Không đọc được danh sách bộ: {e}")
    else:
        if bo.empty:
            st.info("Chưa có bộ ưu tiên nào. Bấm \"Thêm bộ\" để tạo.")
        else:
            st.markdown(BO_CARD_CSS, unsafe_allow_html=True)
            with st.container(key="bo_cards"):
                columns = st.columns(3)
                for k, (_, row) in enumerate(bo.iterrows()):
                    ma = int(row["ma_bo"])
                    with columns[k % 3]:
                        with st.container(key=f"bo_card_{ma}"):
                            st.markdown(bo_card_html(row.to_dict(), CARD_COLORS[ma % len(CARD_COLORS)]),
                                        unsafe_allow_html=True)
                            if st.button("Mở bộ", key=f"open_bo_{ma}"):  # nút trong suốt phủ cả thẻ (xem BO_CARD_CSS)
                                selected = ma
    finally:
        conn.close()
if selected is not None:
    st.session_state["selected_bo"] = selected
    st.switch_page(DETAIL_PAGE)
