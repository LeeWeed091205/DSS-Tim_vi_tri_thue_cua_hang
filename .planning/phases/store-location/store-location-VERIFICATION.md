# Verification Phase store-location

**Ngày:** 2026-11-26
**Kết quả:** pass

Kiểm chứng trên môi trường dựng mới: `docker compose down -v` rồi `docker compose up -d`, sau đó chạy lại toàn bộ kiểm tra; `pytest tests -q` = 26 passed.

## Preserved (hành vi cũ không được vỡ)
| BHV | Hành vi | Kết quả | Bằng chứng đã chạy lại |
|-----|---------|--------|------------------------|
| — | Phase greenfield, `must_haves.preserved` rỗng | n/a | — |

## Truths
| Truth | Kết quả | Bằng chứng |
|-------|--------|----------|
| Một lệnh `docker compose up -d` khởi động PostgreSQL và tạo đủ 10 bảng ERD | pass | Dựng mới: container healthy; 10 bảng ERD đều có (đếm thiếu = 0); tổng 11 bảng vì thêm `so_sanh_cap` (Q5, user duyệt) |
| `tieu_chi` có đúng 8 dòng C1–C8, C1/C2/C5 chi phí, C3/C4/C6/C7/C8 lợi ích | pass | `C1=Chi_phi C2=Chi_phi C3=Loi_ich C4=Loi_ich C5=Chi_phi C6=Loi_ich C7=Loi_ich C8=Loi_ich`, count = 8 |
| Giá thuê và diện tích gốc ở `mat_bang`; độ lệch không có cột lưu | pass | `mat_bang` có `gia_thue_tr`, `dien_tich_m2`; số cột tên chứa lech/deviation = 0 |
| Mọi Câu hỏi còn mở của DESIGN có quyết định trong Decisions log | pass | `store-location-STATE.md`: Q1–Q6, Q8 (2026-11-26), Q7/Q9/Q10 (2026-11-25) |
| `docs/data-dictionary.md` ghi quy tắc đo C1–C8 | pass | 8 dòng C1–C8 khớp `db/seed_criteria.sql`; có mục "Chạy CSDL" |
| Bộ nạp đọc 3 CSV và nạp PostgreSQL trong một giao dịch | pass | `load_directory` chạy trên 3 file mẫu rỗng không lỗi; `test_data_loader.py` 15 test pass; tích hợp nạp qua `load_frames` trong `test_synthetic_data.py` |
| Dòng thiếu trường, sai kiểu, giá ≤ 0, diện tích ≤ 0 báo theo file, dòng, trường | pass | Test từng ca (giá 0, diện tích âm, thiếu nguồn, ngày sai, nan/inf, enum sai, khoảng cách âm, `dia_chi` lạ) |
| Sinh dữ liệu giả lập đúng ERD (cột thô) và nạp thẳng vào PostgreSQL | pass | `load_synthetic`: 16 mặt bằng, 61 đối thủ, 72 tiện ích, 5 phường |
| Mọi bản ghi giả lập có `nguon_url` bắt đầu `SYNTHETIC:`; có lệnh gỡ không đụng dữ liệu thật | pass | Test `load_then_purge_leaves_real_data_untouched`; dòng không giả lập trước = sau |
| CSV giả lập cũ chỉ xóa sau khi user xác nhận | pass | Xóa 2026-11-26 sau "Hợp lý, xóa CSV cũ"; `data/locations_synthetic.csv` không còn, `data/collected/` còn nguyên |

Không có truth `[e2e]` (phase không có giao diện).

## Artifacts
| Path | Kết quả | Ghi chú |
|------|--------|-------|
| `db/schema.sql` (contains `CREATE TABLE mat_bang`) | pass | |
| `docker-compose.yml` (contains `docker-entrypoint-initdb.d`) | pass | |
| `db/seed_criteria.sql` | pass | 8 dòng |
| `docs/data-dictionary.md` | pass | |
| `src/data_loader.py` (exports `validate_mat_bang`, `load_directory`) | pass | import chạy được |
| `src/synthetic_data.py` (exports `generate_synthetic`, `load_synthetic`, `purge_synthetic`) | pass | import chạy được |
| `tests/test_data_loader.py`, `tests/test_synthetic_data.py` | pass | |
| `db/check_constraints.sql`, `.env.example`, `.gitignore` | pass | `.env` bị ignore; `.env.example` không có mật khẩu |

## Key links
| From → To | Kết quả | Ghi chú |
|-----------|--------|-------|
| `docker-compose.yml` → `db/schema.sql` | pass | volume `/docker-entrypoint-initdb.d` |
| `db/seed_criteria.sql` → `docs/data-dictionary.md` | pass | `ma_ky_hieu` C1..C8 khớp |
| `src/data_loader.py` → `db/schema.sql` | pass | cột CSV khớp bảng `mat_bang`, `doi_thu`, `tien_ich` |
| `src/synthetic_data.py` → `src/data_loader.py` | pass | gọi `validate_mat_bang`, `load_frames` |

## Bao phủ requirement
| REQ-ID | Kết quả | SUMMARY sở hữu |
|--------|--------|---------------|
| `REQ-DATA-01` | pass | `store-location-01`, `store-location-02` |
| `REQ-CRITERIA-01` | pass | `store-location-01` |

(Phần frontmatter `requirements-completed`/`coverage` của hai SUMMARY được bổ sung lúc verify vì lúc execute viết thiếu.)

## Gaps
- Không có gap chặn. Các điểm chờ nhóm xử lý (không phải gap của phase này):
  - Ngưỡng rubric C4, C7, C8 trong `docs/data-dictionary.md` là đề xuất, nhóm chưa duyệt.
  - Kiểu của `doi_thu.loai_hinh` và `tien_ich.quy_mo` tạm `VARCHAR(50)`, chưa đối chiếu ảnh ERD.
  - Docker mới kiểm trên máy phát triển (cổng 5433), chưa kiểm trên máy demo (`BLK-03`).
  - REQ-DATA-01 nói "10 bảng": thực tế 11 bảng (thêm `so_sanh_cap` theo Q5); REQUIREMENTS chưa cập nhật chữ.
