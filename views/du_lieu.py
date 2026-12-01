"""Trang Dữ liệu: bảng mặt bằng dùng chung cho mọi bộ ưu tiên."""
import streamlit as st

from src.ui import open_db, render_data

st.title("Dữ liệu mặt bằng")
st.caption("Dữ liệu dùng chung cho mọi bộ ưu tiên.")
conn, db_error = open_db()
if db_error:
    st.error(db_error)
try:
    render_data(conn)
finally:
    if conn is not None:
        conn.close()
