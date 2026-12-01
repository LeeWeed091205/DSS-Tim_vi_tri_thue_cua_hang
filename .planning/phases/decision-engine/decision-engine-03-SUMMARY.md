---
phase: decision-engine
plan: 03
subsystem: other
tags: [criteria-query, ranking, validation, postgresql]
key-files:
  created:
    - src/criteria_query.py
    - src/run_ranking.py
    - tests/test_criteria_query.py
    - docs/validation.md
  modified: []
key-decisions:
  - "P* = 25 triệu/tháng, A* = 120 m² là giá trị điền sẵn trên form, người dùng nhập đè (user chọn 2026-11-30); tạm, chốt lại ở real-data-03"
requirements-completed: [REQ-NEED-01, REQ-AHP-01, REQ-TOPSIS-01]
capabilities-touched: [need-deviation, ahp-weighting, location-ranking]
coverage:
  - id: D1
    description: "Truy vấn C1–C8 cho mọi mặt bằng từ PostgreSQL; C1, C2 là độ lệch, cột gốc giữ nguyên; mặt bằng không có đối thủ/tiện ích vẫn có mặt (đếm 0)"
    requirement: "REQ-NEED-01"
    verification:
      - kind: unit
        ref: "tests/test_criteria_query.py (pytest, PostgreSQL đang chạy)"
        status: pass
    human_judgment: false
  - id: D2
    description: "Chạy trọn luồng độ lệch → AHP → TOPSIS trên dữ liệu trong CSDL ra thứ hạng; chặn khi CR > 0,10; tạo bộ ưu tiên mẫu SYNTHETIC khi thiếu ma_bo"
    requirement: "REQ-TOPSIS-01"
    verification:
      - kind: unit
        ref: "tests/test_criteria_query.py::test_run_ranking_* và test_ensure_priority_set_*"
        status: pass
      - kind: manual
        ref: "python -m src.run_ranking --ma-bo 1 in bảng 16 mặt bằng"
        status: pass
    human_judgment: false
  - id: D3
    description: "Thứ hạng khớp tính lại độc lập (Decimal) trên 16 mặt bằng, sai số ≤ 1e-6; thử P* ±20%"
    requirement: "REQ-TOPSIS-01"
    verification:
      - kind: manual
        ref: "docs/validation.md (sai số lớn nhất 2,53e-16; hạng trùng 16/16)"
        status: pass
    human_judgment: true
  - id: D4
    description: "P*, A* mặc định đã chốt và ghi lại"
    requirement: "REQ-NEED-01"
    verification:
      - kind: manual
        ref: "docs/validation.md và Decisions log của decision-engine-STATE.md"
        status: pass
    human_judgment: true
completed: 2026-11-30
status: complete
---

# Summary — decision-engine-03

**Luồng độ lệch → AHP → TOPSIS chạy trọn trên dữ liệu trong CSDL (giả lập), khớp tính lại độc lập; P* = 25, A* = 120 đã chốt làm giá trị điền sẵn.**

## File

- Tạo: `src/criteria_query.py` (`load_decision_matrix`, `score_c3/c4/c7/c8`), `src/run_ranking.py` (`run_ranking`, `ensure_priority_set`, `weights_from_matrix`, CLI), `tests/test_criteria_query.py`, `docs/validation.md`.

## Quyết định của user (2026-11-30)

- P* = 25 triệu/tháng, A* = 120 m². User nhấn mạnh P*, A* do người dùng nhập tay trên form; giá trị này chỉ là số điền sẵn. Ô nhập có sẵn số (không để trống). Khớp `demo-app-01` Task 2, không cần sửa PLAN.

## Kết quả kiểm chứng (chạy thật 2026-11-30)

- `pytest tests/test_criteria_query.py -q`: 39 passed. Full suite `pytest tests -q`: 148 passed.
- `python -m src.run_ranking --ma-bo 1`: bảng 16 mặt bằng, hạng 1 là "giả lập 05" (C = 0,7465), hạng 16 là "giả lập 01" (C = 0,2300). Số liệu chạy lại sau khi đổi mốc C4/C7 theo slide 9 của báo cáo (`ma_mb` đổi sau mỗi lần nạp lại dữ liệu nên gọi theo tên).
- Tính lại độc lập bằng `decimal` (script riêng, không import `scoring`/`topsis`/`criteria_query`): sai số lớn nhất 2,53e-16, hạng trùng 16/16.
- Thử P* ±20%: −20% đổi 9 mặt bằng, +20% đổi 10 mặt bằng, hạng 1 ("giả lập 05") không đổi. Chi tiết trong `docs/validation.md`.
- Sau test không còn dòng `TEST:` trong CSDL.

## Deviations và lưu ý

- Đối chiếu là tính lại độc lập bằng `decimal`, **không phải Excel hay tính tay trên giấy** như chữ trong PLAN. Script nằm ngoài repo (thư mục tạm của phiên), chưa lưu vào dự án.
- `tests/test_criteria_query.py` chứa cả test của `run_ranking` (PLAN chỉ liệt kê file này, không có `tests/test_run_ranking.py`).
- [Inference] `luot_qua_lai_gio` (C4) thiếu thì `load_decision_matrix` báo `ValueError` nêu `ma_mb`, vì data-dictionary không nói cách xử lý; C8 thiếu cả ba thành phần cũng báo lỗi theo data-dictionary.
- Bộ ưu tiên mẫu tạo bằng `OVERRIDING SYSTEM VALUE` để `--ma-bo 1` đúng id 1, rồi đẩy sequence lên để id tự sinh không trùng. `ma_bo = 1` hiện có P* = 25, A* = 120 (`SYNTHETIC:`).
- `run_ranking` mặc định ghi trọng số và ma trận vào CSDL cho `ma_bo` (`save=True`); truyền `save=False` để chỉ tính.
- `purge_synthetic` chưa xóa bộ ưu tiên/người dùng `SYNTHETIC:` (chỉ xóa mặt bằng, đối thủ, tiện ích, phường); `real-data-03` cần dọn thêm nếu muốn sạch.
- Suite đầy đủ xóa dữ liệu giả lập (test của `synthetic_data`): sau khi chạy phải `python -m src.synthetic_data load` lại.
- Rubric C4, C7 và mốc từng thành phần C8 theo bảng slide 9 của báo cáo (code đổi ngày 2026-11-30, trước đó là mốc agent đề xuất); cách trung bình ba thành phần C8 và điểm chính chủ 5/2 là quy ước của nhóm. Ma trận AHP vẫn là mô phỏng chờ nhóm duyệt. Giá thuê hai phía: user báo giảng viên đã xác nhận (2026-11-30), chưa có văn bản.

## Ảnh hưởng PLAN khác

- `demo-app-01`, `demo-app-03`: dùng `run_ranking(conn, ma_bo, p_star, a_star, save=False)` để tính lại thứ hạng khi người dùng nhập P*, A*; trả DataFrame cột `ten_mat_bang, gia_thue_tr, dien_tich_m2, lech_gia, lech_dt, score, rank` (index `ma_mb`). Đây là cách dùng, không lệch PLAN.
- `real-data-03`: cần xóa thêm bộ ưu tiên mẫu `SYNTHETIC:` khi dọn dữ liệu giả lập.
