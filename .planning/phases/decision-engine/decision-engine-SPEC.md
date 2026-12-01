# Phase `decision-engine`: Bộ máy quyết định AHP–TOPSIS với độ lệch nhu cầu — Specification

**Tạo lúc:** 2026-11-24 (tách từ `store-location-SPEC.md`)
**Requirements:** 3 đã chốt

## Mục tiêu (Goal)

Một bộ hàm kiểm chứng được: nhận giá thuê mong muốn `P*` và diện tích mong muốn `A*`, tính độ lệch cho từng mặt bằng, tính trọng số 8 tiêu chí bằng AHP và xếp hạng bằng TOPSIS, kết quả khớp bộ đối chiếu tính tay/Excel và chạy được trên dữ liệu trong CSDL (giả lập trước, dữ liệu thật ở phase `real-data`).

## Bối cảnh (Background)

- Greenfield: chưa có mã nguồn.
- Giảng viên phản biện: người dùng chọn mặt bằng theo nhu cầu, không theo "càng lớn/càng rẻ càng tốt", và không dùng lọc cứng. Cách xử lý đã chốt trong `decision-engine-DESIGN.md`: độ lệch hai phía `d(x, p) = |x − p| / p`, đưa vào AHP–TOPSIS như tiêu chí chi phí.
- Dữ liệu và schema nằm ở phase `store-location` (PostgreSQL, Docker). Phase này đọc dữ liệu qua truy vấn; các hàm lõi nhận DataFrame/ma trận để test không cần CSDL.

## Requirements (Yêu cầu)

Xem bảng đầy đủ ở `decision-engine-REQUIREMENTS.md`:

1. **`REQ-NEED-01`** — độ lệch `d = |x − p| / p` cho giá thuê và diện tích; `d = 0` khi đúng nhu cầu; đối xứng hai phía; tham số ≤ 0 hoặc không phải số bị chặn; không mặt bằng nào bị loại; tham số mặc định gần trung vị dữ liệu.
2. **`REQ-AHP-01`** — ma trận 8×8 (28 cặp), trọng số dương tổng bằng 1, λmax/CI/CR (RI = 1,41), chỉ chạy TOPSIS khi CR ≤ 0,10; lưu được vào `TRONG_SO` và `BO_UU_TIEN.ty_so_cr`.
3. **`REQ-TOPSIS-01`** — chuẩn hóa đúng chiều (C1, C2, C5 chi phí; C3, C4, C6, C7, C8 lợi ích), điểm trong [0,1], xử lý cột hằng số, `D⁺ + D⁻ = 0`, 1 mặt bằng; khớp bộ đối chiếu tính tay/Excel.

## Ranh giới (Boundaries)

**Trong phạm vi (In scope):** hàm độ lệch; hàm AHP; hàm TOPSIS; bộ test đối chiếu; truy vấn lấy C1–C8 từ PostgreSQL; chốt `P*`, `A*` mặc định.

**Ngoài phạm vi (Out of scope):**
- Lọc cứng theo ngưỡng — giảng viên đã loại.
- Khoảng nhu cầu `[min; max]` cho diện tích — mỗi thuộc tính chỉ một tham số.
- Hàm độ lệch bất đối xứng (phạt thiếu nặng hơn thừa) — chưa có yêu cầu.
- Giao diện, giải thích, độ nhạy, demo offline — thuộc phase `demo-app`.
- Thu thập dữ liệu, schema CSDL — thuộc phase `store-location`.

## Ràng buộc (Constraints)

- Python + NumPy + Pandas; hàm lõi là hàm thuần, không phụ thuộc Streamlit.
- Kết quả TOPSIS phải đối chiếu được bằng tay hoặc Excel (chọn `A⁺`/`A⁻` theo min/max của cột là mặc định, [Inference] dễ kiểm tra nhất).
- Không có secret hoặc dữ liệu cá nhân trong git.

## Điểm còn mở (cần người dùng/nhóm)

- Giá trị mặc định `P*`, `A*`: chốt sau khi có dataset thật (`checkpoint:decision` ở `decision-engine-03`).
- Hỏi lại giảng viên xem độ lệch hai phía cho giá thuê có được chấp nhận không (nếu không: chuyển sang một phía, đổi một công thức ở `decision-engine-01`).
- `A⁺`/`A⁻` cho cột độ lệch: min/max theo dữ liệu hay `A⁺ = 0` (`checkpoint:decision` ở `decision-engine-01`).
- Ma trận AHP từ 3–5 người đánh giá hoặc ghi rõ là mô phỏng nội bộ (`BLK-02`).

## Tiêu chí nghiệm thu (Acceptance Criteria)

- [ ] Hai độ lệch tính đúng, đối xứng hai phía, không mặt bằng nào bị loại
- [ ] AHP 8×8 cho trọng số tổng bằng 1 và CR ≤ 0,10
- [ ] TOPSIS khớp bộ đối chiếu tính tay và xử lý đúng các ca biên
- [ ] Truy vấn lấy được C1–C8 từ PostgreSQL và chạy trọn luồng trên dữ liệu trong CSDL (giả lập)
- [ ] Test pass cho độ lệch (bằng 0, đối xứng, tham số sai), AHP và TOPSIS (cột hằng số, 1 mặt bằng)

---
*Tiếp theo: @gs-dev/workflows/plan-phase.md decision-engine*
