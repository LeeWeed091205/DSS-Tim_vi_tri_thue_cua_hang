# Phase `demo-app`: Demo Streamlit DSS chọn địa điểm cửa hàng — Specification

**Tạo lúc:** 2026-11-24 (tách từ `store-location-SPEC.md`)
**Requirements:** 4 đã chốt

## Mục tiêu (Goal)

Một demo Streamlit chạy cục bộ trên PostgreSQL (Docker): người dùng nhập giá thuê mong muốn và diện tích mong muốn, hệ thống xếp hạng 10–20 mặt bằng bằng AHP–TOPSIS trên 8 tiêu chí, giải thích kết quả, cho thử kịch bản độ nhạy, và có bản dự phòng khi không dựng được Docker.

## Bối cảnh (Background)

- Phase tích hợp: dùng dữ liệu và schema của `store-location`, hàm lõi của `decision-engine`.
- Nhóm 4 người, 7 tuần; ưu tiên chất lượng dữ liệu và thuật toán hơn giao diện, UI giữ gọn.
- Quyết định 2026-11-24: giữ ERD 10 bảng; dùng PostgreSQL chạy bằng Docker; offline nghĩa là không cần internet khi demo (sau khi kéo image sẵn), có dump và ảnh/video dự phòng.

## Requirements (Yêu cầu)

Xem bảng đầy đủ ở `demo-app-REQUIREMENTS.md`:

1. **`REQ-UI-01`** — xem dữ liệu từ CSDL, nhập 2 tham số, thấy cột độ lệch, nhập AHP, chạy xếp hạng, bảng kết quả, ít nhất một biểu đồ; lỗi hiển thị mà app không dừng.
2. **`REQ-EXPLAIN-01`** — điểm, thứ hạng, ≥2 điểm mạnh và ≥2 điểm yếu, độ lệch so với mong muốn, lý do đề xuất mặt bằng đứng đầu và cảnh báo quyết định cuối thuộc người dùng.
3. **`REQ-SENSITIVITY-01` (P1)** — ≥3 kịch bản (một đổi trọng số, một đổi tham số nhu cầu), chỉ ra mặt bằng đổi hạng và yếu tố gây ra.
4. **`REQ-OFFLINE-01`** — một thứ tự lệnh tài liệu hóa (Docker Compose rồi `streamlit run app.py`); test pass; README, `schema.sql`, `seed.sql`/dump, ảnh hoặc video demo dự phòng.

## Ranh giới (Boundaries)

**Trong phạm vi (In scope):** app Streamlit cục bộ, kết nối PostgreSQL, biểu đồ so sánh (Plotly), giải thích, độ nhạy, Docker Compose, test, README, demo dự phòng.

**Ngoài phạm vi (Out of scope):**
- Bản đồ, xuất PDF/Excel, so sánh 2 địa điểm — mở rộng nếu còn thời gian sau phần lõi.
- Dự báo doanh thu/lợi nhuận.
- Nền tảng đăng tin hoặc quản lý bất động sản; deploy lên server/cloud.
- Lọc cứng theo ngưỡng — giảng viên đã loại.

## Ràng buộc (Constraints)

- Python + Streamlit + Pandas + NumPy + Plotly; PostgreSQL chạy bằng Docker Compose; không phụ thuộc internet khi demo sau khi image đã kéo.
- Mỗi bản ghi dữ liệu có nguồn; không có secret hoặc dữ liệu cá nhân trong git (mật khẩu CSDL demo lấy từ biến môi trường hoặc `.env` không commit).

## Điểm còn mở (cần người dùng/nhóm)

- Máy chạy demo có cài Docker không? [Unverified] (`BLK-03`, xem `store-location-STATE.md`).
- Có dựng sẵn ảnh/video demo dự phòng khi Docker không chạy: chốt ở `demo-app-04`.

## Tiêu chí nghiệm thu (Acceptance Criteria)

- [ ] App chạy được với PostgreSQL trong Docker, có biểu đồ và hiển thị lỗi đầu vào
- [ ] Mỗi mặt bằng có giải thích điểm mạnh, điểm yếu và độ lệch
- [ ] Có ít nhất ba kịch bản độ nhạy, gồm một kịch bản đổi tham số nhu cầu
- [ ] Test, README, `schema.sql`, `seed.sql`/dump và demo dự phòng sẵn sàng

---
*Tiếp theo: @gs-dev/workflows/plan-phase.md demo-app*
