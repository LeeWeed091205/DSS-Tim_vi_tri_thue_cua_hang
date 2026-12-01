---
phase: store-location
plan: 01
subsystem: database
requirements-completed: [REQ-DATA-01, REQ-CRITERIA-01]
capabilities-touched: [location-data, evaluation-criteria]
coverage:
  - id: D1
    description: "docker compose up -d tạo 11 bảng (10 bảng ERD + so_sanh_cap), tieu_chi có 8 dòng C1-C8 đúng kieu_tc"
    requirement: "REQ-DATA-01"
    verification:
      - kind: manual
        ref: "docker compose up -d; psql đếm bảng = 11, tieu_chi = 8 (ghi ở phần Kết quả kiểm chứng)"
        status: pass
    human_judgment: false
  - id: D2
    description: "Ràng buộc CHECK chặn giá/diện tích/trọng số sai"
    requirement: "REQ-DATA-01"
    verification:
      - kind: manual
        ref: "db/check_constraints.sql: 5 lệnh đều báo lỗi CHECK"
        status: pass
    human_judgment: false
  - id: D3
    description: "docs/data-dictionary.md ghi quy tắc đo C1-C8 và mục Chạy CSDL"
    requirement: "REQ-CRITERIA-01"
    verification:
      - kind: manual
        ref: "grep 8 dòng C1-C8 và 'docker compose up -d'"
        status: pass
    human_judgment: true
completed: 2026-11-26
status: complete
---

# Summary — store-location-01

**Ngày:** 2026-11-26 · **Trạng thái:** hoàn thành, chờ review-execution

## Đã làm

- Task 1 và Task 2: 7 quyết định (Q1–Q6, Q8) ghi vào Decisions log của `store-location-STATE.md`.
- Task 3: tạo `db/schema.sql`, `db/seed_criteria.sql`, `db/check_constraints.sql`, `docker-compose.yml`, `.env.example`, `docs/data-dictionary.md`; thêm `.env`, `__pycache__/`, `*.pyc` vào `.gitignore`.

## Quyết định của user

| Câu | Chọn | Ghi chú |
|-----|------|---------|
| Q1 | `nguon_url`, `ngay_thu_thap` cho phép NULL | Khác đề xuất NOT NULL; bộ nạp phải bắt buộc |
| Q2 | `ty_so_cr` cho phép NULL | |
| Q3 | Áp dụng đủ CHECK | |
| Q4 | Thêm `mat_bang.ten_mat_bang` | |
| Q5 | Thêm bảng `so_sanh_cap` (bảng thứ 11) | Khác đề xuất; `decision-engine-02` và `demo-app-01` cần lưu/đọc ma trận ở bảng này |
| Q6 | psycopg 3 | Chưa kiểm cài trên Python 3.13 |
| Q8 | C4, C7, C8 quy đổi điểm 1–5 | Ngưỡng là đề xuất, nhóm duyệt |

## Kết quả kiểm chứng (chạy thật 2026-11-26)

- `docker compose up -d` thành công, container `store_dss_db` healthy.
- Số bảng trong schema `public` = 11 (10 bảng ERD + `so_sanh_cap`).
- `tieu_chi` có 8 dòng; C1, C2, C5 là `Chi_phi`, C3, C4, C6, C7, C8 là `Loi_ich`.
- `db/check_constraints.sql`: 5 lệnh đều báo lỗi CHECK đúng; không để lại dữ liệu.
- `.env` bị ignore (`git check-ignore .env` in ra `.env`).

## Deviations và lưu ý

- Cổng 5432 trên máy đã bị chương trình khác chiếm; `.env` cục bộ dùng `POSTGRES_PORT=5433`. `.env.example` vẫn để 5432.
- Cột của `doi_thu` và `tien_ich` ban đầu là suy đoán; đã đổi theo báo cáo (Google Doc): `doi_thu(ten_chuoi, loai_hinh, ...)`, `tien_ich(ten_ti, loai_ti, quy_mo, ...)`, dựng lại CSDL và kiểm lại (11 bảng, 8 tiêu chí). [Unverified] Kiểu của `loai_hinh`, `quy_mo` tạm là `VARCHAR(50)`; chưa đối chiếu ảnh ERD của user.
- Google Doc báo cáo đã sửa: 11 bảng, `SO_SANH_CAP`, `ten_mat_bang`, `ty_so_cr` NULL, `nhom_bien`, cột `MAT_BANG` theo ERD hiện tại, PostgreSQL Docker.
- Ngưỡng rubric C4, C7, C8 trong `docs/data-dictionary.md` là đề xuất, chưa được nhóm duyệt.
- Plan `decision-engine-02` (save_weights/load_matrix lưu `so_sanh_cap`) và `demo-app-01` (tab AHP nạp/lưu ma trận) đã sửa cho khớp Q5 ngày 2026-11-26; hai plan này đã được duyệt trước khi sửa nên user nên xem lại.
- BLK-03: Docker chạy được trên máy phát triển này; chưa kiểm trên máy demo.
- Full test suite: chưa có (chưa có mã Python nào); plan này kiểm bằng lệnh `psql`, `grep` và `db/check_constraints.sql` như ghi ở phần Kết quả kiểm chứng, không có `kind: unit`.
- File ngoài `files_modified`: `.env` (cục bộ, mật khẩu ngẫu nhiên, bị git ignore, không commit) và `.gitignore` có thêm `__pycache__/`, `*.pyc`.
- Q5 (bảng thứ 11 `so_sanh_cap`) làm `store-location-DESIGN.md` mục "Không làm" lệch với thực tế; cần cập nhật DESIGN.

## Review-execution (2026-11-26)

- Bước 1 (agent check): acceptance_criteria của Task 1–3 chạy lại đều pass (11 bảng, 8 tiêu chí đúng kiểu, `docker-entrypoint-initdb.d` có trong compose, `.env` bị ignore và không tracked, `.env.example` không có mật khẩu, từ điển có đủ 8 dòng C1–C8 và mục "Chạy CSDL").
- Bước 2: skip (plan không đụng UI/FE).
- Ảnh hưởng PLAN khác: `store-location-02` (dòng 82: "thiếu nguồn nếu Q1 chọn bắt buộc" mơ hồ vì Q1 chọn cho phép NULL; bộ nạp phải luôn bắt buộc `nguon_url` và `ngay_thu_thap`). `decision-engine-02` và `demo-app-01` đã sửa cho khớp Q5 ngay trong phiên này.
