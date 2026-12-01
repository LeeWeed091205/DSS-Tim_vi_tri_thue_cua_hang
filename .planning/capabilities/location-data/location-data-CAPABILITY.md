# Capability `location-data`

| Field | Giá trị |
|-------|-------|
| **Tên hiển thị** | `Dữ liệu mặt bằng` |
| **Purpose** | `Quản lý dữ liệu các mặt bằng, đối thủ và tiện ích trong CSDL PostgreSQL chạy bằng Docker, nạp qua bộ nạp CSV có kiểm tra và có dữ liệu giả lập để phát triển.` |
| **Key files** | `db/schema.sql, docker-compose.yml, src/data_loader.py, src/synthetic_data.py, docs/data-quality.md` |
| **Cập nhật lần cuối** | `2026-12-01 — change: C4 bắt buộc` |

## Behaviors (hành vi hiện tại)

| ID | Hành vi | Bằng chứng | Nguồn |
|----|---------|-----------|-------|
| `BHV-01` | Một lệnh `docker compose up -d` khởi động PostgreSQL và tạo đủ 10 bảng của ERD cùng bảng `so_sanh_cap`, kèm 8 tiêu chí. | `.planning/phases/store-location/store-location-VERIFICATION.md` | `verified` |
| `BHV-02` | CSDL từ chối giá thuê, diện tích, giá/diện tích mong muốn không dương và trọng số ngoài khoảng (0, 1). | `db/check_constraints.sql` | `verified` |
| `BHV-03` | Giá thuê và diện tích gốc nằm ở `mat_bang`; độ lệch không có cột lưu. | `db/schema.sql` | `verified` |
| `BHV-04` | Bộ nạp CSV báo lỗi theo file, dòng và trường khi dữ liệu thiếu, sai kiểu hoặc ngoài thang (giá ≤ 0, diện tích ≤ 0, ngày sai, enum sai, khoảng cách âm) và không nạp gì khi có lỗi. | `tests/test_data_loader.py` | `verified` |
| `BHV-05` | Bộ nạp luôn bắt buộc `nguon_url` và `ngay_thu_thap`, dù CSDL cho phép NULL. | `tests/test_data_loader.py` | `verified` |
| `BHV-06` | Dữ liệu giả lập sinh tái lập được theo `seed`, mọi bản ghi mang tiền tố `SYNTHETIC:`, nạp vào PostgreSQL và gỡ được mà không đổi dữ liệu thật. | `tests/test_synthetic_data.py` | `verified` |
| `BHV-07` | `mat_bang.luot_qua_lai_gio` (C4) bắt buộc: CSDL từ chối NULL (`NOT NULL`) và bộ nạp báo lỗi theo file, dòng, trường khi thiếu. | `tests/test_criteria_query.py::test_db_rejects_missing_traffic`, `tests/test_data_loader.py::test_missing_traffic_is_required` | `verified` |

Nguồn: `verified` | `inferred-from-code` | `declared-by-user`

## Lịch sử thay đổi

| Ngày | Phase | Thay đổi |
|------|-------|----------|
| `2026-11-26` | `store-location` | `+BHV-01, +BHV-02, +BHV-03, +BHV-04, +BHV-05, +BHV-06` |
| `2026-12-01` | `change: C4 bắt buộc` | `+BHV-07` |
