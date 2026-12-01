---
phase: demo-app
plan: 03
type: execute
wave: 3
depends_on: ["demo-app-02"]
files_modified:
  - src/sensitivity.py
  - tests/test_sensitivity.py
  - src/ui.py
  - views/chi_tiet_bo.py
  - tests/test_app.py
autonomous: true
requirements: [REQ-SENSITIVITY-01]
user_setup: []
must_haves:
  truths:
    - "Có tối thiểu ba kịch bản, gồm ít nhất một kịch bản đổi trọng số và một kịch bản đổi P*/A* theo mức % do người dùng chỉnh (mặc định 20%, nêu rõ là mức thực nghiệm)"
    - "Hệ thống tính lại xếp hạng cho từng kịch bản và so với kịch bản gốc"
    - "Bảng so sánh chỉ ra mặt bằng nào đổi hạng và yếu tố gây ra thay đổi"
    - "Kịch bản trọng số được ghi rõ là what-if, không phải kết quả AHP"
  preserved: []
  artifacts:
    - path: "src/sensitivity.py"
      provides: "Chạy lại xếp hạng theo kịch bản và so sánh thứ hạng"
      exports: ["run_scenarios", "rank_changes"]
    - path: "tests/test_sensitivity.py"
      provides: "Unit test kịch bản và so sánh hạng"
  key_links:
    - from: "src/sensitivity.py"
      to: "src/topsis.py"
      via: "chạy lại topsis cho từng kịch bản"
      pattern: "topsis"
    - from: "src/ui.py"
      to: "src/sensitivity.py"
      via: "tab Độ nhạy trong màn thông tin của bộ gọi run_scenarios"
      pattern: "run_scenarios"
---

<objective>
Thêm phân tích độ nhạy: ít nhất ba kịch bản (đổi trọng số, đổi P*/A*), tính lại xếp hạng, chỉ ra mặt bằng đổi hạng và nguyên nhân.
Mục đích: cho thấy độ bền vững của kết quả và vai trò của tham số nhu cầu (REQ-SENSITIVITY-01, P1).
Output: `src/sensitivity.py`, tab Độ nhạy trong màn thông tin của bộ (`src/ui.py`, `views/chi_tiet_bo.py`), test.
</objective>

<execution_context>
@gs-dev/workflows/execute-plan.md
@gs-dev/references/summary.md
</execution_context>

<context>
@.planning/PROJECT.md
@.planning/ROADMAP.md
@.planning/STATE.md
@.planning/phases/demo-app/demo-app-REQUIREMENTS.md
@.planning/phases/demo-app/demo-app-SPEC.md
@.planning/phases/demo-app/demo-app-STATE.md
@.planning/phases/decision-engine/decision-engine-DESIGN.md
</context>

<tasks>
<task type="auto">
  <name>Task 1: Hàm chạy kịch bản và so sánh thứ hạng</name>
  <files>src/sensitivity.py, tests/test_sensitivity.py</files>
  <read_first>src/topsis.py, src/scoring.py, src/criteria_query.py, .planning/phases/decision-engine/decision-engine-DESIGN.md (Hệ quả cần ghi trong báo cáo)</read_first>
  <action>
`run_scenarios(matrix_inputs, base_weights, p_star, a_star, scenarios, pct=0.20)` (`pct` là mức thay đổi P*/A*, mặc định 20% là mức thực nghiệm, không do mô hình quy định; chặn `pct` ngoài (0, 1) bằng `ValueError`) tính lại xếp hạng cho từng kịch bản bằng `topsis` hiện có (không viết lại thuật toán): kịch bản đổi trọng số (gồm "Cân bằng" mọi trọng số bằng nhau và ít nhất một kịch bản ưu tiên một nhóm tiêu chí, trọng số tổng bằng 1), kịch bản đổi nhu cầu (`P*` ±20%, `A*` ±20%) dựng lại độ lệch bằng `src/scoring.py`. `rank_changes(base_ranking, scenario_ranking)` trả mặt bằng đổi hạng, hạng cũ và mới, kèm yếu tố gây ra (tên kịch bản và tiêu chí/tham số bị đổi). Kịch bản trọng số gắn nhãn "what-if (không phải AHP)". Test: kịch bản không đổi gì cho thứ hạng giống gốc; đổi trọng số làm hạng đổi đúng theo bộ ví dụ nhỏ có đáp án; ±20% làm cột độ lệch đổi.
  </action>
  <verify>`pytest tests/test_sensitivity.py -q`</verify>
  <acceptance_criteria>
    - Unit test `tests/test_sensitivity.py` pass
    - Có ít nhất ba kịch bản mặc định trong code, trong đó một kịch bản trọng số và một kịch bản P*/A* ±20%
    - Test kịch bản không đổi cho `rank_changes` rỗng
  </acceptance_criteria>
  <done>Kịch bản chạy đúng, so sánh hạng chỉ ra mặt bằng và yếu tố gây đổi.</done>
</task>

<task type="auto">
  <name>Task 2: Tab Độ nhạy trong màn thông tin của bộ</name>
  <files>src/ui.py, views/chi_tiet_bo.py, tests/test_app.py</files>
  <read_first>src/ui.py, views/chi_tiet_bo.py, src/sensitivity.py, .planning/phases/demo-app/demo-app-02-SUMMARY.md (cách tính xếp hạng gốc: trọng số trong st.session_state, không gọi run_ranking)</read_first>
  <action>
Thêm tab Độ nhạy vào màn thông tin của bộ (cạnh tab Nhu cầu, AHP, Kết quả): thanh trượt chỉnh mức thay đổi P*/A* (5–50%, mặc định 20%, chú thích "mức thực nghiệm"), chọn kịch bản (mặc định ba kịch bản trở lên), bấm chạy, hiển thị bảng so sánh thứ hạng gốc và từng kịch bản, tô nổi mặt bằng đổi hạng, ghi yếu tố gây ra, và một biểu đồ Plotly thể hiện thay đổi hạng. Kịch bản trọng số có chú thích what-if. Chưa chạy được xếp hạng gốc (CR chặn, lỗi CSDL) → thông báo, không ném ngoại lệ.
  </action>
  <verify>`pytest tests/test_app.py -q`</verify>
  <acceptance_criteria>
    - Unit test `tests/test_app.py` pass với ca chạy ba kịch bản và ca CR chặn
    - Bảng hiển thị cột hạng gốc, hạng mới, yếu tố gây ra cho mặt bằng đổi hạng
  </acceptance_criteria>
  <done>Người dùng chạy được kịch bản độ nhạy và thấy mặt bằng nào đổi hạng, vì sao.</done>
</task>
</tasks>

<verification>
- [ ] `pytest tests/test_sensitivity.py tests/test_app.py -q` pass
- [ ] Có ít nhất ba kịch bản chạy được từ giao diện
</verification>

<success_criteria>
- Tất cả task đã hoàn thành
- Verification pass
- REQ-SENSITIVITY-01 có bằng chứng
</success_criteria>

<output>
Sau khi hoàn thành, tạo `.planning/phases/demo-app/demo-app-03-SUMMARY.md`
</output>
