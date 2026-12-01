# Requirements — Phase `store-location`

**Mục tiêu:** `Dựng CSDL PostgreSQL (Docker) theo ERD 10 bảng, định nghĩa bộ 8 tiêu chí, bộ nạp CSV có validate và dữ liệu giả lập đúng ERD để `decision-engine` và `demo-app` phát triển trước; dữ liệu thật thuộc phase `real-data`.`
**Phụ thuộc:** `—`

> Phase này được tách ra từ phase `store-location` ban đầu (9 REQ) ngày 2026-11-24. Các REQ về độ lệch, AHP, TOPSIS đã chuyển sang `decision-engine`; UI, giải thích, độ nhạy, demo offline đã chuyển sang `demo-app`; thu thập và khóa dữ liệu thật đã chuyển sang `real-data` (REQ-DATA-02).

## Requirements (Yêu cầu)

| ID | Kind | Capability | Requirement | Acceptance (tiêu chí đạt) | Priority |
|----|------|-----------|-------------|------------|----------|
| `REQ-DATA-01` | `add` | `location-data` | `Quản lý bộ dữ liệu các phương án mặt bằng trong CSDL PostgreSQL chạy bằng Docker, theo ERD 10 bảng đã chốt.` | `Một lệnh docker compose khởi động PostgreSQL và tạo đủ 10 bảng từ schema.sql; bộ nạp CSV báo rõ theo từng dòng dữ liệu thiếu, sai kiểu hoặc ngoài thang (giá ≤ 0, diện tích ≤ 0); sinh được dữ liệu giả lập đúng ERD (cột thô), nạp vào CSDL, đánh dấu nguon_url bắt đầu bằng SYNTHETIC: và gỡ được; giá thuê và diện tích gốc được giữ nguyên trong CSDL. Dữ liệu thật 10–20 mặt bằng nạp ở phase real-data (REQ-DATA-02).` | P0 |
| `REQ-CRITERIA-01` | `add` | `evaluation-criteria` | `Định nghĩa bộ 8 tiêu chí đánh giá phù hợp với siêu thị tiện lợi, trong đó giá thuê và diện tích đo bằng độ lệch so với nhu cầu, và ghi rõ cách lấy từng tiêu chí từ các bảng/cột của CSDL.` | `Có đúng 8 tiêu chí (C1–C8) trong bảng TIEU_CHI; mỗi tiêu chí ghi tên, đơn vị, kiểu lợi ích/chi phí và quy tắc đo từ bảng/cột cụ thể; C1, C2 (độ lệch) và C5 là chi phí, C3, C4, C6, C7, C8 là lợi ích (C3 = mật độ dân số phường, C6 = số tiện ích trong 500 m); tiêu chí quy đổi từ dữ liệu thô có rubric 1–5 hoặc quy tắc tính viết ra rõ; không hai tiêu chí nào trùng ý nghĩa.` | P0 |

**Kind** — `add`: phase greenfield bổ sung hành vi chưa tồn tại trong capability index.

## Delta chi tiết

Không có. Đây là phase greenfield; mọi requirement hiện tại đều `Kind = add`.

## Gợi ý chia plan (Suggested plan slices)

| Gợi ý plan | Bao phủ | Wave | Ghi chú |
|-----------|--------|------|-------|
| `store-location-01` | `REQ-DATA-01`, `REQ-CRITERIA-01` | 1 | Chốt Câu hỏi còn mở trong DESIGN (checkpoint:decision); viết `schema.sql`, `docker-compose.yml`, seed TIEU_CHI (C1–C8), rubric và quy tắc nguồn trước khi thu thập |
| `store-location-02` | `REQ-DATA-01` | 2 | Bộ nạp CSV + validate theo dòng, và sinh dữ liệu giả lập vào PostgreSQL theo ERD ngay sau khi dựng DB (đánh dấu SYNTHETIC, có lệnh gỡ, bỏ CSV giả lập cũ sau khi user xác nhận); `depends_on: ["store-location-01"]` |
## Phase must-haves (khởi tạo)

    truths: []
    preserved: []
    artifacts: []
    key_links: []

`preserved` = hợp của mọi Regression guard; phase greenfield hiện chưa có hành vi cũ cần bảo toàn.
