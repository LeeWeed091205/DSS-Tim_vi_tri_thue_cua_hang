# Phase `real-data`: Dữ liệu thật và chốt demo — Specification

**Tạo lúc:** 2026-11-25 (tách từ `store-location`)
**Requirements:** 2 đã chốt

## Mục tiêu (Goal)

Bộ dữ liệu thật 10–20 mặt bằng trong một khu vực, mỗi bản ghi có nguồn, được nạp vào PostgreSQL và khóa; xếp hạng và demo chạy lại trên dữ liệu thật thay cho dữ liệu giả lập.

## Bối cảnh (Background)

- Chưa có dữ liệu thật khi bắt đầu dự án. Quyết định 2026-11-25: logic (`decision-engine`) và giao diện (`demo-app`) chạy trước trên dữ liệu giả lập (tiền tố `SYNTHETIC:`) trong các bảng của ERD; dữ liệu thật chỉ nạp vào lúc cuối cùng, ở phase này.
- Schema, bộ nạp validate và dữ liệu giả lập do phase `store-location` cung cấp; hàm lõi do `decision-engine`; ứng dụng và README do `demo-app`.
- Khu vực dự kiến: Cầu Giấy, Hà Nội (chưa xác minh ranh giới hành chính hiện hành). Nhóm 4 người, dữ liệu tự thu thập.

## Requirements (Yêu cầu)

Xem bảng đầy đủ ở `real-data-REQUIREMENTS.md`:

1. **`REQ-DATA-02`** — 10–20 mặt bằng thật cùng khu vực, có nguồn và ngày thu thập, nạp qua bộ nạp validate, báo cáo chất lượng chỉ tính dữ liệu thật, nhóm xác nhận khóa dataset.
2. **`REQ-REAL-01`** — chạy lại độ lệch, AHP, TOPSIS và demo trên dữ liệu thật: khớp tính tay cho ít nhất 3 mặt bằng, chốt lại P*/A* mặc định, dump dữ liệu thật, cập nhật README và demo dự phòng.

## Ranh giới (Boundaries)

**Trong phạm vi (In scope):** thu thập dữ liệu thật; nạp và validate; báo cáo chất lượng; khóa dataset; chạy lại xếp hạng trên dữ liệu thật; chốt lại P*/A*; dump dữ liệu thật; cập nhật README và demo dự phòng.

**Ngoài phạm vi (Out of scope):**
- Thay đổi schema, hàm độ lệch/AHP/TOPSIS hoặc giao diện — thuộc các phase trước (sửa qua plan mới nếu phát hiện lỗi).
- Crawl dữ liệu quy mô lớn hoặc gọi API trực tuyến khi demo.
- Dùng dữ liệu giả lập thay dữ liệu thật trong báo cáo kết quả.

## Ràng buộc (Constraints)

- Mỗi bản ghi dữ liệu thật phải có nguồn và ngày thu thập; không trộn khu vực chỉ để đủ số lượng.
- Dữ liệu thật không mang tiền tố `SYNTHETIC:`; dữ liệu giả lập phân biệt và gỡ được bằng `purge_synthetic`.
- Không có secret hoặc dữ liệu cá nhân trong git (dump không chứa mật khẩu).

## Điểm còn mở (cần người dùng/nhóm)

- Ranh giới khảo sát Cầu Giấy và khả năng thu thập đủ 10–20 mặt bằng: cần thu thập thử 5 bản ghi trước (`BLK-01`).
- Giữ hay gỡ dữ liệu giả lập sau khi khóa dataset thật (quyết định ở `real-data-02`).
- P*, A* mặc định trên dữ liệu thật (quyết định ở `real-data-03`).

## Tiêu chí nghiệm thu (Acceptance Criteria)

- [ ] 10–20 mặt bằng thật cùng khu vực, có nguồn, nạp không lỗi validate
- [ ] Báo cáo chất lượng dữ liệu thật; dataset được nhóm xác nhận khóa
- [ ] Xếp hạng trên dữ liệu thật khớp tính tay cho ít nhất 3 mặt bằng
- [ ] P*, A* mặc định chốt lại; có `db/seed_real.sql`; README và demo dự phòng cập nhật

---
*Tiếp theo: @gs-dev/workflows/review-plan.md (PLAN đã có, xem real-data-STATE.md)*
