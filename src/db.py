"""Kết nối PostgreSQL cho ứng dụng Streamlit.

Tái dùng `src.data_loader.connect_from_env` (đọc POSTGRES_* từ biến môi trường hoặc file .env không commit);
ở đây chỉ đổi lỗi kết nối thành `DatabaseError` có thông báo thân thiện và không lộ mật khẩu.
Hàm ghi vào CSDL phải gọi `src.data_loader.commit_if_needed(conn)` sau giao dịch.
"""
from __future__ import annotations

import psycopg

from src.data_loader import connect_from_env


class DatabaseError(Exception):
    """Không kết nối được CSDL; `str(e)` là thông báo hiển thị được cho người dùng."""


def get_connection():
    """Kết nối PostgreSQL; lỗi thì ném `DatabaseError` (không kèm mật khẩu hay chi tiết kết nối)."""
    try:
        return connect_from_env()
    except RuntimeError as e:  # thiếu POSTGRES_PASSWORD
        raise DatabaseError(str(e)) from None
    except psycopg.OperationalError as e:
        if "password authentication failed" in str(e):
            raise DatabaseError("Sai tên người dùng hoặc mật khẩu: kiểm tra POSTGRES_PASSWORD trong file .env "
                                "(PostgreSQL chỉ đọc mật khẩu khi tạo CSDL lần đầu)") from None
        raise DatabaseError("Không kết nối được CSDL: chạy `docker compose up -d` và kiểm tra POSTGRES_PORT "
                            "trong file .env") from None
