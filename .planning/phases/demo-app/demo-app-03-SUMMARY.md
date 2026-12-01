---
phase: demo-app
plan: 03
subsystem: other
tags: [sensitivity, what-if, topsis, streamlit, plotly]
key-files:
  created:
    - src/sensitivity.py
    - tests/test_sensitivity.py
    - docs/demo-app-do-nhay-1.png
    - docs/demo-app-do-nhay-2.png
  modified:
    - src/ui.py
    - views/chi_tiet_bo.py
    - tests/test_app.py
key-decisions:
  - "Bảy kịch bản mặc định: ba kịch bản trọng số (Cân bằng, Ưu tiên nhu cầu C1 C2, Ưu tiên vị trí C3 C4; nhóm ưu tiên chiếm 60% tổng trọng số) gắn nhãn what-if và bốn kịch bản P*, A* ± mức % do người dùng chỉnh bằng thanh trượt (5–50%, mặc định 20%, ghi là mức thực nghiệm)"
  - "Tab Độ nhạy nằm trong màn thông tin của bộ (tab thứ tư), xếp hạng gốc dùng P*, A* đang nhập và trọng số AHP đang hiển thị"
requirements-completed: [REQ-SENSITIVITY-01]
capabilities-touched: [sensitivity-analysis]
coverage:
  - id: D1
    description: "Có tối thiểu ba kịch bản, gồm kịch bản đổi trọng số và kịch bản đổi P*, A* theo mức % người dùng chỉnh (mặc định 20%, nêu rõ mức thực nghiệm); pct ngoài (0, 1) bị chặn"
    requirement: "REQ-SENSITIVITY-01"
    verification:
      - kind: unit
        ref: "tests/test_sensitivity.py::test_defaults_have_at_least_three_scenarios_with_weights_and_need_kinds, test_pct_is_configurable_and_checked; tests/test_app.py::test_sensitivity_pct_is_set_by_the_slider"
        status: pass
    human_judgment: false
  - id: D2
    description: "Tính lại xếp hạng cho từng kịch bản bằng topsis hiện có và so với kịch bản gốc; kịch bản không đổi cho thứ hạng giống gốc"
    requirement: "REQ-SENSITIVITY-01"
    verification:
      - kind: unit
        ref: "tests/test_sensitivity.py::test_scenario_that_changes_nothing_gives_the_base_ranking_and_no_changes, test_need_scenarios_rebuild_the_deviation_columns"
        status: pass
    human_judgment: false
  - id: D3
    description: "Bảng so sánh chỉ ra mặt bằng đổi hạng (hạng gốc, hạng mới) và yếu tố gây ra; ô đổi hạng được tô nổi; có biểu đồ Plotly thay đổi hạng"
    requirement: "REQ-SENSITIVITY-01"
    verification:
      - kind: unit
        ref: "tests/test_sensitivity.py::test_changing_weights_changes_ranks_as_expected_on_a_small_example; tests/test_app.py::test_sensitivity_runs_the_default_scenarios_from_the_ui"
        status: pass
      - kind: manual
        ref: "Playwright chạy thật, ảnh docs/demo-app-do-nhay-1.png, demo-app-do-nhay-2.png"
        status: pass
    human_judgment: false
  - id: D4
    description: "Kịch bản trọng số ghi rõ là what-if, không phải kết quả AHP; lỗi đầu vào, CR chặn, không chọn kịch bản, 1 mặt bằng đều có thông báo, app không dừng"
    requirement: "REQ-SENSITIVITY-01"
    verification:
      - kind: unit
        ref: "tests/test_sensitivity.py::test_defaults_have_at_least_three_scenarios_with_weights_and_need_kinds; tests/test_app.py::test_sensitivity_is_blocked_when_the_saved_matrix_is_inconsistent, test_sensitivity_invalid_needs_block_with_a_message, test_sensitivity_needs_at_least_one_scenario, test_sensitivity_with_a_single_site_shows_a_note_instead_of_a_chart"
        status: pass
    human_judgment: false
completed: 2026-12-01
status: complete
---

# Summary — demo-app-03

**Tab Độ nhạy chạy được từ giao diện: bảy kịch bản (what-if trọng số và P*, A* ± mức % tùy chỉnh), bảng hạng có ô đổi hạng tô nổi, yếu tố gây ra và biểu đồ đổi hạng của top 5.**

## File

- Tạo: `src/sensitivity.py` (`run_scenarios`, `rank_changes`, `default_scenarios`, `prioritize`), `tests/test_sensitivity.py` (9 test), ảnh `docs/demo-app-do-nhay-*.png`.
- Sửa: `src/ui.py` (`render_sensitivity` và các hàm hiển thị), `views/chi_tiet_bo.py` (tab thứ tư), `tests/test_app.py` (8 test tab Độ nhạy, `TABS` thêm "Độ nhạy").

## Kết quả kiểm chứng (chạy thật 2026-12-01)

- Test độ nhạy 9 pass, test tab Độ nhạy 8 pass (chạy cùng toàn bộ suite ở cuối phase).
- Playwright: tab Độ nhạy, thanh trượt 20%, 7 kịch bản được chọn sẵn, bấm Chạy độ nhạy cho bảng hạng 16 mặt bằng × 7 kịch bản, ô đổi hạng tô cam, bảng yếu tố gây ra (ví dụ "Cân bằng": C1 0,182 → 0,125; C6 0,070 → 0,125), biểu đồ vẽ đúng.

## Deviations và lưu ý

- `run_scenarios` nhận bảng quyết định (kết quả `load_decision_matrix`) thay vì "matrix_inputs" mơ hồ trong PLAN; trả {"base", "base_matrix", "scenarios": [...]}.
- Nhóm ưu tiên chiếm 60% tổng trọng số (hằng `PRIORITY_SHARE`) là lựa chọn của agent, chưa có nguồn; chỉ là what-if.
- Kịch bản P*, A* dùng mức % chung cho cả hai tham số (một thanh trượt).
- Kết quả giữ trong `st.session_state[f"sensitivity_{ma_bo}"]`; đổi P*, A* thì hiện cảnh báo chạy lại. Đổi trọng số AHP thì cảnh báo chưa có (chỉ so P*, A*).
- Theo yêu cầu của user (2026-12-01) thêm sau khi plan xong: nút "Xem thông tin các kịch bản" mở modal (`st.dialog`) giải thích từng kịch bản (mô tả, trọng số hiện tại so với trong kịch bản, yếu tố thay đổi) đặt ngay trước ô chọn kịch bản; phần "Mặt bằng đổi hạng và yếu tố gây ra" chọn từng kịch bản bằng dropdown thay vì liệt kê tất cả (mỗi lựa chọn ghi số mặt bằng đổi hạng). Mỗi kịch bản có thêm trường `description`.
- Dữ liệu là giả lập `SYNTHETIC:`; kết luận về độ bền thứ hạng chưa nói gì về dữ liệu thật.

## Ảnh hưởng PLAN khác

- `demo-app-04`: README nên ghi tab Độ nhạy và mức ±% là mức thực nghiệm.
- `real-data-03`: chạy lại độ nhạy trên dữ liệu thật và ghi vào `docs/validation.md`.
