---
phase: demo-app
plan: 04
subsystem: other
tags: [readme, seed, offline, backup, docker]
key-files:
  created:
    - db/seed_demo.sql
    - docs/demo-backup/01-danh-sach-bo.png
    - docs/demo-backup/02-them-bo.png
    - docs/demo-backup/03-nhu-cau.png
    - docs/demo-backup/04-ahp.png
    - docs/demo-backup/05-ket-qua-bang.png
    - docs/demo-backup/06-ket-qua-bieu-do.png
    - docs/demo-backup/07-giai-thich.png
    - docs/demo-backup/08-do-nhay-bang.png
    - docs/demo-backup/09-do-nhay-bieu-do.png
    - docs/demo-backup/10-du-lieu.png
    - docs/demo-backup/11-do-nhay-modal-thong-tin-kich-ban.png
    - docs/demo-backup/12-do-nhay-chon-kich-ban.png
  modified:
    - README.md
    - app.py
key-decisions:
  - "Demo dự phòng là ảnh chụp các bước chính (user chọn 2026-12-01), không dùng video"
  - "README của demo gộp vào đầu README.md (user chọn 2026-12-01); phần tài liệu bộ công cụ gs-dev giữ nguyên bên dưới, dưới tiêu đề 'Bộ công cụ gs-dev'"
requirements-completed: [REQ-OFFLINE-01]
capabilities-touched: [reproducible-demo]
coverage:
  - id: D1
    description: "README ghi đúng thứ tự: cài khi còn mạng, tạo .env, docker compose up -d, nạp dữ liệu, streamlit run app.py, chạy test, demo dự phòng"
    requirement: "REQ-OFFLINE-01"
    verification:
      - kind: manual
        ref: "README.md (mục 'Chạy demo — đúng thứ tự'; chứa 'docker compose up -d' và 'streamlit run app.py')"
        status: pass
    human_judgment: true
  - id: D2
    description: "Dump dữ liệu giả lập db/seed_demo.sql dựng lại được CSDL; không chứa mật khẩu"
    requirement: "REQ-OFFLINE-01"
    verification:
      - kind: manual
        ref: "Dựng PostgreSQL tạm (project dss_rebuild, cổng 5599, volume riêng): up --wait, nạp seed_demo.sql không lỗi, 16 mặt bằng, 61 đối thủ, 72 tiện ích, 5 khu vực, python -m src.run_ranking --ma-bo 1 in 16 mặt bằng, rồi down -v"
        status: pass
    human_judgment: false
  - id: D3
    description: "Toàn bộ test pass"
    requirement: "REQ-OFFLINE-01"
    verification:
      - kind: unit
        ref: "pytest tests -q: 241 passed (2026-12-01)"
        status: pass
    human_judgment: false
  - id: D4
    description: "Demo dự phòng: 12 ảnh các bước chính trong docs/demo-backup/"
    requirement: "REQ-OFFLINE-01"
    verification:
      - kind: manual
        ref: "docs/demo-backup/ (Playwright chụp từ app đang chạy, 1500×900)"
        status: pass
    human_judgment: false
  - id: D5
    description: "Không có mật khẩu hoặc dữ liệu cá nhân trong git"
    requirement: "REQ-OFFLINE-01"
    verification:
      - kind: manual
        ref: "Tìm giá trị POSTGRES_PASSWORD thật trong 204 file chưa bị gitignore: không có; .env bị gitignore; .env.example để trống mật khẩu; seed_demo.sql không có 'password'"
        status: pass
    human_judgment: false
  - id: D6
    description: "Sau khi image đã được kéo, demo chạy không cần internet (kiểm gián tiếp; chưa chạy thử thật khi tắt mạng trên máy demo)"
    requirement: "REQ-OFFLINE-01"
    verification:
      - kind: manual
        ref: "(1) Playwright chạy cả luồng (danh sách, thêm bộ, AHP, kết quả, độ nhạy, dữ liệu): 136 yêu cầu, tất cả tới localhost:8501, không yêu cầu nào ra ngoài (đã gỡ favicon tải từ fonts.gstatic.com bằng cách bỏ icon của st.Page); (2) docker compose up -d --wait --pull never dựng được trong project tạm: image postgres:16-alpine có sẵn trên máy; (3) pip chỉ cần ở Bước 0. KHÔNG tắt được mạng thật để thử"
        status: pass
    human_judgment: true
completed: 2026-12-01
status: complete
---

# Summary — demo-app-04

**README (gộp vào `README.md`), dump dữ liệu, 12 ảnh demo dự phòng và kiểm dựng lại từ đầu đã xong; kiểm "chạy không cần internet" làm gián tiếp, chưa thử thật khi tắt mạng.**

## File

- Tạo: `db/seed_demo.sql` (dump `pg_dump --data-only` 6 bảng, định dạng COPY, 14,6 KB), 12 ảnh trong `docs/demo-backup/`.
- Sửa: `README.md` (thêm mục demo ở đầu), `app.py` (bỏ `icon=` của `st.Page` để không tải favicon từ `fonts.gstatic.com`).

## Kết quả kiểm chứng (chạy thật 2026-12-01)

- `pytest tests -q`: 241 passed.
- Dựng lại từ đầu trong PostgreSQL tạm tách biệt (không đụng CSDL đang dùng): nạp `seed_demo.sql` không lỗi, số dòng 16/61/72/5, `python -m src.run_ranking --ma-bo 1` in đủ 16 mặt bằng. CSDL tạm đã bị xóa (`down -v`).
- Offline gián tiếp: toàn bộ luồng chỉ gọi `localhost` (không yêu cầu ngoài), Docker dựng được với `--pull never`.
- Không file nào ngoài `.env` chứa mật khẩu thật.

## Deviations và lưu ý

- **Task 3 làm một phần**: ảnh dự phòng do agent chụp (PLAN giao cho người). Việc chạy thử thật khi tắt mạng trên máy demo **chưa làm** (agent không tắt được mạng của máy); thay bằng kiểm gián tiếp ở trên. **[Inference]** kiểm gián tiếp cho thấy không có phụ thuộc mạng nào còn lại trong luồng đã thử, nhưng không chứng minh chạy được trên máy khác. `BLK-03` (Docker mới chạy thử trên máy này) giữ mở; user chốt verify phase dù chưa chạy thử máy demo.
- README của demo ban đầu là `README-DEMO.md` (vì `README.md` là README của gs-dev); sau đó user chọn gộp, file `README-DEMO.md` đã xóa. Lưu ý: sửa `README.md` có thể gây xung đột khi kéo cập nhật từ upstream `gs-dev`.
- `docker compose down -v` KHÔNG chạy trên CSDL thật; kiểm dựng lại dùng project Docker riêng.
- Dump chỉ gồm dữ liệu giả lập; không gồm `bo_uu_tien`, `nguoi_dung`, `trong_so`, `so_sanh_cap` (bộ mẫu do `run_ranking` hoặc giao diện tạo). Dump dữ liệu thật làm ở `real-data-03`.
- `pytest` xóa dữ liệu giả lập (test của `synthetic_data`); README đã nhắc nạp lại.

## Ảnh hưởng PLAN khác

- `real-data-03`: tạo `db/seed_real.sql` và cập nhật mục demo trong `README.md`, `docs/demo-backup/` theo dữ liệu thật.
