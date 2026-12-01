---
phase: demo-app
plan: 04
type: execute
wave: 4
depends_on: ["demo-app-03"]
files_modified:
  - README.md
  - db/seed_demo.sql
  - docs/demo-backup/
autonomous: false
requirements: [REQ-OFFLINE-01]
user_setup:
  - "Máy chạy demo cài Docker và đã kéo image PostgreSQL khi còn mạng (gỡ BLK-03)"
must_haves:
  truths:
    - "README ghi đúng thứ tự: docker compose khởi động PostgreSQL rồi streamlit run app.py"
    - "Sau khi image đã được kéo, demo chạy không cần internet"
    - "Toàn bộ test (độ lệch, AHP, TOPSIS kể cả cột hằng số và 1 mặt bằng) pass"
    - "Có schema.sql, seed.sql hoặc dump dữ liệu, ảnh hoặc video demo dự phòng"
    - "Không có mật khẩu hoặc dữ liệu cá nhân trong git"
  preserved: []
  artifacts:
    - path: "README.md"
      provides: "Hướng dẫn cài Docker, kéo image, chạy CSDL, chạy app, chạy test, demo dự phòng"
      contains: "docker compose up -d"
    - path: "db/seed_demo.sql"
      provides: "Dump dữ liệu giả lập để dựng lại CSDL (dump dữ liệu thật `db/seed_real.sql` làm ở real-data-03)"
    - path: "docs/demo-backup/"
      provides: "Ảnh hoặc video demo dự phòng"
  key_links:
    - from: "README.md"
      to: "docker-compose.yml"
      via: "lệnh khởi động CSDL"
      pattern: "docker compose"
    - from: "README.md"
      to: "app.py"
      via: "lệnh streamlit run app.py"
      pattern: "streamlit run app.py"
---

<objective>
Hoàn thiện khả năng tái lập demo: README một thứ tự lệnh, dump dữ liệu, chạy toàn bộ test, demo dự phòng ảnh/video, kiểm chạy khi không có mạng.
Mục đích: demo trình bày ổn định, kể cả khi máy trình chiếu không dựng được Docker.
Output: `README.md`, `db/seed_demo.sql`, `docs/demo-backup/`.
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
@.planning/phases/store-location/store-location-DESIGN.md
</context>

<tasks>
<task type="checkpoint:decision">
  <name>Task 1: Chốt dạng demo dự phòng (Điểm còn mở của SPEC)</name>
  <files>.planning/phases/demo-app/demo-app-STATE.md</files>
  <read_first>.planning/phases/demo-app/demo-app-SPEC.md (mục Điểm còn mở)</read_first>
  <action>
Hỏi user qua AskUserQuestion dạng demo dự phòng khi máy trình chiếu không dựng được Docker: ảnh chụp màn hình các bước chính, video quay màn hình một lượt chạy, hoặc cả hai. Nêu hệ quả (dung lượng repo, công sức, tính thuyết phục). Ghi lựa chọn vào Decisions log của `demo-app-STATE.md`. Không tự quyết hộ user.
  </action>
  <verify>Đọc lại `demo-app-STATE.md`, thấy dòng Decisions log về demo dự phòng với plan = 04.</verify>
  <acceptance_criteria>
    - Decisions log có dòng ghi lựa chọn và ngày
  </acceptance_criteria>
  <done>Dạng demo dự phòng đã chốt; resume signal: user chọn.</done>
</task>

<task type="auto">
  <name>Task 2: README, dump dữ liệu và chạy toàn bộ test</name>
  <files>README.md, db/seed_demo.sql</files>
  <read_first>docker-compose.yml, .env.example, requirements.txt, docs/data-dictionary.md, docs/validation.md, app.py</read_first>
  <action>
Theo store-location-DESIGN.md (PostgreSQL chạy bằng Docker) và REQ-OFFLINE-01:
  - `README.md` (tiếng Việt): mục tiêu, yêu cầu (Python, Docker), bước 0 làm khi còn mạng (`docker compose pull`, `pip install -r requirements.txt`), thứ tự chạy (`cp .env.example .env`, đặt `POSTGRES_PASSWORD`, `docker compose up -d`, chờ healthy, `streamlit run app.py`), chạy test (`pytest -q`), nạp lại dữ liệu từ `db/seed_demo.sql`, cách chạy offline, mục demo dự phòng, cấu trúc thư mục.
  - `db/seed_demo.sql`: dump chỉ dữ liệu hiện có trong CSDL (giả lập, tiền tố `SYNTHETIC:`; dữ liệu thật chỉ nạp ở phase `real-data` nên dump thật làm ở đó) (`pg_dump --data-only` các bảng khu_vuc, mat_bang, doi_thu, mat_bang_doi_thu, tien_ich, mat_bang_tien_ich), kiểm không chứa mật khẩu hay thông tin cá nhân.
  - Chạy toàn bộ `pytest -q` và sửa/báo test lỗi; xác nhận có test độ lệch (bằng 0, đối xứng, tham số sai), AHP và TOPSIS (cột hằng số, 1 mặt bằng).
  - Thử dựng lại từ đầu: `docker compose down -v`, `docker compose up -d`, nạp `db/seed_demo.sql`, chạy `python -m src.run_ranking --ma-bo 1`.
  </action>
  <verify>`pytest -q` rồi `docker compose down -v && docker compose up -d` và nạp `db/seed_demo.sql`, sau đó `python -m src.run_ranking --ma-bo 1`</verify>
  <acceptance_criteria>
    - `pytest -q` pass toàn bộ
    - `grep -c "docker compose up -d" README.md` lớn hơn 0 và `grep -c "streamlit run app.py" README.md` lớn hơn 0
    - `grep -ci "password" db/seed_demo.sql` bằng 0 (không lộ mật khẩu)
    - Sau khi dựng lại từ đầu, `python -m src.run_ranking --ma-bo 1` in bảng thứ hạng
  </acceptance_criteria>
  <done>README đúng thứ tự lệnh, dữ liệu dựng lại được, toàn bộ test pass.</done>
</task>

<task type="checkpoint:human-action">
  <name>Task 3: Tạo demo dự phòng và chạy thử không có mạng (BLK-03)</name>
  <files>docs/demo-backup/</files>
  <read_first>README.md, .planning/phases/demo-app/demo-app-STATE.md (dạng demo dự phòng đã chốt)</read_first>
  <action>
Việc chỉ con người làm được: (1) làm theo README trên máy demo hoặc bản clone sạch, tắt mạng sau khi đã kéo image, xác nhận app chạy từ nhập P*, A* đến kết quả và độ nhạy; (2) tạo demo dự phòng theo dạng đã chốt ở Task 1 (ảnh chụp các bước chính hoặc video quay một lượt chạy) lưu trong `docs/demo-backup/`; (3) ghi vào STATE kết quả chạy thử (máy, hệ điều hành, có Docker hay không). Nếu Docker không chạy được trên máy demo, ghi rõ và dùng demo dự phòng cho buổi trình bày.
Resume signal: nhóm báo "demo xong" kèm kết quả chạy thử; gỡ BLK-03 hoặc ghi lý do chưa gỡ.
  </action>
  <verify>Liệt kê thư mục: `ls docs/demo-backup` có tệp ảnh hoặc video; kiểm nội dung README khớp bước đã chạy.</verify>
  <acceptance_criteria>
    - `docs/demo-backup/` có ít nhất một tệp ảnh hoặc video theo dạng đã chốt
    - STATE ghi kết quả chạy thử không có mạng và trạng thái BLK-03
  </acceptance_criteria>
  <done>Demo dự phòng sẵn sàng và có kết quả chạy thử offline.</done>
</task>
</tasks>

<verification>
- [ ] `pytest -q` pass toàn bộ
- [ ] README làm theo được từ bản clone sạch
- [ ] `docs/demo-backup/` có ảnh hoặc video
</verification>

<success_criteria>
- Tất cả task đã hoàn thành
- Verification pass
- REQ-OFFLINE-01 đạt: một thứ tự lệnh tài liệu hóa, test pass, README, dump dữ liệu, demo dự phòng
</success_criteria>

<output>
Sau khi hoàn thành, tạo `.planning/phases/demo-app/demo-app-04-SUMMARY.md`
</output>
