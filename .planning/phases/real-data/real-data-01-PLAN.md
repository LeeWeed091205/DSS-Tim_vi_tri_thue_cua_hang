---
phase: real-data
plan: 01
type: execute
wave: 1
depends_on: ["store-location-02"]
files_modified:
  - data/collected/mat_bang.csv
  - data/collected/mat_bang_doi_thu.csv
  - data/collected/mat_bang_tien_ich.csv
autonomous: false
requirements: [REQ-DATA-02]
user_setup:
  - "Nhóm thu thập tối thiểu 5 mặt bằng pilot và điền 3 file CSV mẫu (BLK-01)"
must_haves:
  truths:
    - "5 mặt bằng pilot thật thuộc cùng một khu vực, mỗi mặt bằng có nguồn và ngày thu thập"
    - "Dữ liệu pilot nạp vào PostgreSQL qua bộ nạp, không lỗi validate"
    - "Dữ liệu thật phân biệt được với dữ liệu giả lập (không có tiền tố SYNTHETIC:)"
  preserved: []
  artifacts:
    - path: "data/collected/mat_bang.csv"
      provides: "Dữ liệu mặt bằng pilot (5 dòng thật)"
  key_links:
    - from: "data/collected/mat_bang.csv"
      to: "docs/data-dictionary.md"
      via: "cột thô phục vụ C3–C8 theo quy tắc đo"
    - from: "data/collected/mat_bang.csv"
      to: "src/data_loader.py"
      via: "load_directory đọc 3 file CSV"
      pattern: "collected"
---

<objective>
Nhóm thu thập 5 mặt bằng pilot thật, điền 3 file CSV và nạp vào PostgreSQL bằng bộ nạp của `store-location-02`.
Mục đích: kiểm chứng sớm khả năng thu thập dữ liệu thật (BLK-01) và chất lượng hợp đồng dữ liệu trước khi mở rộng.
Output: 5 mặt bằng pilot thật trong 3 file CSV và trong CSDL.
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
@.planning/phases/store-location/store-location-DESIGN.md
@.planning/phases/store-location/store-location-02-SUMMARY.md
</context>

<tasks>
<task type="checkpoint:human-action">
  <name>Task 1: Nhóm thu thập 5 mặt bằng pilot thật (BLK-01)</name>
  <files>data/collected/mat_bang.csv, data/collected/mat_bang_doi_thu.csv, data/collected/mat_bang_tien_ich.csv</files>
  <read_first>docs/data-dictionary.md (quy tắc đo từng tiêu chí), .planning/phases/real-data/real-data-STATE.md (BLK-01)</read_first>
  <action>
Việc chỉ con người làm được: (1) xác minh ranh giới hành chính hiện hành của khu vực khảo sát (dự kiến Cầu Giấy, Hà Nội) từ nguồn chính thức và ghi nguồn; (2) thu thập 5 mặt bằng thật trong cùng khu vực; (3) điền 3 file CSV theo dòng tiêu đề, mỗi mặt bằng có `nguon_url`, `ngay_thu_thap` (`YYYY-MM-DD`), giá thuê (triệu đồng/tháng), diện tích (m²), dữ liệu thô cho C3–C8, các đối thủ và tiện ích quanh mặt bằng với khoảng cách. Không đưa dữ liệu giả lập vào các file này (dữ liệu giả lập chỉ nằm trong CSDL, tiền tố `SYNTHETIC:`); không trộn khu vực chỉ để đủ số lượng. Không ghi số điện thoại, tên hay thông tin liên hệ cá nhân của chủ nhà hoặc người đăng tin vào CSV (chỉ lưu `nguon_url` và ghi chú cách đánh giá); các file này được commit vào git.
Resume signal: nhóm báo "pilot xong" kèm khu vực đã xác nhận; ghi vào Decisions log và gỡ BLK-01 khi có ≥5 bản ghi đủ trường bắt buộc.
  </action>
  <verify>`python -c "import pandas as pd; print(len(pd.read_csv('data/collected/mat_bang.csv')))"` ra ít nhất 5.</verify>
  <acceptance_criteria>
    - `mat_bang.csv` có ít nhất 5 dòng dữ liệu cùng một khu vực
    - Mỗi dòng có `nguon_url` (không bắt đầu bằng `SYNTHETIC:`) và `ngay_thu_thap`
    - STATE ghi khu vực đã xác nhận và nguồn ranh giới
  </acceptance_criteria>
  <done>5 mặt bằng pilot thật có trong file CSV; BLK-01 được gỡ hoặc ghi rõ lý do chưa gỡ.</done>
</task>

<task type="auto">
  <name>Task 2: Nạp pilot vào PostgreSQL và kiểm tra</name>
  <files>data/collected/mat_bang.csv</files>
  <read_first>src/data_loader.py, docker-compose.yml, .env.example</read_first>
  <action>
Với PostgreSQL đang chạy, chạy `python -m src.data_loader --dir data/collected`. Có lỗi validate thì in lỗi theo dòng, không nạp, báo nhóm sửa CSV. Nạp thành công thì truy vấn kiểm tra trên dữ liệu thật (loại các dòng `SYNTHETIC:`): số mặt bằng, mỗi mặt bằng có ít nhất một dòng ở `mat_bang_doi_thu` và `mat_bang_tien_ich`, giá thuê và diện tích gốc khớp CSV.
  </action>
  <verify>`docker compose exec -T db psql -U dss -d store_dss -tAc "select count(*) from mat_bang where nguon_url not like 'SYNTHETIC:%'"`</verify>
  <acceptance_criteria>
    - Số mặt bằng không giả lập trong CSDL là ít nhất 5
    - Không mặt bằng thật nào thiếu dữ liệu đối thủ hoặc tiện ích (truy vấn `left join` không trả dòng thiếu)
    - Giá thuê và diện tích trong CSDL bằng giá trị trong CSV
  </acceptance_criteria>
  <done>Dữ liệu pilot thật nằm trong CSDL, không lỗi validate; sẵn sàng mở rộng ở `real-data-02`.</done>
</task>
</tasks>

<verification>
- [ ] Số mặt bằng không giả lập trong `mat_bang` ≥ 5
- [ ] Mỗi bản ghi pilot có nguồn và ngày thu thập
</verification>

<success_criteria>
- Tất cả task đã hoàn thành
- Verification pass
- BLK-01 được gỡ hoặc có quyết định rõ của nhóm
</success_criteria>

<output>
Sau khi hoàn thành, tạo `.planning/phases/real-data/real-data-01-SUMMARY.md`
</output>
