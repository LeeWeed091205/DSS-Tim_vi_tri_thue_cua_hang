---
phase: decision-engine
plan: 01
subsystem: other
tags: [topsis, deviation, scoring]
key-files:
  created:
    - src/scoring.py
    - src/topsis.py
    - tests/test_scoring.py
    - tests/test_topsis.py
    - tests/fixtures/topsis_reference.json
  modified: []
key-decisions:
  - "A⁺/A⁻ theo min/max của từng cột sau chuẩn hóa và nhân trọng số (user chọn Option A)"
  - "Giá thuê dùng độ lệch hai phía, chờ giảng viên xác nhận (user chọn Option 3)"
requirements-completed: [REQ-NEED-01, REQ-TOPSIS-01]
capabilities-touched: [need-deviation, location-ranking]
coverage:
  - id: D1
    description: "Độ lệch hai phía d = |x − p| / p: bằng 0 khi đúng nhu cầu, đối xứng, chặn tham số sai"
    requirement: "REQ-NEED-01"
    verification:
      - kind: unit
        ref: "tests/test_scoring.py (pytest)"
        status: pass
    human_judgment: false
  - id: D2
    description: "build_matrix dựng ma trận 8 cột C1..C8, giữ nguyên cột gốc, không loại mặt bằng nào"
    requirement: "REQ-NEED-01"
    verification:
      - kind: unit
        ref: "tests/test_scoring.py (pytest)"
        status: pass
    human_judgment: false
  - id: D3
    description: "TOPSIS khớp bộ đối chiếu tính độc lập từng bước (sai số ≤ 1e-6), điểm trong [0,1], đúng chiều lợi ích/chi phí"
    requirement: "REQ-TOPSIS-01"
    verification:
      - kind: unit
        ref: "tests/test_topsis.py::test_matches_reference_step_by_step (tests/fixtures/topsis_reference.json)"
        status: pass
    human_judgment: false
  - id: D4
    description: "Cột hằng số, D⁺ + D⁻ = 0 và 1 mặt bằng không chia cho 0"
    requirement: "REQ-TOPSIS-01"
    verification:
      - kind: unit
        ref: "tests/test_topsis.py (pytest)"
        status: pass
    human_judgment: false
completed: 2026-11-26
status: complete
---

# Summary — decision-engine-01

**Hàm độ lệch hai phía, dựng ma trận 8 tiêu chí và TOPSIS thuần đã cài xong, khớp bộ đối chiếu độc lập.**

## File

- Tạo: `src/scoring.py` (`deviation`, `build_matrix`, hằng số `CRITERIA`, `KINDS`), `src/topsis.py` (`topsis`), `tests/test_scoring.py`, `tests/test_topsis.py`, `tests/fixtures/topsis_reference.json`.

## Quyết định của user (2026-11-26)

- A⁺/A⁻: min/max theo dữ liệu (chuẩn TOPSIS, dễ đối chiếu Excel).
- Giá thuê: giữ hai phía, **chờ giảng viên xác nhận**; đổi sang một phía chỉ là một công thức trong `src/scoring.py::deviation`.

## Kết quả kiểm chứng (chạy thật 2026-11-26)

- `pytest tests/test_scoring.py tests/test_topsis.py -q`: 45 passed.
- Full suite `pytest tests -q`: 71 passed (gồm 26 test của `store-location`).
- Bộ đối chiếu `tests/fixtures/topsis_reference.json`: 4 phương án × 4 tiêu chí, số liệu chọn để chuẩn cột là số nguyên (6, 5, 5, 6), tính độc lập bằng phân số chính xác (module `fractions`) trong script riêng và đối chiếu tay một phương án (A1: D⁺ = 0,229976, D⁻ = 0,159025, C ≈ 0,4088). Test so từng bước (chuẩn hóa, có trọng số, A⁺, A⁻, D⁺, D⁻, C, hạng) với sai số 1e-6.
- Ví dụ từ DESIGN khớp: P* = 25, giá 30 → C1 = 0,20; giá 12 → C1 = 0,52.

## Ca biên đã xử lý và có test

- Tham số ≤ 0, `nan`, `inf`, chuỗi, `None`, `bool` bị chặn bằng `ValueError` có tên tham số (P*, A*).
- Cột có chuẩn bằng 0: không chia cho 0, không đóng góp; cột bằng nhau: không phân biệt phương án.
- D⁺ + D⁻ = 0: điểm 0,5 cho mọi phương án [đề xuất, ghi trong docstring]; đồng điểm đồng hạng.
- 1 phương án: trả phương án đó với hạng 1, điểm `None`.
- Trọng số phải dương, tổng 1 (sai số 1e-6); `kinds` nhận `benefit/cost` hoặc `Loi_ich/Chi_phi` (tên trong CSDL).

## Deviations và lưu ý

- Ngoài PLAN: `topsis(..., return_details=True)` trả thêm ma trận chuẩn hóa, ma trận có trọng số, A⁺, A⁻ (để test đối chiếu từng bước; không đổi kết quả mặc định).
- `topsis` là hàm thuần, không import `scoring`; liên kết `build_matrix` → `topsis` được kiểm bằng test tích hợp (`test_pipeline_build_matrix_then_topsis`).
- `build_matrix` yêu cầu cột `gia_thue_tr`, `dien_tich_m2` (giá trị gốc) và `C3..C8` đã quy đổi; `decision-engine-03` (`load_decision_matrix`) phải cung cấp đúng các cột này.
- Điểm TOPSIS với A⁺/A⁻ theo dữ liệu không so sánh trực tiếp giữa các lần đổi P*, A* (hệ quả của Option A).
- Kết quả `topsis` là DataFrame có cột `d_plus`, `d_minus`, `score`, `rank`.

## Ảnh hưởng PLAN khác

Không có (không lệch PLAN).
