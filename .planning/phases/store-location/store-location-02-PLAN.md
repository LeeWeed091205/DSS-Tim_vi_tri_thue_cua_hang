---
phase: store-location
plan: 02
type: execute
wave: 2
depends_on: ["store-location-01"]
files_modified:
  - requirements.txt
  - src/data_loader.py
  - tests/test_data_loader.py
  - src/synthetic_data.py
  - tests/test_synthetic_data.py
  - docs/data-quality.md
  - data/collected/mat_bang.csv
  - data/collected/mat_bang_doi_thu.csv
  - data/collected/mat_bang_tien_ich.csv
  - data/locations_synthetic.csv
autonomous: true
requirements: [REQ-DATA-01]
user_setup: []
must_haves:
  truths:
    - "Bộ nạp đọc 3 file CSV mẫu và nạp vào PostgreSQL trong một giao dịch"
    - "Dòng thiếu trường bắt buộc, sai kiểu, giá ≤ 0 hoặc diện tích ≤ 0 bị báo rõ theo file, dòng và trường"
    - "Sinh được dữ liệu giả lập theo đúng ERD (cột thô, không phải điểm 1–5) và nạp thẳng vào PostgreSQL ngay sau khi dựng DB"
    - "Mọi bản ghi giả lập có nguon_url bắt đầu bằng SYNTHETIC: và phân biệt được với dữ liệu thật; có lệnh gỡ không đụng dữ liệu thật"
    - "CSV giả lập cũ chỉ bị xóa sau khi user xác nhận"
  preserved: []
  artifacts:
    - path: "src/data_loader.py"
      provides: "Đọc CSV, validate theo dòng, nạp vào PostgreSQL"
      exports: ["validate_mat_bang", "load_directory"]
    - path: "src/synthetic_data.py"
      provides: "Sinh dữ liệu giả lập tái lập được (hạt ngẫu nhiên cố định), nạp và gỡ khỏi PostgreSQL"
      exports: ["generate_synthetic", "load_synthetic", "purge_synthetic"]
    - path: "tests/test_data_loader.py"
      provides: "Unit test validate dữ liệu không cần CSDL"
    - path: "tests/test_synthetic_data.py"
      provides: "Unit test sinh, đánh dấu SYNTHETIC và gỡ"
  key_links:
    - from: "src/data_loader.py"
      to: "db/schema.sql"
      via: "cột CSV khớp cột bảng mat_bang, doi_thu, tien_ich"
      pattern: "mat_bang"
    - from: "src/synthetic_data.py"
      to: "src/data_loader.py"
      via: "dữ liệu giả lập qua cùng validate_mat_bang"
      pattern: "validate_mat_bang"
---

<objective>
Viết bộ nạp CSV vào PostgreSQL có validate theo dòng, rồi sinh dữ liệu giả lập thẳng vào PostgreSQL theo ERD ngay sau khi dựng DB.
Mục đích: có dữ liệu thử đúng cấu trúc ERD để `decision-engine` và `demo-app` chạy trước khi có dữ liệu thật; dữ liệu giả lập luôn đánh dấu và gỡ được.
Output: `src/data_loader.py`, `src/synthetic_data.py`, test, ghi chú trong `docs/data-quality.md`; xóa `data/locations_synthetic.csv` sau khi user xác nhận.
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
@.planning/phases/store-location/store-location-REQUIREMENTS.md
@.planning/phases/store-location/store-location-SPEC.md
@.planning/phases/store-location/store-location-DESIGN.md
@.planning/phases/store-location/store-location-STATE.md
@.planning/phases/store-location/store-location-01-SUMMARY.md
</context>

<tasks>
<task type="auto">
  <name>Task 1: Bộ nạp và validate dữ liệu CSV</name>
  <files>requirements.txt, src/data_loader.py, tests/test_data_loader.py, data/collected/mat_bang.csv, data/collected/mat_bang_doi_thu.csv, data/collected/mat_bang_tien_ich.csv</files>
  <read_first>db/schema.sql, docs/data-dictionary.md, .planning/phases/store-location/store-location-STATE.md (quyết định Q1 nguồn bắt buộc, Q6 driver Python)</read_first>
  <action>
Theo store-location-DESIGN.md (CSV chỉ là định dạng nhập tạm, nguồn chính là PostgreSQL). Dùng driver đã chọn ở Q6:
  - Tạo 3 file CSV mẫu với dòng tiêu đề đúng cột (mat_bang: các cột của bảng `mat_bang` cùng tên phường/quận để tra khu vực; mat_bang_doi_thu: khóa mặt bằng (địa chỉ), ten_chuoi, loai_hinh, khoang_cach_m; mat_bang_tien_ich: khóa mặt bằng, ten_ti, loai_ti, quy_mo, khoang_cach_di_bo_m). Chỉ có tiêu đề: thư mục `data/collected/` dành cho dữ liệu thật.
  - `src/data_loader.py`: hàm thuần `validate_mat_bang(df)` (và tương tự cho hai file còn lại) trả danh sách lỗi `{file, dong, truong, ly_do}`: thiếu trường bắt buộc, sai kiểu, `gia_thue_tr <= 0`, `dien_tich_m2 <= 0`, khoảng cách < 0, enum không hợp lệ, ngày không đúng `YYYY-MM-DD`, thiếu `nguon_url` hoặc `ngay_thu_thap` (luôn bắt buộc ở bộ nạp: Q1 chọn cho phép NULL ở CSDL nên bộ nạp là chốt chặn duy nhất; dữ liệu giả lập điền `SYNTHETIC:...`). `load_directory(dir, conn)` chỉ nạp khi không có lỗi, trong một giao dịch, giữ nguyên giá trị gốc. CLI `python -m src.data_loader --dir data/collected`.
  - `tests/test_data_loader.py`: unit test không cần CSDL cho từng loại lỗi, dữ liệu hợp lệ và file rỗng.
  - `requirements.txt`: driver, pandas, pytest (ghi phiên bản đã dùng).
  </action>
  <verify>`pytest tests/test_data_loader.py -q`</verify>
  <acceptance_criteria>
    - Unit test `tests/test_data_loader.py` pass
    - Test có ca giá thuê = 0, diện tích âm, thiếu nguồn, ngày sai định dạng; mỗi ca báo đúng tên file, số dòng và tên trường
    - `grep -n "def validate_mat_bang" src/data_loader.py` có kết quả
  </acceptance_criteria>
  <done>Bộ nạp có test pass; CLI chạy được trên file rỗng mà không lỗi.</done>
</task>

<task type="auto">
  <name>Task 2: Sinh dữ liệu giả lập theo ERD, nạp vào PostgreSQL và ghi chú</name>
  <files>src/synthetic_data.py, tests/test_synthetic_data.py, docs/data-quality.md</files>
  <read_first>src/data_loader.py, db/schema.sql, docs/data-dictionary.md (rubric và ngưỡng 8 tiêu chí)</read_first>
  <action>
Theo store-location-DESIGN.md (dữ liệu giả lập sinh thẳng vào PostgreSQL theo ERD, đánh dấu SYNTHETIC; chưa có dữ liệu thật nên chạy trước):
  - `generate_synthetic(n, seed)` sinh `n` mặt bằng (mặc định 16, bằng số dòng của CSV giả lập cũ) với cột thô theo ERD (`gia_thue_tr`, `dien_tich_m2`, `dien_tich_de_xe_m2`, `luot_qua_lai_gio`, `tinh_trang_nha`, `thoi_han_hd_nam`, `la_chinh_chu`), cùng đối thủ và tiện ích quanh mặt bằng với `khoang_cach_m`, `khoang_cach_di_bo_m`; hạt ngẫu nhiên cố định để tái lập; nhiều phường để C3 có giá trị khác nhau. Dải giá thuê và diện tích là giả định ghi trong code (đề xuất 8–60 triệu/tháng, 30–200 m²), không phải số liệu thị trường. `nguon_url` luôn bắt đầu bằng `SYNTHETIC:`, `ngay_thu_thap` đúng `YYYY-MM-DD`.
  - `load_synthetic(conn, df)` nạp trong một giao dịch; dữ liệu phải qua `validate_mat_bang` của `src/data_loader.py` (tái sử dụng). `purge_synthetic(conn)` xóa các dòng có `nguon_url LIKE 'SYNTHETIC:%'` và các dòng nối tương ứng, không chạm dòng khác.
  - Test: cùng `seed` cho cùng kết quả; mọi dòng có tiền tố `SYNTHETIC:`; dữ liệu qua validate; `purge_synthetic` để nguyên dữ liệu không phải giả lập (đếm trước và sau); chạy trên PostgreSQL trong Docker, dọn sau test.
  - Chạy sinh vào CSDL (ghi lại `n`, `seed`) và ghi vào `docs/data-quality.md` mục "Dữ liệu giả lập": mục đích (thử/dự phòng, vì chưa có dữ liệu thật), `n`, `seed`, giả định dải giá và diện tích, cách nhận biết (tiền tố `SYNTHETIC:`), cách gỡ, cảnh báo không trộn vào báo cáo kết quả thật.
  </action>
  <verify>`docker compose up -d` rồi `pytest tests/test_synthetic_data.py -q`; sau đó `docker compose exec -T db psql -U dss -d store_dss -tAc "select count(*) from mat_bang where nguon_url like 'SYNTHETIC:%'"`</verify>
  <acceptance_criteria>
    - Unit test `tests/test_synthetic_data.py` pass với PostgreSQL đang chạy
    - Số dòng `SYNTHETIC:` trong `mat_bang` bằng `n` đã ghi; `select count(*) from mat_bang where nguon_url not like 'SYNTHETIC:%'` không đổi sau khi nạp rồi gỡ
    - `docs/data-quality.md` có mục "Dữ liệu giả lập" ghi `n`, `seed`, giả định, cách gỡ và cảnh báo
  </acceptance_criteria>
  <done>Dữ liệu giả lập đúng ERD có trong CSDL, đánh dấu và gỡ được, ghi chú đầy đủ.</done>
</task>

<task type="checkpoint:human-verify">
  <name>Task 3: User duyệt dữ liệu giả lập và xác nhận xóa CSV giả lập cũ</name>
  <files>data/locations_synthetic.csv</files>
  <read_first>docs/data-quality.md (mục Dữ liệu giả lập), data/locations_synthetic.csv</read_first>
  <action>
User xem dữ liệu giả lập trong CSDL (vài dòng mẫu và thống kê) và xác nhận hợp lý. Sau khi user xác nhận rõ ràng, xóa `data/locations_synthetic.csv` (tệp chưa commit trong git nên không khôi phục được từ lịch sử; user có thể giữ bản sao ngoài repo nếu muốn). Chưa xác nhận thì giữ nguyên tệp. Ghi quyết định vào Decisions log của `store-location-STATE.md`. Task này không chặn plan kế tiếp.
  </action>
  <verify>`ls data/` không còn `locations_synthetic.csv` sau khi user xác nhận; Decisions log có dòng ghi xác nhận.</verify>
  <acceptance_criteria>
    - Decisions log có dòng ghi user xác nhận dữ liệu giả lập và việc xóa CSV cũ (hoặc giữ lại kèm lý do)
    - Không tệp nào khác trong `data/` bị xóa
  </acceptance_criteria>
  <done>User đã duyệt dữ liệu giả lập; CSV giả lập cũ được xóa hoặc giữ theo quyết định của user.</done>
</task>
</tasks>

<verification>
- [ ] `pytest tests/test_data_loader.py tests/test_synthetic_data.py -q` pass (CSDL đang chạy)
- [ ] Dữ liệu không giả lập không đổi sau khi nạp và gỡ dữ liệu giả lập
- [ ] CSV giả lập cũ xử lý theo xác nhận của user
</verification>

<success_criteria>
- Tất cả task đã hoàn thành
- Verification pass
- REQ-DATA-01 có bằng chứng: bộ nạp validate theo dòng, dữ liệu giả lập đúng ERD nhận biết bằng tiền tố SYNTHETIC
</success_criteria>

<output>
Sau khi hoàn thành, tạo `.planning/phases/store-location/store-location-02-SUMMARY.md`
</output>
