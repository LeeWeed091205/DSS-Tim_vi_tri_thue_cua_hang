---
phase: demo-app
plan: 02
type: execute
wave: 2
depends_on: ["demo-app-01", "decision-engine-03"]
files_modified:
  - src/explanations.py
  - tests/test_explanations.py
  - src/ui.py
  - views/chi_tiet_bo.py
  - tests/test_app.py
autonomous: true
requirements: [REQ-UI-01, REQ-EXPLAIN-01]
user_setup: []
must_haves:
  truths:
    - "[e2e] Người dùng nhập P*, A*, bấm chạy xếp hạng và thấy bảng thứ hạng cùng ít nhất một biểu đồ so sánh"
    - "Mỗi mặt bằng có điểm TOPSIS, thứ hạng, ít nhất hai điểm mạnh và hai điểm yếu khi có đủ tiêu chí"
    - "Giải thích nêu độ lệch giá thuê và diện tích so với mong muốn bằng câu có số cụ thể"
    - "Mặt bằng đứng đầu có lý do đề xuất và cảnh báo quyết định cuối cùng thuộc người dùng"
    - "Lỗi đầu vào hoặc CR > 0,10 hiện thông báo, app không dừng"
  preserved: []
  artifacts:
    - path: "src/explanations.py"
      provides: "Sinh điểm mạnh, điểm yếu, câu độ lệch và lý do đề xuất"
      exports: ["explain_site", "explain_top"]
    - path: "src/ui.py"
      provides: "Tab Kết quả (render_result) trong màn thông tin của bộ views/chi_tiet_bo.py: chạy xếp hạng, bảng, biểu đồ Plotly, giải thích"
      contains: "render_result"
    - path: "tests/test_explanations.py"
      provides: "Unit test sinh giải thích"
  key_links:
    - from: "src/ui.py"
      to: "src/topsis.py"
      via: "chạy topsis với ma trận từ load_decision_matrix và trọng số AHP trong st.session_state"
      pattern: "topsis"
    - from: "src/ui.py"
      to: "src/explanations.py"
      via: "hiển thị giải thích từng mặt bằng"
      pattern: "explain_site"
---

<objective>
Tích hợp xếp hạng vào app: chạy độ lệch, AHP, TOPSIS trên dữ liệu trong CSDL (giả lập trước, thật ở `real-data`), hiển thị bảng thứ hạng, biểu đồ so sánh và giải thích từng mặt bằng.
Mục đích: người dùng nhận kết quả có thể hiểu và truy vết, không chỉ một con số.
Output: `src/explanations.py`, tab Kết quả trong màn thông tin của bộ (`src/ui.py`, `views/chi_tiet_bo.py`), test.
</objective>

<execution_context>
@gs-dev/workflows/execute-plan.md
@gs-dev/references/summary.md
@gs-dev/references/checkpoints.md
</execution_context>

<context>
@.planning/PROJECT.md
@.planning/ROADMAP.md
@.planning/STATE.md
@.planning/phases/demo-app/demo-app-REQUIREMENTS.md
@.planning/phases/demo-app/demo-app-SPEC.md
@.planning/phases/demo-app/demo-app-STATE.md
@.planning/phases/demo-app/demo-app-01-SUMMARY.md
@.planning/phases/decision-engine/decision-engine-DESIGN.md
</context>

<tasks>
<task type="auto">
  <name>Task 1: Sinh giải thích kết quả</name>
  <files>src/explanations.py, tests/test_explanations.py</files>
  <read_first>src/topsis.py, src/criteria_query.py, docs/data-dictionary.md (tên và đơn vị 8 tiêu chí)</read_first>
  <action>
`explain_site(row, matrix_df, p_star, a_star, weights)`: tính điểm mạnh và điểm yếu của một mặt bằng bằng cách so từng tiêu chí (theo đúng chiều lợi ích/chi phí) với trung vị các mặt bằng, xếp theo mức chênh nhân trọng số; trả ít nhất hai mạnh và hai yếu khi có đủ tiêu chí (ít hơn thì trả những gì có và ghi rõ). Câu về độ lệch dùng số thật, ví dụ "giá 30 triệu, lệch 36% so với mong muốn 22 triệu" và tương tự cho diện tích; mặt bằng đúng nhu cầu ghi "đúng nhu cầu". `explain_top(...)`: lý do đề xuất mặt bằng hạng 1 (2–3 tiêu chí làm nên điểm cao) kèm cảnh báo "quyết định cuối cùng thuộc người dùng". Tái sử dụng độ lệch từ `src/scoring.py`, không viết lại công thức. Test trên bộ dữ liệu nhỏ có đáp án biết trước.
  </action>
  <verify>`pytest tests/test_explanations.py -q`</verify>
  <acceptance_criteria>
    - Unit test `tests/test_explanations.py` pass
    - Test kiểm câu độ lệch có đúng số (ví dụ P* = 22, giá 30 cho "lệch 36%")
    - Test kiểm mặt bằng hạng 1 có cảnh báo "quyết định cuối cùng thuộc người dùng"
    - Test kiểm ít nhất hai điểm mạnh và hai điểm yếu khi có đủ tiêu chí
  </acceptance_criteria>
  <done>Giải thích sinh đúng, số liệu khớp dữ liệu và độ lệch.</done>
</task>

<task type="auto">
  <name>Task 2: Tab Kết quả — chạy xếp hạng, bảng và biểu đồ</name>
  <files>src/ui.py, views/chi_tiet_bo.py, tests/test_app.py</files>
  <read_first>src/ui.py, views/chi_tiet_bo.py, src/criteria_query.py, src/topsis.py, src/explanations.py, .planning/phases/demo-app/demo-app-01-SUMMARY.md (khóa st.session_state)</read_first>
  <action>
Thay phần giữ chỗ `render_result` bằng tab Kết quả của màn thông tin của bộ (`views/chi_tiet_bo.py` đã có ba tab Nhu cầu, AHP, Kết quả): nút "Chạy xếp hạng" lấy P*, A* đang nhập ở tab Nhu cầu (`st.session_state["p_star"]`, `["a_star"]`) và trọng số ở tab AHP (`st.session_state["ahp_weights"]`, cờ `["ahp_ok"]`); cờ CR chặn thì hiện `st.error` và không chạy. Không cần ghi P*, A* vào CSDL trước khi chạy (P*, A* thuộc từng bộ và chỉ lưu khi người dùng bấm "Lưu nhu cầu", đã có ở `demo-app-01`): gọi `load_decision_matrix(conn, ma_bo, p_star, a_star)` (nhận P*, A* tường minh) rồi `topsis` với trọng số trong session. Không gọi `run_ranking` để tính, vì hàm đó chỉ đọc ma trận mặc định và bỏ qua ma trận người dùng đã sửa. Hiển thị bảng thứ hạng (hạng, mặt bằng, điểm, độ lệch giá, độ lệch diện tích), ít nhất một biểu đồ Plotly so sánh điểm (cột xếp hạng và một biểu đồ so sánh tiêu chí của top 3), và mỗi mặt bằng có phần mở rộng hiển thị `explain_site`; mặt bằng hạng 1 hiển thị `explain_top`. Mọi lỗi (CSDL, đầu vào, 1 mặt bằng) hiện thông báo, không ném ngoại lệ ra người dùng. Bảng hiển thị giãn theo nội dung (`height="content"`) và giữ phong cách chung đã có (theme tối, CSS trong `src/ui.py`).
  </action>
  <verify>`pytest tests/test_app.py -q`</verify>
  <acceptance_criteria>
    - Unit test `tests/test_app.py` pass với ca chạy hợp lệ (bảng có đủ mặt bằng, có biểu đồ) và ca không chạy được (thiếu kết nối hoặc cờ CR chặn: có thông báo)
    - Ca chỉ có 1 mặt bằng hiển thị mặt bằng đó không kèm điểm, app không lỗi
    - Bảng thứ hạng khớp thứ tự của `run_ranking(conn, ma_bo, p_star, a_star, save=False)` trên cùng dữ liệu khi bộ dùng ma trận mặc định
  </acceptance_criteria>
  <done>Chạy xếp hạng từ giao diện cho kết quả khớp hàm `run_ranking` (với ma trận mặc định), có biểu đồ và giải thích.</done>
</task>

<task type="checkpoint:human-verify">
  <name>Task 3: Người dùng kiểm tra giao diện kết quả</name>
  <files>views/chi_tiet_bo.py</files>
  <read_first>views/chi_tiet_bo.py</read_first>
  <action>
Chạy `docker compose up -d` và `streamlit run app.py`; vào Danh sách bộ, bấm một thẻ bộ, nhập P*, A*, mở tab Kết quả và bấm chạy xếp hạng; kiểm tra bảng thứ hạng, biểu đồ, giải thích từng mặt bằng, thông báo khi nhập sai. Task này không chặn plan kế tiếp; ghi nhận xét về chỗ khó hiểu hoặc sai số liệu để sửa.
  </action>
  <verify>Quan sát trực tiếp giao diện.</verify>
  <acceptance_criteria>
    - Người dùng xác nhận giao diện chạy được từ nhập đến kết quả hoặc ghi lại lỗi cần sửa
  </acceptance_criteria>
  <done>Đã có xác nhận hoặc danh sách lỗi giao diện.</done>
</task>
</tasks>

<verification>
- [ ] `pytest tests/test_explanations.py tests/test_app.py -q` pass
- [ ] Bảng thứ hạng trên giao diện khớp `run_ranking(conn, ma_bo, p_star, a_star, save=False)` với bộ dùng ma trận mặc định (CLI `python -m src.run_ranking --ma-bo N` cũng chỉ đọc ma trận mặc định)
</verification>

<success_criteria>
- Tất cả task đã hoàn thành
- Verification pass
- REQ-UI-01 (chạy xếp hạng, bảng, biểu đồ) và REQ-EXPLAIN-01 có bằng chứng
</success_criteria>

<output>
Sau khi hoàn thành, tạo `.planning/phases/demo-app/demo-app-02-SUMMARY.md`
</output>
