---
phase: demo-app
plan: 01
type: execute
wave: 1
depends_on: ["store-location-01", "decision-engine-01", "decision-engine-02", "decision-engine-03"]
files_modified:
  - app.py
  - src/db.py
  - tests/test_db.py
  - tests/test_app.py
  - requirements.txt
autonomous: true
requirements: [REQ-UI-01]
user_setup: []
must_haves:
  truths:
    - "Người dùng mở app, xem được danh sách mặt bằng đọc từ PostgreSQL"
    - "Form hai tham số P* và A* chặn giá trị ≤ 0 hoặc không phải số và hiện thông báo, app không dừng"
    - "Bảng độ lệch hiển thị C1, C2 của từng mặt bằng bên cạnh giá thuê và diện tích gốc"
    - "Người dùng xem và chỉnh ma trận AHP, thấy λmax, CI, CR; CR > 0,10 bị báo và chặn chạy xếp hạng"
    - "Mất kết nối CSDL hiển thị thông báo lỗi, app không bị dừng đột ngột"
  preserved: []
  artifacts:
    - path: "app.py"
      provides: "Ứng dụng Streamlit: xem dữ liệu, form nhu cầu, bảng độ lệch, nhập AHP"
      contains: "streamlit"
    - path: "src/db.py"
      provides: "Kết nối PostgreSQL từ biến môi trường, lỗi kết nối thân thiện"
      exports: ["get_connection"]
    - path: "tests/test_app.py"
      provides: "Kiểm tra giao diện bằng streamlit.testing"
  key_links:
    - from: "app.py"
      to: "src/scoring.py"
      via: "deviation và build_matrix cho cột độ lệch"
      pattern: "scoring"
    - from: "app.py"
      to: "src/ahp.py"
      via: "ahp_weights và can_run_topsis cho panel AHP"
      pattern: "ahp"
---

<objective>
Dựng khung ứng dụng Streamlit: kết nối PostgreSQL, xem dữ liệu, nhập hai tham số nhu cầu và xem độ lệch, nhập ma trận AHP có kiểm CR.
Mục đích: phần giao diện đầu vào cho toàn bộ luồng; chạy xếp hạng và giải thích làm ở plan 02.
Output: `app.py`, `src/db.py`, test, `requirements.txt` bổ sung streamlit và plotly.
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
@.planning/phases/store-location/store-location-DESIGN.md
@.planning/phases/decision-engine/decision-engine-DESIGN.md
</context>

<tasks>
<task type="auto">
  <name>Task 1: Kết nối CSDL và màn hình xem dữ liệu</name>
  <files>src/db.py, app.py, tests/test_db.py, requirements.txt</files>
  <read_first>docker-compose.yml, .env.example, db/schema.sql, .planning/phases/store-location/store-location-STATE.md (driver Python đã chốt)</read_first>
  <action>
Theo store-location-DESIGN.md (PostgreSQL chạy bằng Docker). `src/db.py`: `get_connection()` tái dùng `src.data_loader.connect_from_env` (đọc `POSTGRES_*` từ biến môi trường hoặc `.env` không commit, cổng từ `POSTGRES_PORT`; không viết lại logic kết nối), driver psycopg 3; hàm ghi vào CSDL phải gọi `src.data_loader.commit_if_needed(conn)` sau giao dịch (psycopg 3 mở giao dịch ngầm khi SELECT, `conn.transaction()` lồng bên trong chỉ là savepoint); kết nối lỗi ném lỗi có thông báo rõ (không in mật khẩu). `app.py`: khung Streamlit với các tab (Dữ liệu, Nhu cầu, AHP, Kết quả); tab Dữ liệu đọc `mat_bang` nối `khu_vuc`, hiển thị bảng gồm giá thuê, diện tích, nguồn, ngày thu thập; kết nối lỗi thì `st.error` kèm hướng dẫn `docker compose up -d`, các tab còn lại vẫn mở. Thêm streamlit, plotly vào `requirements.txt` (ghi phiên bản).
  </action>
  <verify>`pytest tests/test_db.py -q`</verify>
  <acceptance_criteria>
    - Unit test `tests/test_db.py` pass (thiếu biến môi trường và sai mật khẩu đều báo lỗi rõ, không lộ mật khẩu)
    - `grep -n "streamlit" requirements.txt` có kết quả
    - `app.py` có đủ 4 tab: Dữ liệu, Nhu cầu, AHP, Kết quả
  </acceptance_criteria>
  <done>App mở được, hiển thị dữ liệu từ CSDL; mất kết nối chỉ hiện lỗi.</done>
</task>

<task type="auto">
  <name>Task 2: Form hai tham số nhu cầu và bảng độ lệch</name>
  <files>app.py, tests/test_app.py</files>
  <read_first>src/scoring.py, docs/validation.md (P*, A* mặc định đã chốt ở decision-engine-03), .planning/phases/decision-engine/decision-engine-DESIGN.md</read_first>
  <action>
Tab Nhu cầu: hai ô nhập P* (triệu đồng/tháng) và A* (m²), giá trị khởi tạo là P*, A* mặc định trong `docs/validation.md`. Giá trị ≤ 0, rỗng hoặc không phải số → hiện `st.error` và không tính, lấy thông báo từ `scoring.deviation` (không viết lại công thức). Giá trị hợp lệ → hiển thị bảng mỗi mặt bằng gồm giá thuê gốc, diện tích gốc, C1, C2 (độ lệch, hiển thị dạng %), kèm lời giải thích ngắn công thức `d = |x − p| / p`. Không mặt bằng nào bị ẩn. Tái sử dụng hàm trong `src/scoring.py`.
  </action>
  <verify>`pytest tests/test_app.py -q`</verify>
  <acceptance_criteria>
    - Unit test `tests/test_app.py` pass (dùng `streamlit.testing.v1.AppTest`)
    - Test nhập P* = 0 và P* = "abc" ra thông báo lỗi, app không ném ngoại lệ
    - Test với P*, A* hợp lệ ra đủ số dòng bằng số mặt bằng, cột C1, C2 đúng với `scoring.deviation`
  </acceptance_criteria>
  <done>Form tham số chặn đúng đầu vào sai; bảng độ lệch hiển thị đầy đủ.</done>
</task>

<task type="auto">
  <name>Task 3: Panel nhập ma trận AHP và kiểm CR</name>
  <files>app.py, tests/test_app.py</files>
  <read_first>src/ahp.py, data/ahp/default_matrix.csv, docs/ahp-survey.md</read_first>
  <action>
Tab AHP: nạp ma trận đã lưu của bộ ưu tiên hiện tại bằng `weights_store.load_matrix` (bảng `so_sanh_cap`), nếu chưa có thì nạp ma trận mặc định `data/ahp/default_matrix.csv`; khi ma trận hợp lệ và CR ≤ 0,10, nút "Lưu" gọi `weights_store.save_weights(..., matrix=...)` để lưu trọng số, CR và ma trận; chế độ nâng cao cho phép sửa các ô phía trên đường chéo (28 cặp), ô đối xứng tự lấy nghịch đảo. Hiển thị trọng số C1..C8, λmax, CI, CR (RI = 1,41). `can_run_topsis(CR)` sai → hiển thị "ma trận chưa nhất quán", ghi vào `st.session_state` cờ chặn xếp hạng. Ma trận không hợp lệ (ô ≤ 0, không phải số) → `st.error`, không dừng app. Tái sử dụng `src/ahp.py`.
  </action>
  <verify>`pytest tests/test_app.py -q`</verify>
  <acceptance_criteria>
    - Unit test `tests/test_app.py` pass với ca ma trận mặc định (CR ≤ 0,10, cờ cho phép chạy) và ca ma trận sửa làm CR > 0,10 (cờ chặn)
    - Ô nhập sai (0, chữ) hiện lỗi, app không ném ngoại lệ
    - Hiển thị đủ 8 trọng số có tổng bằng 1
  </acceptance_criteria>
  <done>Panel AHP hiển thị trọng số, CR và chặn chạy xếp hạng khi ma trận không nhất quán.</done>
</task>
</tasks>

<verification>
- [ ] `pytest tests/test_db.py tests/test_app.py -q` pass
- [ ] `streamlit run app.py` mở được và hiển thị 4 tab (kiểm bằng tay hoặc AppTest)
</verification>

<success_criteria>
- Tất cả task đã hoàn thành
- Verification pass
- REQ-UI-01 phần đầu vào (xem dữ liệu, nhập nhu cầu, độ lệch, AHP) có bằng chứng
</success_criteria>

<output>
Sau khi hoàn thành, tạo `.planning/phases/demo-app/demo-app-01-SUMMARY.md`
</output>
