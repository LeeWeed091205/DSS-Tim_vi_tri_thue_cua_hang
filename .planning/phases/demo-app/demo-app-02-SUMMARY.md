---
phase: demo-app
plan: 02
subsystem: other
tags: [ranking, topsis, explanation, plotly, streamlit]
key-files:
  created:
    - src/explanations.py
    - tests/test_explanations.py
    - docs/demo-app-ket-qua-1.png
    - docs/demo-app-ket-qua-2.png
    - docs/demo-app-ket-qua-3.png
  modified:
    - src/ui.py
    - src/run_ranking.py
    - views/chi_tiet_bo.py
    - tests/test_app.py
key-decisions:
  - "Xếp hạng trên giao diện dùng chung hàm rank_with_weights với CLI run_ranking để hai nơi cho cùng thứ hạng; giao diện truyền trọng số AHP đang hiển thị (st.session_state), không đọc ma trận mặc định"
  - "Không ghi P*, A* vào CSDL khi chạy xếp hạng: load_decision_matrix nhận P*, A* tường minh; P*, A* chỉ lưu khi người dùng bấm Lưu nhu cầu (demo-app-01)"
requirements-completed: [REQ-UI-01, REQ-EXPLAIN-01]
capabilities-touched: [decision-interface, decision-explanation]
coverage:
  - id: D1
    description: "Mỗi mặt bằng có điểm TOPSIS, thứ hạng, tối đa 3 điểm mạnh và 3 điểm yếu theo trung vị và trọng số; câu độ lệch giá thuê, diện tích có số thật; ít hơn hai điểm thì ghi rõ"
    requirement: "REQ-EXPLAIN-01"
    verification:
      - kind: unit
        ref: "tests/test_explanations.py (11 test)"
        status: pass
    human_judgment: false
  - id: D2
    description: "Mặt bằng hạng 1 có lý do đề xuất và cảnh báo quyết định cuối cùng thuộc người dùng"
    requirement: "REQ-EXPLAIN-01"
    verification:
      - kind: unit
        ref: "tests/test_explanations.py::test_top_site_has_a_reason_and_the_user_decision_warning; tests/test_app.py::test_run_ranking_shows_table_charts_and_explanations"
        status: pass
    human_judgment: false
  - id: D3
    description: "Nhập P*, A*, bấm Chạy xếp hạng thấy bảng thứ hạng, hai biểu đồ Plotly (điểm, tiêu chí top 3) và phần giải thích từng mặt bằng"
    requirement: "REQ-UI-01"
    verification:
      - kind: unit
        ref: "tests/test_app.py::test_run_ranking_shows_table_charts_and_explanations"
        status: pass
      - kind: manual
        ref: "Playwright chạy thật, ảnh docs/demo-app-ket-qua-1..3.png; user xác nhận 'có vẻ ổn' (2026-12-01)"
        status: pass
    human_judgment: true
  - id: D4
    description: "Bảng thứ hạng trên giao diện khớp run_ranking (bộ dùng ma trận mặc định)"
    requirement: "REQ-UI-01"
    verification:
      - kind: unit
        ref: "tests/test_app.py::test_ranking_on_the_ui_matches_run_ranking"
        status: pass
    human_judgment: false
  - id: D5
    description: "Lỗi đầu vào, CR > 0,10, 1 mặt bằng, mất kết nối đều hiện thông báo, app không dừng; kết quả cũ được cảnh báo khi P*, A*, trọng số đã đổi"
    requirement: "REQ-UI-01"
    verification:
      - kind: unit
        ref: "tests/test_app.py::test_invalid_needs_block_the_ranking_with_a_message, test_ranking_is_blocked_when_the_saved_matrix_is_inconsistent, test_a_single_site_is_shown_without_score_or_charts, test_changed_needs_warn_that_the_result_is_out_of_date"
        status: pass
    human_judgment: false
completed: 2026-12-01
status: complete
---

# Summary — demo-app-02

**Tab Kết quả chạy được từ giao diện: bảng thứ hạng, hai biểu đồ so sánh và giải thích từng mặt bằng, khớp CLI `run_ranking`.**

## File

- Tạo: `src/explanations.py` (`explain_site`, `explain_top`, `deviation_sentences`, `criterion_impacts`), `tests/test_explanations.py`, 3 ảnh `docs/demo-app-ket-qua-*.png`.
- Sửa: `src/ui.py` (`render_result` thay phần giữ chỗ, biểu đồ Plotly), `src/run_ranking.py` (thêm `rank_with_weights`, `run_ranking` giữ nguyên hành vi), `views/chi_tiet_bo.py`, `tests/test_app.py`.

## Kết quả kiểm chứng (chạy thật 2026-12-01)

- `pytest tests -q`: 221 passed (11 test giải thích, 7 test tab Kết quả mới).
- Playwright: vào bộ, tab Kết quả, bấm Chạy xếp hạng: bảng 16 mặt bằng, 2 biểu đồ vẽ đúng, 16 phần giải thích, câu của hạng 1 có số thật và cảnh báo. Không lỗi console. User xem và xác nhận ổn.

## Deviations và lưu ý

- PLAN dự kiến hàm `set_needs` trong `src/db.py` để ghi P*, A* trước khi tính; không cần vì `load_decision_matrix` nhận P*, A* tường minh (đã ghi ở `plan_fix`).
- `CRITERIA_NAMES` chuyển sang `src/explanations.py` (`src/ui.py` import lại).
- Kết quả giữ trong `st.session_state[f"ranking_{ma_bo}"]` để không mất khi tương tác; đổi P*, A* hoặc trọng số thì hiện cảnh báo "bấm Chạy xếp hạng để cập nhật".
- Biểu đồ Plotly tải chậm nên lúc mới hiện có thể trống vài giây.
- Điểm mạnh, điểm yếu so với **trung vị** các mặt bằng, chuẩn hóa theo biên độ cột và nhân trọng số; không phải kết luận nhân quả.
- Verification: bảng khớp `run_ranking(conn, ma_bo, p, a, save=False)` khi bộ dùng ma trận mặc định (bộ mẫu `ma_bo = 1` đã bị user sửa ma trận nên không dùng làm mốc so khớp).

## Ảnh hưởng PLAN khác

- `demo-app-03`: tính lại xếp hạng cho từng kịch bản bằng `rank_with_weights` hoặc trực tiếp `topsis` trên ma trận quyết định; lấy ma trận quyết định và trọng số gốc từ `st.session_state[f"ranking_{ma_bo}"]` (`table`, `decision`, `weights`, `p`, `a`).
