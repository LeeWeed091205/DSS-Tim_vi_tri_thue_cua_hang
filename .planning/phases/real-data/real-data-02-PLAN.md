---
phase: real-data
plan: 02
type: execute
wave: 2
depends_on: ["real-data-01"]
files_modified:
  - data/collected/mat_bang.csv
  - data/collected/mat_bang_doi_thu.csv
  - data/collected/mat_bang_tien_ich.csv
  - src/data_report.py
  - tests/test_data_report.py
  - docs/data-quality.md
autonomous: false
requirements: [REQ-DATA-02]
user_setup:
  - "Nhóm thu thập thêm mặt bằng thật cho đủ 10–20 mặt bằng cùng khu vực"
must_haves:
  truths:
    - "CSDL có 10–20 mặt bằng thật thuộc cùng một khu vực, mỗi mặt bằng có nguồn và ngày thu thập"
    - "Báo cáo chất lượng chỉ tính dữ liệu thật (loại SYNTHETIC:) và cho thấy dải giá thuê, diện tích đủ rộng để độ lệch phân biệt được mặt bằng"
    - "Dataset thật được nhóm xác nhận khóa, ghi vào Decisions log"
  preserved: []
  artifacts:
    - path: "src/data_report.py"
      provides: "Thống kê tóm tắt dataset thật (số lượng, min/trung vị/max giá thuê và diện tích, ô thiếu)"
      exports: ["summarize"]
    - path: "tests/test_data_report.py"
      provides: "Unit test hàm thống kê, gồm ca có lẫn dữ liệu giả lập"
    - path: "docs/data-quality.md"
      provides: "Báo cáo chất lượng dữ liệu của dataset thật đã khóa"
  key_links:
    - from: "src/data_report.py"
      to: "db/schema.sql"
      via: "truy vấn mat_bang, mat_bang_doi_thu, mat_bang_tien_ich"
      pattern: "mat_bang"
    - from: "docs/data-quality.md"
      to: "src/data_report.py"
      via: "số liệu sinh từ summarize()"
---

<objective>
Mở rộng, làm sạch và khóa dataset thật 10–20 mặt bằng trong PostgreSQL, kèm báo cáo chất lượng cho nhóm duyệt.
Mục đích: kiểm chứng mô hình trên dữ liệu thật ở `real-data-03`, đủ dải giá thuê và diện tích để độ lệch có ý nghĩa.
Output: dataset thật 10–20 mặt bằng trong CSDL, `src/data_report.py` có test, `docs/data-quality.md`.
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
@.planning/phases/real-data/real-data-01-SUMMARY.md
</context>

<tasks>
<task type="checkpoint:human-action">
  <name>Task 1: Nhóm thu thập thêm mặt bằng thật tới 10–20</name>
  <files>data/collected/mat_bang.csv, data/collected/mat_bang_doi_thu.csv, data/collected/mat_bang_tien_ich.csv</files>
  <read_first>docs/data-dictionary.md, data/collected/mat_bang.csv (5 dòng pilot)</read_first>
  <action>
Việc chỉ con người làm được: thu thập thêm mặt bằng thật cùng khu vực đã xác nhận ở `real-data-01`, tới tổng 10–20 mặt bằng; cố ý có nhiều mức giá thuê và diện tích để độ lệch so với nhu cầu có ý nghĩa; điền đủ 3 file CSV, mỗi dòng có `nguon_url` và `ngay_thu_thap`. Không đưa dữ liệu giả lập vào các file này. Resume signal: nhóm báo "đủ dữ liệu".
  </action>
  <verify>`python -c "import pandas as pd; print(len(pd.read_csv('data/collected/mat_bang.csv')))"` ra giá trị từ 10 đến 20.</verify>
  <acceptance_criteria>
    - `mat_bang.csv` có từ 10 đến 20 dòng dữ liệu cùng một khu vực
    - Mỗi dòng có `nguon_url` (không bắt đầu bằng `SYNTHETIC:`) và `ngay_thu_thap`
  </acceptance_criteria>
  <done>Đủ 10–20 mặt bằng thật trong file CSV, sẵn sàng nạp.</done>
</task>

<task type="auto">
  <name>Task 2: Nạp, kiểm tra và báo cáo chất lượng dữ liệu thật</name>
  <files>src/data_report.py, tests/test_data_report.py, docs/data-quality.md</files>
  <read_first>src/data_loader.py, docs/data-dictionary.md, db/schema.sql, docs/data-quality.md (mục Dữ liệu giả lập)</read_first>
  <action>
Trước khi nạp lại, tránh bản ghi trùng với 5 dòng pilot đã nạp ở `real-data-01` (plan `store-location-02` không quy định cách nạp lặp): xóa các dòng thật cũ (`nguon_url NOT LIKE 'SYNTHETIC:%'`, cùng các dòng nối ở `mat_bang_doi_thu`, `mat_bang_tien_ich`) rồi nạp toàn bộ CSV một lần, hoặc nếu bộ nạp đã bỏ qua `nguon_url` có sẵn thì ghi rõ cách xử lý trong `docs/data-quality.md`; không bao giờ xóa dòng `SYNTHETIC:` ở bước này. Chạy lại bộ nạp (`python -m src.data_loader --dir data/collected`); lỗi validate thì in theo dòng và dừng. Viết `src/data_report.py` hàm `summarize` chỉ tính các dòng có `nguon_url NOT LIKE 'SYNTHETIC:%'` (số mặt bằng; min/trung vị/max của `gia_thue_tr` và `dien_tich_m2`; số ô thiếu của các cột thô cho C3–C8; mặt bằng thiếu đối thủ hoặc tiện ích) kèm unit test trên DataFrame nhỏ có lẫn dòng giả lập (phải bị loại khỏi thống kê). Cập nhật `docs/data-quality.md` với số liệu của dữ liệu thật: khu vực, ngày chạy, điểm cần lưu ý (cột thiếu, dải giá hẹp), giữ nguyên mục Dữ liệu giả lập đã có.
  </action>
  <verify>`pytest tests/test_data_report.py -q` rồi `python -m src.data_report` in thống kê khớp `docs/data-quality.md`.</verify>
  <acceptance_criteria>
    - Unit test `tests/test_data_report.py` pass, gồm ca dòng `SYNTHETIC:` không được tính
    - Số mặt bằng không giả lập từ 10 đến 20 và bằng đúng số dòng của `mat_bang.csv` (không trùng `nguon_url`)
    - `docs/data-quality.md` có min/trung vị/max giá thuê và diện tích của dữ liệu thật, và số ô thiếu theo từng cột
  </acceptance_criteria>
  <done>Dataset thật nạp thành công; báo cáo chất lượng có số liệu thật, không lẫn dữ liệu giả lập.</done>
</task>

<task type="checkpoint:human-verify">
  <name>Task 3: Nhóm duyệt báo cáo và khóa dataset thật</name>
  <files>.planning/phases/real-data/real-data-STATE.md</files>
  <read_first>docs/data-quality.md</read_first>
  <action>
Nhóm đọc `docs/data-quality.md`, kiểm tra thủ công vài bản ghi so với nguồn, rồi xác nhận khóa dataset thật hoặc chỉ ra chỗ cần thu thập thêm. Quyết định luôn cả việc giữ dữ liệu giả lập trong CSDL để thử/demo dự phòng hay gỡ bằng `purge_synthetic`. Ghi "dataset thật đã khóa" (kèm ngày, số mặt bằng, quyết định về dữ liệu giả lập) vào Decisions log của `real-data-STATE.md`. Sau khi khóa, mọi thay đổi dữ liệu thật phải qua plan mới.
  </action>
  <verify>Đọc `real-data-STATE.md` thấy dòng "dataset thật đã khóa" kèm ngày.</verify>
  <acceptance_criteria>
    - Decisions log có dòng ghi dataset thật đã khóa, ngày khóa và quyết định về dữ liệu giả lập
  </acceptance_criteria>
  <done>Dataset thật khóa; `real-data-03` có thể chạy lại xếp hạng trên dữ liệu này.</done>
</task>
</tasks>

<verification>
- [ ] `pytest tests/test_data_report.py -q` pass
- [ ] Số mặt bằng không giả lập trong `mat_bang` từ 10 đến 20
- [ ] `docs/data-quality.md` có số liệu thật và nhóm đã xác nhận khóa
</verification>

<success_criteria>
- Tất cả task đã hoàn thành
- Verification pass
- REQ-DATA-02 đạt đủ: 10–20 mặt bằng thật, có nguồn, dữ liệu sai bị báo theo dòng
</success_criteria>

<output>
Sau khi hoàn thành, tạo `.planning/phases/real-data/real-data-02-SUMMARY.md`
</output>
