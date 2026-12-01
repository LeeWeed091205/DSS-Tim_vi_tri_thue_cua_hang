"""Ứng dụng Streamlit: chọn mặt bằng cho cửa hàng tiện lợi bằng AHP + TOPSIS.

Chạy: `docker compose up -d` rồi `streamlit run app.py`.
Menu thanh bên: Danh sách bộ (bấm một bộ để vào màn thông tin của bộ) và Dữ liệu (dùng chung cho mọi bộ).
Giao diện nền tối đặt trong .streamlit/config.toml.
"""
import streamlit as st

from src.ui import APP_CSS

st.set_page_config(page_title="Chọn mặt bằng siêu thị tiện lợi", layout="wide")
st.markdown(APP_CSS, unsafe_allow_html=True)

# Không đặt icon cho st.Page: icon của trang được Streamlit tải về làm favicon từ fonts.gstatic.com, trái với yêu cầu chạy offline.
list_page = st.Page("views/danh_sach_bo.py", title="Danh sách bộ", default=True)
data_page = st.Page("views/du_lieu.py", title="Dữ liệu")
detail_page = st.Page("views/chi_tiet_bo.py", title="Thông tin bộ")

page = st.navigation([list_page, data_page, detail_page], position="hidden")
with st.sidebar:
    st.header("Chọn mặt bằng")
    st.caption("AHP + TOPSIS cho cửa hàng tiện lợi")
    st.page_link(list_page, label="Danh sách bộ", icon=":material/list:")
    st.page_link(data_page, label="Dữ liệu", icon=":material/table:")
page.run()
