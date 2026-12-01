---
phase: decision-engine
plan: 03
type: execute
wave: 2
depends_on: ["store-location-02", "decision-engine-01", "decision-engine-02"]
files_modified:
  - src/criteria_query.py
  - src/run_ranking.py
  - tests/test_criteria_query.py
  - docs/validation.md
autonomous: false
requirements: [REQ-NEED-01, REQ-AHP-01, REQ-TOPSIS-01]
user_setup: []
must_haves:
  truths:
    - "Truy vấn lấy được C1–C8 cho mọi mặt bằng từ PostgreSQL; C1, C2 là độ lệch, các cột gốc giữ nguyên"
    - "Chạy trọn luồng độ lệch, AHP, TOPSIS trên dữ liệu trong CSDL (giả lập trước) cho ra thứ hạng"
    - "Thứ hạng khớp tính tay/Excel trên ít nhất 3 mặt bằng của dataset trong CSDL"
    - "P* và A* mặc định tạm gần trung vị của dataset hiện có do user chốt (chốt lại ở real-data-03)"
  preserved: []
  artifacts:
    - path: "src/criteria_query.py"
      provides: "Truy vấn và quy đổi C1–C8 từ CSDL thành ma trận quyết định"
      exports: ["load_decision_matrix"]
    - path: "src/run_ranking.py"
      provides: "CLI chạy độ lệch, AHP, TOPSIS trên dữ liệu trong CSDL (giả lập trước, thật ở real-data); tự tạo bộ ưu tiên mẫu SYNTHETIC nếu ma_bo chưa có"
    - path: "docs/validation.md"
      provides: "Kết quả kiểm chứng và giá trị mặc định P*, A*"
  key_links:
    - from: "src/run_ranking.py"
      to: "src/topsis.py"
      via: "gọi topsis với ma trận và trọng số"
      pattern: "topsis"
    - from: "src/criteria_query.py"
      to: "docs/data-dictionary.md"
      via: "quy tắc đo C1–C8 và rubric"
---

<objective>
Nối bộ máy với dữ liệu trong CSDL (giả lập trước): truy vấn C1–C8 từ PostgreSQL, chạy trọn luồng, đối chiếu thứ hạng, rồi chốt P* và A* mặc định tạm.
Mục đích: kiểm chứng mô hình trên dữ liệu giả lập đúng ERD trước khi dựng giao diện ở `demo-app`; chạy lại trên dữ liệu thật ở phase `real-data`.
Output: `src/criteria_query.py`, `src/run_ranking.py`, test, `docs/validation.md`.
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
@.planning/phases/decision-engine/decision-engine-REQUIREMENTS.md
@.planning/phases/decision-engine/decision-engine-SPEC.md
@.planning/phases/decision-engine/decision-engine-DESIGN.md
@.planning/phases/decision-engine/decision-engine-STATE.md
@.planning/phases/store-location/store-location-DESIGN.md
@docs/data-dictionary.md
@docs/data-quality.md
</context>

<tasks>
<task type="auto">
  <name>Task 1: Truy vấn C1–C8 từ CSDL thành ma trận quyết định</name>
  <files>src/criteria_query.py, tests/test_criteria_query.py</files>
  <read_first>docs/data-dictionary.md, db/schema.sql, src/scoring.py, .planning/phases/store-location/store-location-STATE.md (quyết định Q8 về C4 và Q3 về CHECK)</read_first>
  <action>
Theo decision-engine-DESIGN.md (độ lệch tính khi truy vấn, không lưu) và quy tắc đo trong `docs/data-dictionary.md`: `load_decision_matrix(conn, ma_bo)` đọc `bo_uu_tien` (P*, A*), `mat_bang`, `mat_bang_doi_thu`, `mat_bang_tien_ich`, `khu_vuc`; trả bảng có giá thuê và diện tích gốc cùng 8 cột tiêu chí: C1, C2 qua `scoring.build_matrix`; C3 từ `dan_so / dien_tich_km2` theo phường rồi chia ngưỡng 1–5; C4 theo quyết định Q8; C5 = số đối thủ có `khoang_cach_m ≤ 500`; C6 = số tiện ích có `khoang_cach_di_bo_m ≤ 500`; C7, C8 theo rubric. Mặt bằng không có đối thủ hoặc tiện ích vẫn có mặt (đếm 0). Không mặt bằng nào bị loại. Tái sử dụng hàm trong `src/scoring.py`, không viết lại công thức độ lệch. Test trên dữ liệu nhỏ trong CSDL (dọn sau test).
  </action>
  <verify>`docker compose up -d` rồi `pytest tests/test_criteria_query.py -q`</verify>
  <acceptance_criteria>
    - Unit test `tests/test_criteria_query.py` pass với PostgreSQL đang chạy
    - Ma trận có đúng 8 cột tiêu chí và số dòng bằng số mặt bằng trong CSDL
    - Mặt bằng không có đối thủ vẫn xuất hiện với C5 = 0
  </acceptance_criteria>
  <done>Lấy được ma trận C1–C8 từ CSDL, khớp quy tắc đo trong data-dictionary.</done>
</task>

<task type="auto">
  <name>Task 2: Chạy trọn luồng trên dữ liệu trong CSDL và đối chiếu</name>
  <files>src/run_ranking.py, docs/validation.md</files>
  <read_first>src/criteria_query.py, src/ahp.py, src/topsis.py, data/ahp/default_matrix.csv, docs/data-quality.md</read_first>
  <action>
`src/run_ranking.py` (CLI, tham số `--ma-bo`, tùy chọn `--p-star`, `--a-star`): vì store-location-02 không tạo `nguoi_dung`/`bo_uu_tien`, nếu `--ma-bo` chưa tồn tại thì tạo một người dùng và bộ ưu tiên mẫu đánh dấu `SYNTHETIC:` (điền các cột bắt buộc theo `db/schema.sql`, P*/A* tạm = trung vị dữ liệu hiện có, cập nhật theo Task 3) rồi mới chạy; kèm test cho nhánh này. Đọc trọng số từ ma trận mặc định, kiểm `can_run_topsis`, gọi `load_decision_matrix`, chạy `topsis`, in bảng thứ hạng (điểm, hạng, độ lệch giá thuê và diện tích). Chạy trên dữ liệu trong CSDL (dữ liệu giả lập `SYNTHETIC:` khi chưa có dữ liệu thật). Chọn tối thiểu 3 mặt bằng và tự tính lại bằng tay/Excel từng bước (chuẩn hóa, nhân trọng số, A⁺/A⁻, D⁺, D⁻, C) rồi so với kết quả của chương trình; ghi bảng đối chiếu và sai số vào `docs/validation.md`. Thử đổi P* ±20% và ghi mặt bằng nào đổi hạng. Lệch quá 1e-6 so với tính tay → dừng, tìm lỗi trước khi tiếp tục.
  </action>
  <verify>`python -m src.run_ranking --ma-bo 1` in bảng thứ hạng; so với bảng đối chiếu trong `docs/validation.md`.</verify>
  <acceptance_criteria>
    - Chạy `python -m src.run_ranking --ma-bo 1` xuất bảng thứ hạng cho mọi mặt bằng, không lỗi
    - `docs/validation.md` có đối chiếu tính tay/Excel cho ít nhất 3 mặt bằng, sai số không vượt 1e-6
    - `docs/validation.md` ghi kết quả thử P* ±20% (mặt bằng đổi hạng)
  </acceptance_criteria>
  <done>Luồng độ lệch, AHP, TOPSIS chạy trên dữ liệu trong CSDL (giả lập) và khớp tính tay; có báo cáo kiểm chứng.</done>
</task>

<task type="checkpoint:decision">
  <name>Task 3: Chốt P* và A* mặc định (Câu hỏi còn mở số 1 của DESIGN)</name>
  <files>docs/validation.md, .planning/phases/decision-engine/decision-engine-STATE.md</files>
  <read_first>docs/data-quality.md (min/trung vị/max giá thuê và diện tích), docs/validation.md</read_first>
  <action>
Trình bày cho user trung vị, tứ phân vị của giá thuê và diện tích trong dataset hiện có (giả lập, chỉ là tạm), và thứ hạng mẫu khi đặt P*, A* ở các mức khác nhau. Hỏi user qua AskUserQuestion giá trị mặc định cho P* (triệu đồng/tháng) và A* (m²), kèm option "gần trung vị" làm đề xuất. Không tự quyết hộ user. Ghi giá trị đã chốt vào `docs/validation.md` và Decisions log của `decision-engine-STATE.md`.
  </action>
  <verify>Đọc lại `docs/validation.md` thấy P* và A* mặc định cùng ngày chốt.</verify>
  <acceptance_criteria>
    - `docs/validation.md` có P* và A* mặc định
    - Decisions log có dòng ghi quyết định và ngày
  </acceptance_criteria>
  <done>P* và A* mặc định đã chốt; `demo-app` dùng làm giá trị khởi tạo của form.</done>
</task>
</tasks>

<verification>
- [ ] `pytest tests/test_criteria_query.py -q` pass (CSDL đang chạy)
- [ ] `python -m src.run_ranking --ma-bo 1` chạy được và khớp đối chiếu tính tay
- [ ] P*, A* mặc định đã chốt và ghi lại
</verification>

<success_criteria>
- Tất cả task đã hoàn thành
- Verification pass
- REQ-NEED-01, REQ-AHP-01, REQ-TOPSIS-01 được kiểm chứng trên dữ liệu giả lập trong CSDL (chạy lại trên dữ liệu thật ở `real-data-03`)
</success_criteria>

<output>
Sau khi hoàn thành, tạo `.planning/phases/decision-engine/decision-engine-03-SUMMARY.md`
</output>
