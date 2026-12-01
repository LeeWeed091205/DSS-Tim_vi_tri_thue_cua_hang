---
phase: decision-engine
plan: 02
type: execute
wave: 1
depends_on: ["store-location-01"]
files_modified:
  - src/ahp.py
  - src/weights_store.py
  - tests/test_ahp.py
  - tests/test_weights_store.py
  - data/ahp/default_matrix.csv
  - docs/ahp-survey.md
autonomous: false
requirements: [REQ-AHP-01]
user_setup:
  - "Nhóm khảo sát 3–5 người đánh giá để so sánh cặp 8 tiêu chí, hoặc tuyên bố rõ đây là ma trận mô phỏng nội bộ (BLK-02)"
must_haves:
  truths:
    - "Ma trận 8×8 (28 cặp) cho trọng số dương có tổng bằng 1 và hiển thị λmax, CI, CR (RI = 1,41)"
    - "Chỉ cho chạy TOPSIS khi CR ≤ 0,10; CR cao hơn bị báo rõ là ma trận chưa nhất quán"
    - "Ma trận mặc định có CR ≤ 0,10 và ghi rõ nguồn (khảo sát hay mô phỏng)"
    - "Trọng số và CR lưu được vào trong_so và bo_uu_tien.ty_so_cr"
  preserved: []
  artifacts:
    - path: "src/ahp.py"
      provides: "Trọng số AHP, λmax, CI, CR, kiểm tra ma trận, gộp ma trận nhiều người"
      exports: ["ahp_weights", "consistency_ratio", "aggregate_matrices", "can_run_topsis"]
    - path: "src/weights_store.py"
      provides: "Lưu trọng số, CR và ma trận so sánh cặp (so_sanh_cap) vào PostgreSQL"
      exports: ["save_weights", "load_matrix"]
    - path: "data/ahp/default_matrix.csv"
      provides: "Ma trận so sánh cặp 8×8 mặc định theo thứ tự C1..C8"
    - path: "docs/ahp-survey.md"
      provides: "Nguồn, người đánh giá, cách tổng hợp, kết quả CR"
  key_links:
    - from: "src/weights_store.py"
      to: "db/schema.sql"
      via: "bảng trong_so và bo_uu_tien (ty_so_cr)"
      pattern: "trong_so"
    - from: "data/ahp/default_matrix.csv"
      to: "src/ahp.py"
      via: "ahp_weights đọc ma trận"
      pattern: "default_matrix"
---

<objective>
Cài AHP (trọng số, λmax, CI, CR, cổng CR ≤ 0,10), thu ma trận so sánh cặp 8×8 và lưu trọng số vào CSDL.
Mục đích: trọng số 8 tiêu chí hợp lệ cho TOPSIS, truy vết được nguồn ma trận (BLK-02).
Output: `src/ahp.py`, `src/weights_store.py`, test, ma trận mặc định và ghi chú khảo sát.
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
</context>

<tasks>
<task type="auto">
  <name>Task 1: Cài hàm AHP và cổng CR kèm test</name>
  <files>src/ahp.py, tests/test_ahp.py</files>
  <read_first>.planning/phases/decision-engine/decision-engine-REQUIREMENTS.md (REQ-AHP-01), docs/data-dictionary.md (thứ tự C1..C8)</read_first>
  <action>
Theo REQ-AHP-01 (AHP 8 tiêu chí, RI = 1,41 với n = 8):
  - `ahp_weights(matrix)` trả trọng số dương, tổng bằng 1, cùng `λmax`, `CI = (λmax − n)/(n − 1)`, `CR = CI / RI`; bảng RI theo n (1…10); `n ≤ 2` có CR = 0. Kiểm tra ma trận: vuông, dương, đường chéo 1, nghịch đảo (`a_ij · a_ji = 1` trong sai số), vi phạm → `ValueError` có thông báo.
  - `aggregate_matrices(list_of_matrices)` gộp ý kiến nhiều người bằng trung bình nhân từng ô (tính nghịch đảo giữ nguyên).
  - `can_run_topsis(cr)` trả đúng khi `CR ≤ 0,10`; ngược lại trả sai kèm thông báo "ma trận chưa nhất quán".
  - Test: ma trận đơn vị (trọng số bằng nhau, CR = 0); ma trận 3×3 có đáp án tính tay; ma trận 8×8 nhất quán hoàn hảo; ma trận không nghịch đảo bị chặn; CR = 0,10 đúng ngưỡng; `aggregate_matrices` giữ tính nghịch đảo.
  </action>
  <verify>`pytest tests/test_ahp.py -q`</verify>
  <acceptance_criteria>
    - Unit test `tests/test_ahp.py` pass
    - Test có ca ma trận đơn vị, 3×3 tính tay, không nghịch đảo, CR sát ngưỡng 0,10
    - `grep -n "1.41" src/ahp.py` có kết quả (RI của n = 8)
  </acceptance_criteria>
  <done>Hàm AHP pass test; cổng CR hoạt động.</done>
</task>

<task type="checkpoint:human-action">
  <name>Task 2: Nhóm thu ma trận so sánh cặp 8×8 (BLK-02)</name>
  <files>data/ahp/default_matrix.csv, docs/ahp-survey.md</files>
  <read_first>docs/data-dictionary.md (định nghĩa 8 tiêu chí và chiều lợi ích/chi phí), src/ahp.py</read_first>
  <action>
Việc chỉ con người làm được: mỗi người đánh giá (3–5 người, ví dụ chủ cửa hàng, người có kinh nghiệm bán lẻ, thành viên nhóm) điền ma trận 8×8 theo thang Saaty 1–9 cho 28 cặp (C1..C8; C1, C2 là độ lệch so với nhu cầu, C6 là số tiện ích trong 500 m). Gộp bằng `aggregate_matrices` và kiểm CR. Nếu CR > 0,10, người đánh giá xem lại các cặp lệch nhất. Nếu nhóm không khảo sát được, ghi rõ trong `docs/ahp-survey.md` đây là ma trận mô phỏng nội bộ (không giả vờ là khảo sát). Lưu ma trận mặc định vào `data/ahp/default_matrix.csv` và ghi nguồn, số người, ngày, cách gộp, CR vào `docs/ahp-survey.md`.
Resume signal: nhóm báo "ma trận xong" kèm CR; gỡ BLK-02 khi `CR ≤ 0,10`.
  </action>
  <verify>`python -c "import numpy as np; from src.ahp import ahp_weights; m=np.loadtxt('data/ahp/default_matrix.csv', delimiter=','); print(ahp_weights(m))"` in ra CR không vượt 0,10.</verify>
  <acceptance_criteria>
    - `data/ahp/default_matrix.csv` là ma trận 8×8 hợp lệ (đường chéo 1, nghịch đảo)
    - CR của ma trận ≤ 0,10
    - `docs/ahp-survey.md` ghi rõ nguồn: khảo sát N người hay mô phỏng nội bộ
  </acceptance_criteria>
  <done>Có ma trận mặc định CR ≤ 0,10 và nguồn được ghi rõ; BLK-02 được gỡ.</done>
</task>

<task type="auto">
  <name>Task 3: Lưu trọng số và CR vào CSDL</name>
  <files>src/weights_store.py, tests/test_weights_store.py</files>
  <read_first>db/schema.sql (bảng bo_uu_tien, trong_so, tieu_chi), docker-compose.yml, .planning/phases/store-location/store-location-STATE.md (quyết định về ty_so_cr NULL và driver Python)</read_first>
  <action>
Dùng driver đã chốt ở store-location-01 (psycopg 3). `save_weights(conn, ma_bo, weights_by_ma_ky_hieu, cr, matrix=None)` trong một giao dịch: kiểm tra `can_run_topsis`/tổng trọng số bằng 1 (sai số 1e-6), tìm `ma_tc` theo `ma_ky_hieu` C1..C8, ghi `trong_so` (ghi đè nếu đã có cho `ma_bo`), cập nhật `bo_uu_tien.ty_so_cr`, và nếu có `matrix` (8×8) thì ghi 28 dòng nửa trên đường chéo (`ma_tc_i < ma_tc_j`) vào bảng `so_sanh_cap` (`gia_tri_saaty`, ghi đè nếu đã có). Thêm `load_matrix(conn, ma_bo)` dựng lại ma trận 8×8 từ `so_sanh_cap` (ô dưới đường chéo = nghịch đảo, đường chéo = 1); `None` nếu chưa có. Kết nối bằng `src.data_loader.connect_from_env` (cổng từ `POSTGRES_PORT`, không gán cứng) và gọi `src.data_loader.commit_if_needed(conn)` sau giao dịch ghi (psycopg 3: `conn.transaction()` chỉ là savepoint nếu người gọi đã mở giao dịch ngầm, dữ liệu sẽ mất khi đóng kết nối); test kiểm dữ liệu bằng một kết nối khác sau khi ghi. Trọng số ngoài (0,1) hoặc thiếu tiêu chí → `ValueError`, không ghi gì. Test tích hợp chạy trên PostgreSQL trong Docker (khởi động từ store-location-01), dọn dữ liệu test sau khi chạy.
  </action>
  <verify>`docker compose up -d` rồi `pytest tests/test_weights_store.py -q`</verify>
  <acceptance_criteria>
    - Unit test `tests/test_weights_store.py` pass với PostgreSQL đang chạy
    - Sau `save_weights`, `select sum(trong_so_w) from trong_so where ma_bo = :id` bằng 1 (sai số 1e-6) và `ty_so_cr` được cập nhật
    - Trọng số không hợp lệ không ghi dòng nào vào `trong_so` hoặc `so_sanh_cap`
    - Sau `save_weights(..., matrix=m)`, `select count(*) from so_sanh_cap where ma_bo = :id` bằng 28 và `load_matrix` trả lại đúng ma trận `m` (sai số 1e-9)
  </acceptance_criteria>
  <done>Trọng số và CR được lưu đúng vào CSDL, lỗi đầu vào bị chặn không ghi nửa chừng.</done>
</task>
</tasks>

<verification>
- [ ] `pytest tests/test_ahp.py tests/test_weights_store.py -q` pass (CSDL đang chạy)
- [ ] CR của ma trận mặc định ≤ 0,10 và nguồn được ghi rõ
</verification>

<success_criteria>
- Tất cả task đã hoàn thành
- Verification pass
- REQ-AHP-01 có bằng chứng bằng test và ma trận mặc định hợp lệ
</success_criteria>

<output>
Sau khi hoàn thành, tạo `.planning/phases/decision-engine/decision-engine-02-SUMMARY.md`
</output>
