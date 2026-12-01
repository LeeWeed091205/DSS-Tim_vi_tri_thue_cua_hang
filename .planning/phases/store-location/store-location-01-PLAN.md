---
phase: store-location
plan: 01
type: execute
wave: 1
depends_on: []
files_modified:
  - db/schema.sql
  - db/seed_criteria.sql
  - db/check_constraints.sql
  - docker-compose.yml
  - .env.example
  - .gitignore
  - docs/data-dictionary.md
autonomous: false
requirements: [REQ-DATA-01, REQ-CRITERIA-01]
user_setup:
  - "Cài Docker Desktop (hoặc Docker Engine + Compose v2) trên máy chạy demo — gỡ BLK-03"
  - "Tạo file .env từ .env.example và đặt POSTGRES_PASSWORD (không commit)"
must_haves:
  truths:
    - "Một lệnh `docker compose up -d` khởi động PostgreSQL và tạo đủ 10 bảng của ERD"
    - "Bảng tieu_chi có đúng 8 dòng C1–C8 với kieu_tc đúng (C1, C2, C5 chi phí; C3, C4, C6, C7, C8 lợi ích)"
    - "Giá thuê và diện tích gốc nằm ở mat_bang; độ lệch không có cột lưu"
    - "Mọi Câu hỏi còn mở trong store-location-DESIGN.md có quyết định ghi vào Decisions log của store-location-STATE.md"
    - "docs/data-dictionary.md ghi quy tắc đo từ bảng/cột cho C1–C8"
  preserved: []
  artifacts:
    - path: "db/schema.sql"
      provides: "Schema PostgreSQL 10 bảng theo ERD, enum, khóa kép, CHECK"
      contains: "CREATE TABLE mat_bang"
    - path: "docker-compose.yml"
      provides: "Dịch vụ db (PostgreSQL) nạp schema.sql và seed_criteria.sql khi khởi tạo"
      contains: "docker-entrypoint-initdb.d"
    - path: "db/seed_criteria.sql"
      provides: "8 dòng C1–C8 cho bảng tieu_chi"
    - path: "docs/data-dictionary.md"
      provides: "Quy tắc đo và rubric C1–C8"
  key_links:
    - from: "docker-compose.yml"
      to: "db/schema.sql"
      via: "volume gắn vào /docker-entrypoint-initdb.d"
      pattern: "schema\\.sql"
    - from: "db/seed_criteria.sql"
      to: "docs/data-dictionary.md"
      via: "ma_ky_hieu C1..C8 khớp từng dòng"
---

<objective>
Chốt các quyết định còn mở của thiết kế dữ liệu, rồi dựng PostgreSQL bằng Docker Compose với schema 10 bảng, seed 8 tiêu chí và tài liệu quy tắc đo.
Mục đích: các phase sau (nạp dữ liệu, `decision-engine`, `demo-app`) cùng dùng một data contract đã khóa.
Output: `db/schema.sql`, `db/seed_criteria.sql`, `db/check_constraints.sql`, `docker-compose.yml`, `.env.example`, `docs/data-dictionary.md`.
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
</context>

<tasks>
<task type="checkpoint:decision">
  <name>Task 1: Chốt quyết định schema và công cụ (Câu hỏi còn mở số 1, 2, 3, 7, 9, 10 của DESIGN)</name>
  <files>.planning/phases/store-location/store-location-STATE.md</files>
  <read_first>.planning/phases/store-location/store-location-DESIGN.md (mục Câu hỏi còn mở và Quyết định)</read_first>
  <action>
Theo quyết định đã chốt trong DESIGN (phương án C: PostgreSQL Docker, ERD 10 bảng giữ nguyên). Task này gom các câu hỏi cùng chủ đề schema; mỗi câu vẫn có ô quyết định riêng và được ghi riêng vào Decisions log. Hỏi user qua AskUserQuestion, mỗi câu có option và hệ quả:
  - Q1: `mat_bang.nguon_url` và `ngay_thu_thap` đặt `NOT NULL` hay cho phép NULL và kiểm ở bước nạp dữ liệu.
  - Q2: `bo_uu_tien.ty_so_cr` cho phép NULL đến khi tính AHP, hay giữ `NOT NULL` với giá trị mặc định.
  - Q3: áp dụng các CHECK `gia_mong_muon > 0`, `dien_tich_mong_muon > 0`, `gia_thue_tr > 0`, `dien_tich_m2 > 0`, `0 < trong_so_w < 1` hay bỏ bớt.
  - Q4: thêm cột `mat_bang.ten_mat_bang` (ERD chưa có) hay không.
  - Q5: thêm bảng tùy chọn `so_sanh_cap` (lưu ma trận so sánh cặp AHP để tính lại CR) hay không; lưu ý đây là thêm bảng ngoài ERD 10 bảng nên cần user đồng ý rõ.
  - Q6: thư viện kết nối PostgreSQL từ Python (ví dụ psycopg, SQLAlchemy + psycopg).
Ghi mỗi câu trả lời vào Decisions log của `store-location-STATE.md` (ngày, plan 01, câu hỏi, lựa chọn). Không tự quyết hộ user.
  </action>
  <verify>Đọc lại `store-location-STATE.md`, đếm các dòng Decisions log có plan = 01 và nhắc tới Q1–Q6.</verify>
  <acceptance_criteria>
    - Decisions log có đủ 6 dòng trả lời cho Q1–Q6
    - Mỗi dòng ghi rõ lựa chọn của user, không để trống
  </acceptance_criteria>
  <done>6 câu hỏi schema có quyết định ghi trong STATE; resume signal: user trả lời đủ Q1–Q6.</done>
</task>

<task type="checkpoint:decision">
  <name>Task 2: Chốt quy tắc đo C4 (Câu hỏi còn mở số 5 của DESIGN; số 4, 6 và 8 đã chốt 2026-11-25)</name>
  <files>.planning/phases/store-location/store-location-STATE.md</files>
  <read_first>.planning/phases/store-location/store-location-DESIGN.md, db ERD trong store-location-DESIGN.md (cột luot_qua_lai_gio, dien_tich_de_xe_m2, tinh_trang_nha, thoi_han_hd_nam, la_chinh_chu)</read_first>
  <action>
Hỏi user qua AskUserQuestion; mỗi câu ghi riêng vào Decisions log:
  - (Q7 đã chốt 2026-11-25, không hỏi lại) C3 = `khu_vuc.dan_so / dien_tich_km2` theo phường, chia ngưỡng 1–5; không đếm chung cư để C3 không trùng C6.
  - Q8: C4 (lưu lượng) dùng số thô `luot_qua_lai_gio` hay quy đổi điểm 1–5; C7 (chỗ để xe) và C8 (pháp lý) quy đổi từ cột thô thành điểm 1–5 (ngưỡng do agent đề xuất ở Task 3, nhóm duyệt).
  - (Q9 đã chốt 2026-11-25, không hỏi lại) C6 = số tiện ích (mọi `loai_ti`) có `khoang_cach_di_bo_m ≤ 500`, tiêu chí lợi ích, cùng cách đếm với C5.
  - (Q10 đã chốt 2026-11-25, không hỏi lại) bỏ CSV giả lập cũ `data/locations_synthetic.csv`; sinh dữ liệu giả lập thẳng vào PostgreSQL theo ERD ngay sau khi dựng DB và bộ nạp (plan `store-location-02`; dữ liệu thật thu sau ở phase `real-data`), đánh dấu SYNTHETIC.
Ghi vào STATE; không quyết hộ.
  </action>
  <verify>Đọc lại `store-location-STATE.md`, thấy dòng Decisions log về Q8.</verify>
  <acceptance_criteria>
    - Decisions log có 1 dòng trả lời cho Q8 (Q7, Q9, Q10 đã chốt ngày 2026-11-25)
    - Q8 ghi rõ C4 dùng số thô hay điểm
  </acceptance_criteria>
  <done>Câu hỏi Q8 có quyết định ghi trong STATE; resume signal: user trả lời Q8.</done>
</task>

<task type="auto">
  <name>Task 3: Viết schema, Docker Compose, seed tiêu chí và data dictionary theo các quyết định</name>
  <files>db/schema.sql, db/seed_criteria.sql, db/check_constraints.sql, docker-compose.yml, .env.example, .gitignore, docs/data-dictionary.md</files>
  <read_first>.planning/phases/store-location/store-location-DESIGN.md, .planning/phases/store-location/store-location-STATE.md (quyết định Q1–Q10), .planning/PROJECT.md</read_first>
  <action>
Theo store-location-DESIGN.md phương án C và quyết định Q1–Q10 trong STATE:
  - `db/schema.sql`: 10 bảng đúng ERD người dùng giữ nguyên (tên bảng viết thường: nguoi_dung, bo_uu_tien, tieu_chi, trong_so, khu_vuc, mat_bang, doi_thu, mat_bang_doi_thu, tien_ich, mat_bang_tien_ich), cột và kiểu như ảnh ERD. Enum theo DBML người dùng: `nhom_bien_enum` (THAM_SO_SO_SANH, BIEN_MOI_TRUONG), `kieu_tc_enum` (Loi_ich, Chi_phi), `tinh_trang_nha_enum` (XUONG_CAP_NANG, SUA_CHUA_LON, SON_SUA_CO_BAN, SAN_DUNG, BAN_GIAO_NGAY), `loai_ti_enum` (CHUNG_CU, TRUONG_HOC, VAN_PHONG, KHU_DAN_CU). Khóa kép cho trong_so, mat_bang_doi_thu, mat_bang_tien_ich; FK như ERD; `ma_ky_hieu` UNIQUE; NULL/CHECK/cột thêm theo Q1–Q5.
  - `db/seed_criteria.sql`: 8 dòng C1–C8 (C1, C2 `THAM_SO_SO_SANH` + `Chi_phi`; C3, C4, C6, C7, C8 `Loi_ich`; C5 `Chi_phi`; C3–C8 `BIEN_MOI_TRUONG`).
  - `docker-compose.yml`: dịch vụ `db`, image `postgres:16-alpine`, `POSTGRES_DB=store_dss`, `POSTGRES_USER=dss`, mật khẩu và cổng đọc từ `.env`, gắn `db/schema.sql` rồi `db/seed_criteria.sql` vào `/docker-entrypoint-initdb.d` (đặt tên file có tiền tố số để đúng thứ tự), volume dữ liệu, healthcheck `pg_isready`.
  - `.env.example` (POSTGRES_PASSWORD, POSTGRES_PORT) và thêm `.env` vào `.gitignore`.
  - `db/check_constraints.sql`: script thử (trong giao dịch có rollback) chèn giá thuê ≤ 0 và kỳ vọng lỗi CHECK, nếu Q3 chọn áp dụng CHECK.
  - `docs/data-dictionary.md`: bảng 8 tiêu chí (mã, tên, đơn vị, kiểu, bảng/cột nguồn, quy tắc đo, rubric 1–5 cho tiêu chí quy đổi). C3 = mật độ dân số phường (người/km²), chia ngưỡng 1–5 (ngưỡng ban đầu lấy từ slide 9 của báo cáo: dưới 15.000; 15.000–25.000; 25.000–35.000; 35.000–45.000; trên 45.000). C6 = COUNT tiện ích (mọi `loai_ti`) có `khoang_cach_di_bo_m ≤ 500`, số thô, chiều lợi ích. C4, C7, C8 theo Q8 và đề xuất ngưỡng. Ngưỡng rubric ghi nhãn `[đề xuất — nhóm duyệt]`. Ghi rõ C1, C2 là độ lệch tính ở `decision-engine`, không có cột lưu. Thêm mục "Chạy CSDL" trong cùng file: các lệnh `cp .env.example .env`, `docker compose up -d`, kiểm tra healthy, mở psql, `docker compose down` (và `down -v` để xóa dữ liệu) — đây là phần "tài liệu hóa lệnh khởi động" mà DESIGN yêu cầu cho plan này.
  </action>
  <verify>
`docker compose up -d` rồi chờ healthy; `docker compose exec -T db psql -U dss -d store_dss -tAc "select count(*) from information_schema.tables where table_schema='public'"` in ra 10 (hoặc 11 nếu Q5 thêm bảng); `docker compose exec -T db psql -U dss -d store_dss -tAc "select ma_ky_hieu, kieu_tc from tieu_chi order by ma_ky_hieu"`; nếu có CHECK, chạy `db/check_constraints.sql` và thấy lỗi CHECK.
  </verify>
  <acceptance_criteria>
    - Truy vấn đếm bảng ra 10 (hoặc 11 nếu Q5 thêm `so_sanh_cap`)
    - `select count(*) from tieu_chi` ra 8; C1, C2, C5 là `Chi_phi`, C3, C4, C6, C7, C8 là `Loi_ich`
    - `grep -c "docker-entrypoint-initdb.d" docker-compose.yml` lớn hơn 0
    - `.env` có trong `.gitignore`; `.env.example` không chứa mật khẩu thật
    - `docs/data-dictionary.md` có đủ 8 dòng C1–C8, mỗi dòng nêu bảng/cột nguồn
    - `grep -c "docker compose up -d" docs/data-dictionary.md` lớn hơn 0 (mục "Chạy CSDL")
  </acceptance_criteria>
  <done>PostgreSQL khởi động bằng một lệnh, đủ bảng và 8 tiêu chí; tài liệu quy tắc đo đủ C1–C8; BLK-03 có kết quả (Docker chạy được hoặc ghi lý do).</done>
</task>
</tasks>

<verification>
- [ ] `docker compose up -d` chạy thành công và `db` ở trạng thái healthy
- [ ] Số bảng và 8 tiêu chí đúng như kiểm ở Task 3
- [ ] Decisions log có đủ Q1–Q6, Q8 (Q7, Q9, Q10 đã chốt 2026-11-25)
- [ ] Không có secret trong git (`.env` bị ignore)
</verification>

<success_criteria>
- Tất cả task đã hoàn thành
- Verification pass
- REQ-DATA-01 (phần schema và khởi động) và REQ-CRITERIA-01 (8 tiêu chí, quy tắc đo) có bằng chứng
</success_criteria>

<output>
Sau khi hoàn thành, tạo `.planning/phases/store-location/store-location-01-SUMMARY.md`
</output>
