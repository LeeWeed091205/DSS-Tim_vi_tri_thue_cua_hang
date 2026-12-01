---
phase: real-data
plan: 03
type: execute
wave: 3
depends_on: ["real-data-02", "decision-engine-03", "demo-app-04"]
files_modified:
  - docs/validation.md
  - db/seed_real.sql
  - README.md
  - docs/demo-backup/
autonomous: false
requirements: [REQ-REAL-01]
user_setup: []
must_haves:
  truths:
    - "Xếp hạng chạy trên dữ liệu thật (loại SYNTHETIC:) và khớp tính tay/Excel cho ít nhất 3 mặt bằng"
    - "P* và A* mặc định được chốt lại gần trung vị của dữ liệu thật"
    - "db/seed_real.sql chỉ chứa dữ liệu thật và không có mật khẩu"
    - "README và demo dự phòng cập nhật theo dữ liệu thật"
  preserved: []
  artifacts:
    - path: "docs/validation.md"
      provides: "Mục Dữ liệu thật: đối chiếu tính tay/Excel và P*/A* mặc định mới"
    - path: "db/seed_real.sql"
      provides: "Dump dữ liệu thật để dựng lại CSDL"
    - path: "docs/demo-backup/"
      provides: "Ảnh hoặc video demo dự phòng trên dữ liệu thật"
  key_links:
    - from: "docs/validation.md"
      to: "src/run_ranking.py"
      via: "kết quả chạy xếp hạng trên dữ liệu thật"
      pattern: "run_ranking"
    - from: "README.md"
      to: "db/seed_real.sql"
      via: "hướng dẫn nạp dữ liệu thật"
      pattern: "seed_real"
---

<objective>
Chạy lại xếp hạng và demo trên dữ liệu thật; chốt lại P*/A* mặc định; dump dữ liệu thật; cập nhật README và demo dự phòng.
Mục đích: thay các kết quả và sản phẩm đã làm trên dữ liệu giả lập bằng kết quả trên dữ liệu thật (REQ-REAL-01).
Output: `docs/validation.md` (mục dữ liệu thật), `db/seed_real.sql`, README và demo dự phòng cập nhật.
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
@.planning/phases/real-data/real-data-REQUIREMENTS.md
@.planning/phases/real-data/real-data-SPEC.md
@.planning/phases/real-data/real-data-STATE.md
@.planning/phases/real-data/real-data-02-SUMMARY.md
@.planning/phases/decision-engine/decision-engine-03-SUMMARY.md
@.planning/phases/demo-app/demo-app-04-SUMMARY.md
</context>

<tasks>
<task type="auto">
  <name>Task 1: Chạy lại xếp hạng trên dữ liệu thật, đối chiếu và dump</name>
  <files>docs/validation.md, db/seed_real.sql</files>
  <read_first>src/run_ranking.py, src/criteria_query.py, docs/validation.md, docs/data-quality.md, README.md</read_first>
  <action>
`load_decision_matrix` đọc mọi dòng `mat_bang` và không lọc theo nguồn, nên trước khi chạy phải đảm bảo CSDL chỉ còn dữ liệu thật: nếu còn dòng `SYNTHETIC:` thì chạy `purge_synthetic` (hoặc dựng CSDL sạch rồi nạp `data/collected`), kiểm bằng `select count(*) from mat_bang where nguon_url like 'SYNTHETIC:%'` ra 0; nếu nhóm đã quyết giữ dữ liệu giả lập ở `real-data-02`, sao lưu chúng trước (dump riêng) rồi nạp lại sau khi xong. Không sửa thuật toán ở plan này. Rồi chạy `python -m src.run_ranking --ma-bo 1`. Chọn tối thiểu 3 mặt bằng thật và tự tính lại bằng tay/Excel từng bước rồi so với chương trình; ghi bảng đối chiếu và sai số vào mục "Dữ liệu thật" của `docs/validation.md`. Thử đổi P* ±20% và ghi mặt bằng đổi hạng. Dump chỉ dữ liệu thật (`pg_dump --data-only` các bảng, loại dòng `SYNTHETIC:`) vào `db/seed_real.sql` và kiểm không chứa mật khẩu. Lệch quá 1e-6 so với tính tay → dừng, tìm lỗi.
  </action>
  <verify>`python -m src.run_ranking --ma-bo 1` rồi `grep -ci "password" db/seed_real.sql` (kỳ vọng 0).</verify>
  <acceptance_criteria>
    - `docs/validation.md` có mục "Dữ liệu thật" với đối chiếu tính tay/Excel cho ít nhất 3 mặt bằng, sai số không vượt 1e-6
    - `grep -ci "password" db/seed_real.sql` bằng 0
    - `db/seed_real.sql` không chứa dòng có `SYNTHETIC:`
  </acceptance_criteria>
  <done>Xếp hạng trên dữ liệu thật khớp tính tay; có dump dữ liệu thật.</done>
</task>

<task type="checkpoint:decision">
  <name>Task 2: Chốt lại P* và A* mặc định trên dữ liệu thật</name>
  <files>docs/validation.md, .planning/phases/real-data/real-data-STATE.md</files>
  <read_first>docs/data-quality.md (trung vị, tứ phân vị của dữ liệu thật), docs/validation.md</read_first>
  <action>
Trình bày cho user trung vị và tứ phân vị giá thuê, diện tích của dữ liệu thật và thứ hạng mẫu với các mức P*, A* khác nhau. Hỏi user qua AskUserQuestion giá trị mặc định mới (kèm option "gần trung vị" làm đề xuất). Cập nhật giá trị khởi tạo của form trong `docs/validation.md` (nguồn mà `app.py` đọc). Ghi quyết định và ngày vào Decisions log. Không tự quyết hộ user.
  </action>
  <verify>Đọc lại `docs/validation.md` thấy P*, A* mặc định mới và ngày chốt.</verify>
  <acceptance_criteria>
    - `docs/validation.md` có P*, A* mặc định mới trên dữ liệu thật
    - Decisions log có dòng ghi quyết định và ngày
  </acceptance_criteria>
  <done>P*, A* mặc định mới đã chốt và dùng làm giá trị khởi tạo của form.</done>
</task>

<task type="checkpoint:human-action">
  <name>Task 3: Cập nhật README và demo dự phòng theo dữ liệu thật</name>
  <files>README.md, docs/demo-backup/</files>
  <read_first>README.md, docs/demo-backup/, .planning/phases/demo-app/demo-app-STATE.md (dạng demo dự phòng đã chốt)</read_first>
  <action>
Việc chỉ con người làm được: (1) dựng lại CSDL từ đầu bằng `db/seed_real.sql` và chạy app từ nhập P*, A* đến kết quả và độ nhạy; (2) quay/chụp lại demo dự phòng (dạng đã chốt ở demo-app-04) trên dữ liệu thật và thay các tệp trong `docs/demo-backup/`; (3) cập nhật `README.md`: dùng `db/seed_real.sql`, nêu khu vực và số mặt bằng thật, ghi rõ dữ liệu giả lập chỉ để thử. Resume signal: nhóm báo "demo thật xong".
  </action>
  <verify>`ls docs/demo-backup` có tệp mới; `grep -c "seed_real" README.md` lớn hơn 0.</verify>
  <acceptance_criteria>
    - `docs/demo-backup/` có ảnh hoặc video chụp trên dữ liệu thật
    - `README.md` nhắc `db/seed_real.sql` và ghi rõ khu vực, số mặt bằng thật
  </acceptance_criteria>
  <done>README và demo dự phòng phản ánh dữ liệu thật.</done>
</task>
</tasks>

<verification>
- [ ] Đối chiếu tính tay/Excel khớp cho ít nhất 3 mặt bằng thật
- [ ] `db/seed_real.sql` không có mật khẩu và không có dòng `SYNTHETIC:`
- [ ] README và demo dự phòng cập nhật theo dữ liệu thật
</verification>

<success_criteria>
- Tất cả task đã hoàn thành
- Verification pass
- REQ-REAL-01 có bằng chứng
</success_criteria>

<output>
Sau khi hoàn thành, tạo `.planning/phases/real-data/real-data-03-SUMMARY.md`
</output>
