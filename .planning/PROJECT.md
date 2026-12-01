# Project

## Identity (Định danh)

| Field | Value |
|-------|-------|
| **Tên** | `DSS lựa chọn địa điểm cửa hàng` |
| **Mô tả 1 dòng** | `Ứng dụng hỗ trợ đánh giá và xếp hạng các mặt bằng phù hợp để mở siêu thị tiện lợi bằng AHP–TOPSIS.` |
| **Người dùng chính** | `Chủ cửa hàng hoặc nhóm học tập mô phỏng người ra quyết định` |
| **Repo / root** | `C:\Users\ADMIN\OneDrive\Desktop\CodeC\GIA HUY\Hệ trợ giúp quyết định` |

## Goal (Mục tiêu)

**Outcome (trạng thái hoàn thành):** `Một demo Streamlit chạy cục bộ, cho phép nhập/xem 10–20 địa điểm mặt bằng trong một khu vực, so sánh với nhu cầu (giá thuê và diện tích mong muốn), xác định trọng số 8 tiêu chí bằng AHP, xếp hạng bằng TOPSIS, hiển thị điểm mạnh/yếu và giải thích địa điểm được đề xuất.`

**Non-goals (không làm):**

- `Không crawl dữ liệu quy mô lớn hoặc phụ thuộc vào API trực tuyến khi demo.`
- `Không dự báo doanh thu/lợi nhuận như một mô hình kinh doanh hoàn chỉnh.`
- `Không biến hệ thống thành nền tảng đăng tin hoặc quản lý bất động sản.`
- `Không tự động quyết định thay người dùng; hệ thống chỉ hỗ trợ phân tích và đề xuất.`

## Stack

| Layer | Lựa chọn | Ghi chú |
|-------|--------|-------|
| Runtime / ngôn ngữ | `Python` | Chạy cục bộ |
| App framework | `Streamlit` | Demo giao diện và luồng DSS |
| UI | `Streamlit components` | Ưu tiên hoàn thành chức năng lõi |
| Data | `PostgreSQL (Docker) + Pandas` | ERD 10 bảng; dữ liệu mặt bằng tự thu thập; `schema.sql`, `seed.sql`, `docker-compose.yml` |
| Auth | `Không có` | Phạm vi bài tập |
| Tests | `pytest` + kiểm tra thủ công giao diện | Kiểm tra công thức và kịch bản demo |
| Deploy | `Local demo + Docker Compose` | PostgreSQL chạy bằng Docker, không cần internet sau khi kéo image; không yêu cầu production |

**Constraints (ràng buộc):**

- `Nhóm 4 người, thời gian dự kiến 7 tuần.`
- `Dữ liệu phải tự tìm kiếm/thu thập; mỗi bản ghi cần có nguồn hoặc ghi chú cách đánh giá.`
- `Phạm vi ban đầu: 10–20 địa điểm trong một khu vực cụ thể; 8 tiêu chí, trong đó giá thuê và diện tích đo bằng độ lệch so với 2 tham số nhu cầu (không lọc cứng).`
- `Phần lõi phải chạy được trước khi làm bản đồ, xuất file hoặc tính năng mở rộng.`
- `Ưu tiên chất lượng, khả năng truy vết dữ liệu và độ đúng của AHP–TOPSIS; giao diện chỉ cần rõ ràng, ổn định và đủ cho demo.`
- `Case study dự kiến ở khu vực Cầu Giấy, Hà Nội; nhóm phải xác minh ranh giới khảo sát và nguồn dữ liệu trước khi khóa dataset.`
- `Hiện chưa có yêu cầu riêng bổ sung từ giảng viên.`
- `Demo phải có dữ liệu offline dự phòng.`

## Architecture Snapshot (Sơ đồ kiến trúc)

    app.py
    docker-compose.yml
    db/
      schema.sql
      seed.sql
    data/
      locations_synthetic.csv
    src/
      data_loader.py
      ahp.py
      topsis.py
      scoring.py
      explanations.py
    tests/
      test_ahp.py
      test_topsis.py
      test_scoring.py
    docs/
      data-dictionary.md
      methodology.md

**Key decisions (quyết định quan trọng):**

- `2026-10-22` **Mô hình quyết định** — dự kiến dùng `AHP` để xác định trọng số và `TOPSIS` để xếp hạng; sẽ khóa HOW trong DESIGN nếu bước explore xác nhận có nhiều phương án triển khai đáng kể.
- `2026-10-22` **Ứng dụng demo** — dự kiến dùng `Python + Streamlit + Pandas + NumPy + Plotly` để tập trung vào mô hình DSS thay vì xây frontend/backend riêng.
- `2026-11-24` **Giá thuê và diện tích** — chọn `tham số nhu cầu + phép so sánh hai ngôi hai phía cho ra độ lệch, đưa vào TOPSIS như tiêu chí chi phí, không lọc cứng`, vì người dùng chọn theo nhu cầu chứ không theo "càng lớn/càng rẻ càng tốt" (phản biện của giảng viên). Chi tiết: `phases/decision-engine/decision-engine-DESIGN.md`.
- `2026-11-24` **Chia phase** — tách thành 3 phase: `store-location` (CSDL + dữ liệu + tiêu chí), `decision-engine` (độ lệch, AHP, TOPSIS), `demo-app` (Streamlit, giải thích, độ nhạy, demo offline).
- `2026-11-24` **CSDL** — giữ nguyên ERD 10 bảng; dùng `PostgreSQL chạy bằng Docker Compose` thay CSV; offline = không cần internet khi demo, có dump và ảnh/video dự phòng. Chi tiết: `phases/store-location/store-location-DESIGN.md`.
- `2026-11-26` **CSDL (đã ship, phase store-location)** — chọn `PostgreSQL chạy bằng Docker Compose, ERD 10 bảng cộng bảng so_sanh_cap (lưu ma trận AHP, user chọn phương án C), giá thuê và diện tích gốc ở mat_bang, độ lệch tính khi truy vấn`, vì cần dữ liệu có cấu trúc, tái lập bằng một lệnh và truy vết nguồn; nguon_url/ngay_thu_thap cho phép NULL ở CSDL nhưng bộ nạp bắt buộc; psycopg 3 làm driver Python; C3 = mật độ dân số phường, C6 = số tiện ích trong 500 m (lợi ích), C4/C7/C8 quy đổi điểm 1–5 theo rubric (ngưỡng là đề xuất, nhóm duyệt). Chi tiết: `phases/store-location/store-location-DESIGN.md`.
- `2026-11-30` **Độ lệch và xếp hạng (decision-engine, đã verify)** — chọn độ lệch hai phía `d = |x − p| / p` cho cả giá thuê và diện tích (user báo giảng viên đã xác nhận, chưa có văn bản); A⁺/A⁻ theo min/max từng cột sau chuẩn hóa và nhân trọng số; P* = 25, A* = 120 chỉ là giá trị điền sẵn trên form, người dùng nhập đè; rubric C3, C4, C7 và mốc từng thành phần C8 theo bảng slide 9 của báo cáo, cách trung bình ba thành phần C8 (chính chủ 5/2) là quy ước của nhóm; ma trận AHP mặc định là mô phỏng nội bộ (CR = 0,0123), chờ nhóm duyệt hoặc thay bằng khảo sát. Chi tiết: `phases/decision-engine/decision-engine-DESIGN.md`, `docs/validation.md`.
- `2026-11-25` **Dữ liệu** — phát triển logic và giao diện trên dữ liệu giả lập (tiền tố `SYNTHETIC:`) trong các bảng của ERD; dữ liệu thật chỉ nạp lúc cuối cùng ở phase `real-data` (thứ tự 4, phụ thuộc `demo-app`).

## External Services (Dịch vụ ngoài)

- `Không bắt buộc` — dữ liệu bản đồ/tin rao được thu thập trước và lưu cục bộ; nếu dùng Google Maps/OpenStreetMap trong quá trình nghiên cứu thì không được để demo phụ thuộc vào dịch vụ đó.

## App Runtime (Chạy app để verify)

| Field | Value |
|-------|-------|
| **app_url** | `http://localhost:8501` |
| **fe_dev_server_cmd** | `streamlit run app.py` |
| **be_dev_server_cmd** | `docker compose up -d` (PostgreSQL) |
| **be_url** | `—` |
| **e2e_test_dir** | `—` |
| **e2e_runner_cmd** | `—` |

**Test accounts (tài khoản test):**

Không áp dụng.

## Quality Bar (Tiêu chuẩn chất lượng)

- `Công thức AHP/TOPSIS được kiểm thử bằng bộ dữ liệu nhỏ có kết quả đối chiếu thủ công.`
- `Phân biệt đúng tiêu chí lợi ích và tiêu chí chi phí.`
- `Dữ liệu có schema rõ ràng, giá trị thiếu/sai được phát hiện thay vì âm thầm tính tiếp.`
- `Demo chạy được với bộ CSV offline và có kịch bản dự phòng.`
- `Không có secret, dữ liệu cá nhân nhạy cảm hoặc thông tin không có nguồn trong git.`

## Planning Links (Liên kết tài liệu planning)

| Tài liệu | Vai trò |
|-----|------|
| `ROADMAP.md` | Phase Index (tóm tắt) — chi tiết ở `phases/{phase}/{phase}-REQUIREMENTS.md` |
| `STATE.md` | Dashboard tổng hợp (tóm tắt) — chi tiết ở `phases/{phase}/{phase}-STATE.md` |
| `phases/{phase}/{phase}-REQUIREMENTS.md` | Requirements + must-haves của phase |
| `phases/{phase}/{phase}-STATE.md` | Trạng thái + bàn giao chi tiết của phase |
| `phases/{phase}/{phase}-{plan}-PLAN.md` | Plan có thể thực thi |
| `phases/{phase}/{phase}-{plan}-SUMMARY.md` | Kết quả plan |
