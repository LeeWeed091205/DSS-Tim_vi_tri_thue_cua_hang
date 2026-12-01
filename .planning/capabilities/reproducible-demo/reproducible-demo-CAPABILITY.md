# Capability `reproducible-demo`

| Field | Giá trị |
|-------|-------|
| **Tên hiển thị** | `Demo tái lập được` |
| **Purpose** | `Dựng lại và chạy demo bằng một thứ tự lệnh có tài liệu (Docker cho CSDL, Streamlit cho giao diện), có dump dữ liệu và ảnh chụp dự phòng.` |
| **Key files** | `README.md, db/seed_demo.sql, docs/demo-backup/, docker-compose.yml, .env.example` |
| **Cập nhật lần cuối** | `2026-12-01 — phase demo-app` |

## Behaviors (hành vi hiện tại)

| ID | Hành vi | Bằng chứng | Nguồn |
|----|---------|-----------|-------|
| `BHV-01` | README ghi đúng thứ tự: cài khi còn mạng, tạo `.env`, `docker compose up -d`, nạp dữ liệu, `streamlit run app.py`, chạy test, demo dự phòng, kết nối DBeaver. | `README.md`, `.planning/phases/demo-app/demo-app-VERIFICATION.md` | `verified` |
| `BHV-02` | `db/seed_demo.sql` (dữ liệu giả lập 6 bảng) nạp được vào CSDL mới dựng từ `db/schema.sql`: ra 16 mặt bằng, 61 đối thủ, 72 tiện ích, 5 khu vực và `python -m src.run_ranking --ma-bo 1` in đủ 16 mặt bằng; không chứa mật khẩu. | `.planning/phases/demo-app/demo-app-04-SUMMARY.md` | `verified` |
| `BHV-03` | Có 12 ảnh demo dự phòng các bước chính trong `docs/demo-backup/`. | `docs/demo-backup/` | `verified` |
| `BHV-04` | Luồng giao diện chỉ gọi `localhost` (không tải tài nguyên ngoài) và CSDL dựng được từ image có sẵn bằng `docker compose up -d --pull never`; chưa thử thật khi tắt mạng trên máy demo (BLK-03). | `.planning/phases/demo-app/demo-app-VERIFICATION.md` | `verified` |

Nguồn: `verified` | `inferred-from-code` | `declared-by-user`

## Lịch sử thay đổi

| Ngày | Phase | Thay đổi |
|------|-------|----------|
| `2026-12-01` | `demo-app` | `+BHV-01, +BHV-02, +BHV-03, +BHV-04` |
