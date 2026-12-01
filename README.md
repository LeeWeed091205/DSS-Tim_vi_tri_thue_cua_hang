# Demo hỗ trợ chọn mặt bằng cửa hàng tiện lợi (AHP + TOPSIS)

Bài tập học phần "Hệ trợ giúp quyết định" (ĐHBK Hà Nội). Ứng dụng giúp chọn mặt bằng thuê cho một cửa hàng tiện lợi ở quận Cầu Giấy: người dùng nhập **giá thuê mong muốn P\*** và **diện tích mong muốn A\***, chỉnh **ma trận so sánh cặp AHP** của 8 tiêu chí, rồi xem **thứ hạng TOPSIS**, **giải thích** từng mặt bằng và **phân tích độ nhạy**.

> **Dữ liệu trong bản demo là dữ liệu giả lập** (tên và nguồn có tiền tố `SYNTHETIC:`), ma trận AHP mặc định là **mô phỏng nội bộ** (chưa có khảo sát). Kết quả chỉ chứng minh luồng tính đúng, không nói gì về địa điểm thật. Dữ liệu thật nạp ở phase `real-data`.

## Yêu cầu

- Python (đã chạy trên Python 3.13) và `pip`.
- Docker Desktop (chạy PostgreSQL 16).

## Bước 0 — làm khi còn mạng (để demo chạy được khi không có mạng)

```bash
docker compose pull                  # kéo image PostgreSQL về máy
pip install -r requirements.txt      # cài thư viện Python
```

## Chạy demo — đúng thứ tự

1. **Tạo file cấu hình** (file `.env` không được đưa lên git):
   - Windows PowerShell: `Copy-Item .env.example .env`; Linux/macOS: `cp .env.example .env`
   - Mở `.env`, đặt `POSTGRES_PASSWORD=<mật khẩu tự chọn>`. Máy đã có PostgreSQL khác ở cổng 5432 thì đặt thêm `POSTGRES_PORT=5433`.
2. **Khởi động CSDL** và chờ trạng thái `healthy`:
   ```bash
   docker compose up -d
   docker compose ps
   ```
   Lần đầu Docker tự tạo các bảng (`db/schema.sql`) và 8 tiêu chí (`db/seed_criteria.sql`).
3. **Nạp dữ liệu giả lập** (chọn một trong hai):
   ```bash
   python -m src.synthetic_data load                       # sinh lại 16 mặt bằng giả lập
   ```
   hoặc nạp từ file SQL `db/seed_demo.sql` (toàn lệnh `INSERT`: 5 khu vực, 16 mặt bằng, 61 đối thủ, 72 tiện ích và 1 bộ ưu tiên mẫu có trọng số AHP). Chạy **một lần** trên CSDL mới dựng:
   - **DBeaver**: mở file trong SQL Editor, bấm *Execute SQL Script* (Alt+X).
   - **Dòng lệnh** (chạy được cả PowerShell, CMD, Git Bash):
     ```bash
     docker compose cp db/seed_demo.sql db:/tmp/seed_demo.sql
     docker compose exec db psql -U dss -d store_dss -v ON_ERROR_STOP=1 -f /tmp/seed_demo.sql
     ```
   Chạy lần hai sẽ báo lỗi trùng khóa và không đổi gì. Đừng dùng cả hai cách nạp cùng lúc.
4. **Chạy ứng dụng**:
   ```bash
   streamlit run app.py
   ```
   Mở http://localhost:8501.

Kiểm nhanh bằng dòng lệnh (không cần giao diện): `python -m src.run_ranking --ma-bo 1` in bảng thứ hạng 16 mặt bằng (tự tạo bộ ưu tiên mẫu nếu chưa có).

## Dùng ứng dụng

- **Danh sách bộ** (trang chủ): mỗi bộ ưu tiên là một thẻ. Bấm **Thêm bộ** để tạo bộ mới (Tên bộ, P\*, A\*); bấm một thẻ để vào màn thông tin của bộ.
- **Dữ liệu**: bảng mặt bằng dùng chung cho mọi bộ.
- Trong màn thông tin của bộ có 4 tab:
  - **Nhu cầu**: nhập P\*, A\* (có số điền sẵn 25 triệu/tháng và 120 m², sửa được), xem độ lệch từng mặt bằng, bấm **Lưu nhu cầu** để lưu cho bộ.
  - **AHP**: sửa trực tiếp ô trên bảng ma trận 8×8 (ô đối xứng tự lấy nghịch đảo). Sửa sai (ô trống, ≤ 0, hoặc CR > 0,10) thì app báo nguyên nhân và trả bảng về giá trị hợp lệ trước đó. Bấm **Lưu** để lưu trọng số và ma trận cho bộ.
  - **Kết quả**: bấm **Chạy xếp hạng** để xem bảng thứ hạng (điểm C\* của TOPSIS), hai biểu đồ và giải thích từng mặt bằng.
  - **Độ nhạy**: chọn mức thay đổi P\*, A\* (mặc định 20%, là **mức thực nghiệm**) và các kịch bản; nút "Xem thông tin các kịch bản" giải thích từng kịch bản. Kịch bản trọng số là **what-if, không phải kết quả AHP**.

## Chạy test

```bash
pytest -q
```

Cần Docker đang chạy. Bộ test có kiểm tra xóa dữ liệu giả lập, nên **sau khi chạy test hãy nạp lại** bằng `python -m src.synthetic_data load`.

## Chạy khi không có mạng

Sau khi đã làm Bước 0 một lần (kéo image, cài thư viện), mọi bước trên chạy hoàn toàn cục bộ, không cần internet. Docker Desktop vẫn phải được bật. Đã kiểm gián tiếp: trình duyệt chỉ gọi `localhost`, và Docker dựng được bằng image có sẵn với `docker compose up -d --pull never`. Nên chạy thử một lần thật trên máy demo khi tắt mạng.

## Demo dự phòng

Nếu máy trình chiếu không dựng được Docker, dùng ảnh chụp các bước chính trong `docs/demo-backup/` (đánh số theo thứ tự trình bày).

## Kết nối bằng DBeaver (tùy chọn)

Host `localhost`, cổng theo `POSTGRES_PORT` trong `.env` (5432 nếu không đặt), database `store_dss` (chữ thường), user `dss`, mật khẩu là `POSTGRES_PASSWORD` trong `.env`. PostgreSQL chỉ đọc mật khẩu khi tạo CSDL lần đầu: đổi mật khẩu trong `.env` sau đó không đổi mật khẩu thật trong CSDL.

Dựng lại CSDL từ đầu (**xóa toàn bộ dữ liệu**): `docker compose down -v` rồi `docker compose up -d`.

## Các quy ước cần nêu khi trình bày

- Giá thuê và diện tích được đánh giá theo **độ lệch hai phía** `d = |x − p| / p` so với P\*, A\* (không lọc cứng, không "càng rẻ càng tốt").
- AHP có 8 tiêu chí (C1–C8), RI = 1,41, chỉ chạy xếp hạng khi CR ≤ 0,10. Điểm xếp hạng là **C\*** của TOPSIS, `C* = D⁻ / (D⁺ + D⁻)` trong [0, 1], so sánh tương đối giữa các mặt bằng trong cùng lần chạy.
- Rubric đổi điểm 1–5 của C3, C4, C7 và mốc từng thành phần C8 theo slide 9 của báo cáo; cách trung bình thành phần C8 và điểm chính chủ là quy ước của nhóm. Với tập dữ liệu khảo sát chỉ có loại hợp đồng, C8 được đơn giản hóa thành điểm thời hạn hợp đồng (xem `docs/data-dictionary.md`).
- `luot_qua_lai_gio` (C4) bắt buộc phải có ở mọi mặt bằng.
- Phân tích độ nhạy kiểm tra xem hạng 1 có bền khi ma trận AHP và P\*, A\* lệch nhẹ không; nó bổ sung cho AHP, không thay thế.
- Kiểm chứng: thứ hạng khớp tính lại độc lập bằng Decimal, sai số cỡ 1e-16 (`docs/validation.md`).

## Cấu trúc thư mục của demo

```
app.py                 điểm vào Streamlit (menu thanh bên)
views/                 các trang: danh_sach_bo, du_lieu, chi_tiet_bo
src/                   scoring, topsis, ahp, ahp_input, criteria_query, run_ranking, explanations,
                       sensitivity, bo_store, weights_store, data_loader, synthetic_data, db, ui
db/                    schema.sql, seed_criteria.sql, seed_demo.sql, check_constraints.sql
data/                  ahp/default_matrix.csv, collected/*.csv (mẫu nạp dữ liệu thật)
docs/                  data-dictionary, data-quality, ahp-survey, validation, demo-backup, ảnh
tests/                 pytest (độ lệch, AHP, TOPSIS, CSDL, giao diện)
docker-compose.yml     PostgreSQL 16 (cổng theo POSTGRES_PORT)
.planning/             kế hoạch, trạng thái và kiểm chứng của từng phase (plan, SUMMARY, VERIFICATION)
```
