---
phase: store-location
plan: 02
subsystem: database
requirements-completed: [REQ-DATA-01]
capabilities-touched: [location-data]
coverage:
  - id: D1
    description: "Bộ nạp CSV validate theo dòng (file, dòng, trường), nạp trong một giao dịch"
    requirement: "REQ-DATA-01"
    verification:
      - kind: unit
        ref: "tests/test_data_loader.py (pytest, 15 test)"
        status: pass
    human_judgment: false
  - id: D2
    description: "Dữ liệu giả lập đúng ERD, tiền tố SYNTHETIC:, nạp và gỡ không đụng dữ liệu thật"
    requirement: "REQ-DATA-01"
    verification:
      - kind: unit
        ref: "tests/test_synthetic_data.py (pytest, 11 test, gồm 3 test tích hợp PostgreSQL Docker)"
        status: pass
    human_judgment: false
completed: 2026-11-26
status: complete
---

# Summary — store-location-02

**Ngày:** 2026-11-26 · **Trạng thái:** hoàn thành, chờ review-execution

Bộ nạp CSV validate theo dòng và dữ liệu giả lập (`SYNTHETIC:`) đúng ERD nạp thẳng vào PostgreSQL, gỡ được; CSV giả lập cũ đã xóa sau khi user xác nhận.

## File

- Tạo: `requirements.txt`, `src/data_loader.py`, `tests/test_data_loader.py`, `src/synthetic_data.py`, `tests/test_synthetic_data.py`, `docs/data-quality.md`, `data/collected/mat_bang.csv`, `data/collected/mat_bang_doi_thu.csv`, `data/collected/mat_bang_tien_ich.csv` (3 CSV chỉ có tiêu đề).
- Ngoài `files_modified` của PLAN: `pytest.ini` (`pythonpath = .` để lệnh `pytest tests/...` import được `src.*`), `src/__init__.py` (rỗng).
- Xóa: `data/locations_synthetic.csv` (user xác nhận 2026-11-26; file chưa commit nên không khôi phục từ git).

## Kết quả kiểm chứng (chạy thật 2026-11-26)

- Full test suite `pytest tests -q`: 26 passed (15 test validate không cần CSDL, 11 test dữ liệu giả lập gồm 3 test tích hợp trên PostgreSQL Docker).
- Mỗi ca lỗi (giá thuê 0, diện tích âm, thiếu nguồn, ngày sai định dạng, nan/inf, enum sai, khoảng cách âm, `dia_chi` không có trong `mat_bang.csv`) báo đúng tên file, số dòng, tên trường.
- `python -m src.data_loader --dir data/collected` trên 3 file chỉ có tiêu đề: in "Không có dòng dữ liệu nào để nạp", thoát mã 0.
- `python -m src.synthetic_data load`: n=16, seed=2026 → 16 `mat_bang`, 61 `doi_thu`, 72 `tien_ich`, 5 `khu_vuc`. Số dòng `SYNTHETIC:` = 16; dòng không giả lập = 0 trước và sau khi nạp rồi gỡ (test cũng kiểm với một dòng "thật" cô lập, dọn sau test).
- `purge_synthetic` đưa mọi bảng giả lập về 0, không chạm dòng khác. Nạp lặp không nhân đôi.
- CSDL hiện đang có 16 mặt bằng giả lập (nạp lại sau lần chạy test cuối).

## Quyết định của user

- Task 3: dữ liệu giả lập hợp lý, xóa `data/locations_synthetic.csv`.

## Deviations và lưu ý

- Lỗi tìm ra khi kiểm chứng và đã sửa: `conn.transaction()` của psycopg 3 chỉ là savepoint khi người gọi đã mở giao dịch ngầm (vd vừa SELECT), nên dữ liệu có thể không được commit. Đã thêm `commit_if_needed(conn)` sau mỗi giao dịch trong `load_frames` và `purge_synthetic`. Người dùng thư viện sau này (`demo-app`, `weights_store`) nên dùng kết nối autocommit hoặc gọi `commit()` sau khi ghi.
- `src/data_loader.py` có `connect_from_env()` (đọc `.env` hoặc biến môi trường, cổng từ `POSTGRES_PORT`). `demo-app-01` dự kiến tạo `src/db.py` với `get_connection()` riêng: nên tái dùng hàm này thay vì viết lại.
- Console Windows mặc định cp1252 không in được tiếng Việt: CLI ép stdout/stderr về UTF-8.
- `pytest` chưa cài trên máy, đã `pip install pytest` (9.2.0); `requirements.txt` ghi phiên bản đã dùng (psycopg 3.3.9, pandas 2.3.3, numpy 2.4.0, pytest 9.2.0).
- `mat_bang.csv` có thêm cột `dan_so`, `dien_tich_km2` để tạo khu vực mới khi chưa có trong CSDL (khu vực đã có thì tra theo `ten_phuong` + `quan_huyen`).
- Dải giá thuê, diện tích và mật độ dân số của dữ liệu giả lập là giả định ghi trong code và `docs/data-quality.md`, không phải số liệu thị trường.
- Chạy `pytest` gỡ dữ liệu giả lập đang có trong CSDL (test tích hợp dùng chung bảng); nạp lại bằng `python -m src.synthetic_data load`.
- Số dòng đối thủ/tiện ích giả lập trong 500 m có thể bằng 0 (khoảng cách sinh 40–900 m).

## Ảnh hưởng PLAN khác

- `demo-app-01`: `src/db.py` nên tái dùng `data_loader.connect_from_env` và lưu ý commit khi ghi (xem Deviations). Chưa sửa PLAN, chờ user quyết định ở review-execution.
- `decision-engine-02` (`weights_store.save_weights`): cần commit tường minh hoặc kết nối autocommit, cùng lý do trên.
