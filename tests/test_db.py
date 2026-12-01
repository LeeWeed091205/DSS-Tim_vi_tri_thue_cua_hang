"""Test kết nối CSDL của ứng dụng: lỗi rõ ràng, không lộ mật khẩu."""
import pytest

from src.db import DatabaseError, get_connection

WRONG = "mat-khau-sai-9f3k2"


def test_missing_password_reports_clearly(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)  # thư mục không có file .env
    monkeypatch.delenv("POSTGRES_PASSWORD", raising=False)
    with pytest.raises(DatabaseError, match="POSTGRES_PASSWORD"):
        get_connection()


def test_wrong_password_reports_clearly_without_leaking_it(monkeypatch):
    monkeypatch.setenv("POSTGRES_PASSWORD", WRONG)
    with pytest.raises(DatabaseError) as exc:
        get_connection()
    message = str(exc.value)
    assert WRONG not in message and WRONG not in repr(exc.value)
    assert "mật khẩu" in message or "docker compose up -d" in message  # sai mật khẩu, hoặc CSDL chưa chạy


def test_unreachable_database_points_to_docker_compose(monkeypatch):
    monkeypatch.setenv("POSTGRES_PASSWORD", WRONG)
    monkeypatch.setenv("POSTGRES_PORT", "1")  # cổng không có dịch vụ nào lắng nghe
    with pytest.raises(DatabaseError, match="docker compose up -d") as exc:
        get_connection()
    assert WRONG not in str(exc.value)


def test_connects_with_env_file():
    try:
        conn = get_connection()
    except DatabaseError as e:
        pytest.skip(f"CSDL chưa chạy: {e}")
    with conn:
        assert conn.execute("SELECT 1").fetchone() == (1,)
