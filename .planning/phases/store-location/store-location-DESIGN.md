# Phase `store-location` — Design

**Tạo lúc:** 2026-11-24
**Trigger:** quyết định khó đảo về sau (schema CSDL, hệ quản trị nền) + ≥2 phương án có phạm vi ảnh hưởng khác nhau (data layer của `decision-engine` và `demo-app`, cách chạy offline).
**REQ liên quan:** `REQ-DATA-01`, `REQ-CRITERIA-01`; ảnh hưởng `REQ-OFFLINE-01` (phase `demo-app`)

## Bối cảnh (Context)

Kế hoạch ban đầu (`REQ-DATA-01`, `PROJECT.md`) lưu dữ liệu bằng CSV + Pandas. Nhóm đã vẽ ERD 10 bảng (ảnh dbdiagram.io người dùng gửi ngày 2026-11-24, đồng bộ với Google Doc roadmap) và xác nhận **giữ nguyên ERD đó**. Greenfield: chưa có code, chưa có caller nào của data layer.

## Phương án đã cân nhắc

| Phương án | Cách làm (1 câu) | Phạm vi ảnh hưởng | Rủi ro chính | Chọn? |
|-----------|------------------|--------------|--------------|-------|
| A | Giữ CSV; ERD chỉ để minh họa trong báo cáo. | Data layer đọc CSV bằng Pandas | Thiết kế báo cáo và demo lệch nhau | ❌ |
| B | ERD 10 bảng trên SQLite (một file `.db`). | Data layer qua `sqlite3`; chạy offline một lệnh | Người dùng đã chọn PostgreSQL | ❌ |
| C | ERD 10 bảng trên PostgreSQL, **chạy bằng Docker Compose**; repo có `schema.sql`, `seed.sql`. | Data layer qua driver PostgreSQL; `decision-engine`, `demo-app` đọc dữ liệu qua SQL; `REQ-OFFLINE-01` đổi cách chạy | Cần Docker trên máy demo; lần đầu cần kéo image khi có mạng | ✅ |
| D | ERD 10 bảng trên MySQL. | Như C | Người dùng chọn PostgreSQL | ❌ |

## Quyết định

- Chọn **C**: PostgreSQL chạy bằng Docker, schema đúng 10 bảng của ERD người dùng giữ nguyên.
  - Bảng và cột nền (theo ảnh ERD): `NGUOI_DUNG(ma_nd, ho_ten)`; `BO_UU_TIEN(ma_bo, ma_nd, ten_kich_ban, gia_mong_muon, dien_tich_mong_muon, ty_so_cr, ngay_tao)`; `TIEU_CHI(ma_tc, ma_ky_hieu, ten_tc, nhom_bien, kieu_tc, don_vi)`; `TRONG_SO(ma_bo, ma_tc, trong_so_w)`; `KHU_VUC(ma_kv, ten_phuong, quan_huyen, dan_so, dien_tich_km2)`; `MAT_BANG(ma_mb, ma_kv, dia_chi, vi_do, kinh_do, gia_thue_tr, dien_tich_m2, dien_tich_de_xe_m2, luot_qua_lai_gio, tinh_trang_nha, thoi_han_hd_nam, la_chinh_chu, nguon_url, ngay_thu_thap)`; `DOI_THU`, `MAT_BANG_DOI_THU(ma_mb, ma_dt, khoang_cach_m)`; `TIEN_ICH`, `MAT_BANG_TIEN_ICH(ma_mb, ma_ti, khoang_cach_di_bo_m)`.
  - Biến môi trường lấy qua truy vấn: C5 = đếm `khoang_cach_m ≤ 500` ở `MAT_BANG_DOI_THU`; C6 = đếm tiện ích có `khoang_cach_di_bo_m ≤ 500` ở `MAT_BANG_TIEN_ICH` (mọi `loai_ti`), chiều lợi ích; C3 = `KHU_VUC.dan_so / dien_tich_km2` theo phường (chốt 2026-11-25); C4, C7, C8 đọc thẳng cột của `MAT_BANG` rồi quy đổi theo rubric.
  - Giá thuê và diện tích giữ **giá trị gốc** ở `MAT_BANG`; độ lệch tính khi truy vấn (xem `decision-engine-DESIGN.md`).
  - Hệ quả cho plan:
    - `store-location-01`: `schema.sql` + `docker-compose.yml`, tài liệu hóa lệnh khởi động.
    - `store-location-02`: bộ nạp CSV + validate theo dòng; sinh dữ liệu giả lập vào PostgreSQL (đánh dấu SYNTHETIC) ngay sau khi dựng DB.
    - Phase `real-data`: thu thập dữ liệu thật (pilot 5, rồi 10–20 mặt bằng), nạp vào PostgreSQL, khóa dataset (không còn nằm trong phase này).
    - `demo-app-04`: README ghi cách cài Docker, kéo image trước, dump dự phòng; cập nhật `REQ-OFFLINE-01`.
  - Đảo được không: **khó** sau khi dữ liệu thật đã nạp và code truy vấn viết trên PostgreSQL.

## Không làm (Non-goals)

- Không dùng CSV làm nguồn chính (CSV chỉ là định dạng nhập/xuất tạm).
- Không thêm bảng ngoài ERD khi chưa có yêu cầu mới. [Cập nhật 2026-11-26] Ngoại lệ đã được user duyệt: bảng `so_sanh_cap` (bảng thứ 11, lưu ma trận so sánh cặp AHP); cột `mat_bang.ten_mat_bang`. Các quyết định Q1–Q8 của `store-location-01` ghi ở `store-location-STATE.md`: `nguon_url`/`ngay_thu_thap` cho phép NULL ở CSDL (bộ nạp bắt buộc), `ty_so_cr` cho phép NULL, áp dụng đủ CHECK, driver psycopg 3, C4/C7/C8 quy đổi điểm 1–5.

## Câu hỏi còn mở (mỗi mục thành task `checkpoint:decision` ở `store-location-01`)

- `MAT_BANG.nguon_url` và `ngay_thu_thap` trong ERD hiện cho phép NULL, trong khi `REQ-DATA-01` yêu cầu mỗi bản ghi có nguồn: đặt `NOT NULL` hay kiểm ở bước nạp dữ liệu?
- `BO_UU_TIEN.ty_so_cr` hiện `NOT NULL`: kịch bản mới tạo chưa có CR thì lưu gì (cho phép NULL hay nhập sau khi tính AHP)?
- Ràng buộc `CHECK`: `gia_mong_muon > 0`, `dien_tich_mong_muon > 0`, `gia_thue_tr > 0`, `dien_tich_m2 > 0`, `0 < trong_so_w < 1`. ERD hiện chưa thể hiện.
- [Đã chốt 2026-11-25] C3 dùng `KHU_VUC.dan_so / dien_tich_km2` (mật độ theo phường, chia ngưỡng 1–5); không đếm chung cư để C3 không trùng C6. Hệ quả: mặt bằng cùng phường có cùng giá trị C3.
- C4 (lưu lượng): dùng số thô `luot_qua_lai_gio` hay quy đổi điểm 1–5? C7, C8: rubric quy đổi từ cột thô sang điểm 1–5.
- [Đã chốt 2026-11-25] C6 = số tiện ích (mọi `loai_ti`: trường, văn phòng, khu dân cư, chung cư) có `khoang_cach_di_bo_m ≤ 500`, tiêu chí lợi ích, thống nhất cách đếm với C5; không dùng khoảng cách nhỏ nhất. Hệ quả: 5 tiêu chí lợi ích (C3, C4, C6, C7, C8) và 3 chi phí (C1, C2, C5); ngưỡng 500 m cắt cứng và đếm không phân biệt quy mô.
- ERD chưa có tên mặt bằng (`ten_mat_bang`); `data/locations_synthetic.csv` có cột `name`. Có thêm cột không?
- [Đã chốt 2026-11-25] Bỏ CSV giả lập cũ `data/locations_synthetic.csv` (cột điểm 1–5 không khớp ERD); sinh dữ liệu giả lập thẳng vào PostgreSQL theo ERD ngay sau khi dựng DB và bộ nạp (plan `store-location-02`), vì chưa có dữ liệu thật; đánh dấu `nguon_url` bắt đầu bằng `SYNTHETIC:`.
- Có lưu ma trận so sánh cặp AHP vào CSDL (bảng `SO_SANH_CAP`) để tính lại CR không? [liên quan `BLK-02`]
- Driver/thư viện kết nối PostgreSQL từ Python (ví dụ `psycopg`, `SQLAlchemy`): chốt ở `store-location-01`.
