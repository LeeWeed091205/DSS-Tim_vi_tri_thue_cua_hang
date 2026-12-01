---
phase: decision-engine
plan: 02
subsystem: other
tags: [ahp, consistency-ratio, weights, postgresql]
key-files:
  created:
    - src/ahp.py
    - src/weights_store.py
    - tests/test_ahp.py
    - tests/test_weights_store.py
    - data/ahp/default_matrix.csv
    - docs/ahp-survey.md
  modified: []
key-decisions:
  - "Ma trận AHP mặc định là mô phỏng nội bộ, ghi rõ trong docs/ahp-survey.md (user chọn 2026-11-27)"
requirements-completed: [REQ-AHP-01]
capabilities-touched: [ahp-weighting]
coverage:
  - id: D1
    description: "AHP tính trọng số dương tổng 1, λmax, CI, CR với RI(8) = 1,41; chặn ma trận sai"
    requirement: "REQ-AHP-01"
    verification:
      - kind: unit
        ref: "tests/test_ahp.py (pytest)"
        status: pass
    human_judgment: false
  - id: D2
    description: "Cổng CR: chỉ cho chạy TOPSIS khi CR ≤ 0,10, báo rõ ma trận chưa nhất quán"
    requirement: "REQ-AHP-01"
    verification:
      - kind: unit
        ref: "tests/test_ahp.py::test_can_run_topsis_threshold"
        status: pass
    human_judgment: false
  - id: D3
    description: "Ma trận mặc định có CR ≤ 0,10 và ghi rõ nguồn mô phỏng"
    requirement: "REQ-AHP-01"
    verification:
      - kind: manual
        ref: "python -c ahp_weights(data/ahp/default_matrix.csv) -> CR = 0,0123; docs/ahp-survey.md"
        status: pass
    human_judgment: true
  - id: D4
    description: "Lưu trọng số, CR, ma trận (28 ô) vào PostgreSQL; dữ liệu sai không ghi gì"
    requirement: "REQ-AHP-01"
    verification:
      - kind: unit
        ref: "tests/test_weights_store.py (pytest, PostgreSQL đang chạy)"
        status: pass
    human_judgment: false
completed: 2026-11-27
status: complete
---

# Summary — decision-engine-02

**AHP (trọng số, λmax, CI, CR, cổng CR ≤ 0,10), lưu trọng số vào CSDL và ma trận mặc định mô phỏng CR = 0,0123 đã xong.**

## File

- Tạo: `src/ahp.py` (`ahp_weights`, `consistency_ratio`, `aggregate_matrices`, `can_run_topsis`, `check_matrix`), `src/weights_store.py` (`save_weights`, `load_matrix`), `tests/test_ahp.py`, `tests/test_weights_store.py`, `data/ahp/default_matrix.csv`, `docs/ahp-survey.md`.

## Kết quả kiểm chứng (chạy thật 2026-11-27)

- `pytest tests/test_ahp.py tests/test_weights_store.py -q`: 38 passed (21 AHP, 17 lưu CSDL).
- Full suite `pytest tests -q`: 109 passed.
- `ahp_weights(data/ahp/default_matrix.csv)`: λmax = 8,1213, CI = 0,0173, CR = 0,0123. Trọng số C1..C8 = 0,1699 / 0,1195 / 0,1404 / 0,1699 / 0,1404 / 0,0702 / 0,0702 / 0,1195.
- Ca 3×3 bất nhất quán được đối chiếu với phép lặp lũy thừa (độc lập với `numpy.linalg.eig`).
- Sau test không còn dòng `TEST:` trong `bo_uu_tien` và `nguoi_dung`.

## Deviations và lưu ý

- `so_sanh_cap.gia_tri_saaty` là NUMERIC(10, 6): ô nửa trên không phải số nguyên Saaty (vd 1/3) bị làm tròn đến 1e-6. Tiêu chí "sai số 1e-9" của PLAN chỉ đạt khi nửa trên là số nguyên Saaty (test dùng ma trận như vậy); ma trận gộp bằng trung bình nhân được test ở sai số 1e-5. Không đổi schema.
- `ahp_weights` trả `AhpResult(weights, lambda_max, ci, cr)` (NamedTuple); `can_run_topsis` trả `(bool, thông báo)`.
- `save_weights` kiểm tra mọi đầu vào **trước** khi mở giao dịch; `ma_bo` không tồn tại → `ValueError`. Gọi không có `matrix` thì giữ nguyên ma trận đã lưu.
- **Ma trận mặc định là mô phỏng do AI đề xuất, chờ nhóm duyệt.** Mức ưu tiên thô (5, 3, 4, 5, 4, 2, 2, 3) làm ma trận "phẳng" (mọi ô trong 1/2…2).
- BLK-02: gỡ theo tín hiệu của PLAN (có ma trận CR ≤ 0,10, nguồn ghi rõ là mô phỏng); khi có khảo sát thật thì thay ma trận.

## Ảnh hưởng PLAN khác

- `decision-engine-03` và `demo-app-01` dùng `ahp_weights(...).weights` (mảng theo thứ tự C1..C8), cần đổi sang dict `{C1..C8: w}` khi gọi `save_weights`. Đây là cách dùng, không lệch PLAN.
