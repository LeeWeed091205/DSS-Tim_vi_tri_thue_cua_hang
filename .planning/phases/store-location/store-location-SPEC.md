# Phase `store-location`: CSDL, tiêu chí và dữ liệu mặt bằng — Specification

**Tạo lúc:** 2026-11-24 (thu hẹp sau khi tách `decision-engine` và `demo-app`)
**Requirements:** 2 đã chốt

## Mục tiêu (Goal)

Một CSDL PostgreSQL chạy bằng Docker theo ERD 10 bảng, bộ 8 tiêu chí có quy tắc đo rõ ràng từ các bảng/cột, bộ nạp CSV có validate và dữ liệu giả lập đúng ERD (đánh dấu SYNTHETIC) để `decision-engine` và `demo-app` phát triển trước; dữ liệu thật 10–20 mặt bằng nạp lúc cuối ở phase `real-data`.

## Bối cảnh (Background)

- Phase greenfield: repo mới chỉ có bộ công cụ `gs-dev` và `data/locations_synthetic.csv` (16 dòng giả lập, không phải dữ liệu thật).
- Đề tài: hỗ trợ chủ cửa hàng chọn mặt bằng để mở siêu thị tiện lợi. Khu vực dự kiến: Cầu Giấy, Hà Nội (chưa xác minh ranh giới hành chính hiện hành).
- Nhóm 4 người, 7 tuần, dữ liệu tự thu thập.
- Quyết định 2026-11-24: giữ ERD 10 bảng (ảnh dbdiagram.io người dùng gửi), PostgreSQL chạy bằng Docker. Chi tiết và các câu hỏi còn mở: `store-location-DESIGN.md`.
- Giá thuê và diện tích được giữ **giá trị gốc**; độ lệch so với nhu cầu tính ở phase `decision-engine`.

## Requirements (Yêu cầu)

1. **`REQ-DATA-01` — Bộ dữ liệu mặt bằng trong PostgreSQL**
   - Hiện tại (Current): chưa có CSDL; chỉ có CSV giả lập.
   - Mục tiêu (Target): một lệnh docker compose khởi động PostgreSQL và tạo 10 bảng từ `schema.sql`; bộ nạp CSV validate theo dòng; dữ liệu giả lập đúng ERD (đánh dấu `SYNTHETIC:`, gỡ được) gồm mặt bằng, đối thủ và tiện ích. Dữ liệu thật 10–20 mặt bằng thuộc phase `real-data`.
   - Acceptance: dữ liệu thiếu, sai kiểu hoặc ngoài thang (giá ≤ 0, diện tích ≤ 0) bị báo rõ theo từng dòng khi nạp; giá thuê và diện tích gốc giữ nguyên; mỗi bản ghi có nguồn (dữ liệu giả lập nhận biết bằng tiền tố `SYNTHETIC:`).

2. **`REQ-CRITERIA-01` — Bộ 8 tiêu chí**
   - Hiện tại: đề cương nêu giá thuê và diện tích kiểu "càng rẻ/càng lớn càng tốt".
   - Mục tiêu: 8 tiêu chí trong bảng `TIEU_CHI`: C1 độ lệch giá thuê và C2 độ lệch diện tích (chi phí); C3 mật độ dân số phường, C4 lưu lượng, C6 số tiện ích (trường, văn phòng, khu dân cư) trong 500 m, C7 chỗ để xe, C8 pháp lý (lợi ích); C5 số đối thủ trong 500 m (chi phí). Mỗi tiêu chí có quy tắc đo từ bảng/cột cụ thể.
   - Acceptance: bảng tiêu chí có tên, đơn vị, kiểu, quy tắc đo; tiêu chí quy đổi từ dữ liệu thô có rubric 1–5 hoặc quy tắc tính; không hai tiêu chí nào trùng ý nghĩa.

## Ranh giới (Boundaries)

**Trong phạm vi (In scope):**
- `schema.sql`, `docker-compose.yml`, seed `TIEU_CHI`; thu thập và nạp dữ liệu; quy tắc đo và rubric 8 tiêu chí; validate khi nạp; sinh dữ liệu giả lập vào PostgreSQL ngay sau khi dựng DB, vì chưa có dữ liệu thật (đánh dấu SYNTHETIC, thay CSV giả lập cũ); dữ liệu thật thu sau.

**Ngoài phạm vi (Out of scope):**
- Độ lệch, AHP, TOPSIS — phase `decision-engine`.
- UI, giải thích, độ nhạy, README demo, ảnh/video dự phòng — phase `demo-app`.
- Crawl dữ liệu quy mô lớn và gọi API trực tuyến khi demo — dữ liệu thu thập trước, lưu trong CSDL.
- Đổi sang SQLite hoặc MySQL, hoặc quay lại CSV làm nguồn chính.

## Ràng buộc (Constraints)

- PostgreSQL chạy bằng Docker Compose; mật khẩu CSDL không commit.
- Mỗi bản ghi dữ liệu phải có nguồn; dữ liệu định tính theo rubric 1–5.
- Không thêm bảng ngoài ERD 10 bảng khi chưa có yêu cầu mới.

## Điểm còn mở (cần người dùng/nhóm)

- Các câu hỏi trong mục "Câu hỏi còn mở" của `store-location-DESIGN.md` (nguồn bắt buộc, `ty_so_cr` NULL, CHECK, C4 thô hay điểm, `ten_mat_bang`, lưu ma trận AHP, driver Python): chốt bằng `checkpoint:decision` ở `store-location-01`.
- Ranh giới khảo sát Cầu Giấy và khả năng thu thập đủ 10–20 mặt bằng: chuyển sang phase `real-data` (`BLK-01`).
- Docker có chạy được trên máy các thành viên và máy demo không (`BLK-03`).

## Tiêu chí nghiệm thu (Acceptance Criteria)

- [ ] docker compose khởi động PostgreSQL và tạo đủ 10 bảng
- [ ] Bộ nạp báo lỗi theo dòng; dữ liệu giả lập đúng ERD nạp được, có tiền tố SYNTHETIC và gỡ được
- [ ] Bảng `TIEU_CHI` có 8 tiêu chí với kiểu lợi ích/chi phí đúng
- [ ] Mỗi tiêu chí có quy tắc đo từ bảng/cột và rubric nếu cần

---
*Tiếp theo: @gs-dev/workflows/plan-phase.md store-location*
