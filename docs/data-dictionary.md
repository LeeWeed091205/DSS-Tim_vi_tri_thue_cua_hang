# Từ điển dữ liệu — DSS chọn địa điểm cửa hàng

Nguồn quyết định: `.planning/phases/store-location/store-location-STATE.md` (Q1–Q8, 2026-11-26).
Schema: `db/schema.sql` (10 bảng ERD + `so_sanh_cap`). Seed tiêu chí: `db/seed_criteria.sql`.

## 8 tiêu chí

| Mã | Tên | Đơn vị | Kiểu | Bảng/cột nguồn | Quy tắc đo |
|----|-----|--------|------|-----------------|------------|
| C1 | Độ lệch giá thuê so với mong muốn | % | Chi phí | `mat_bang.gia_thue_tr`, `bo_uu_tien.gia_mong_muon` | `d = abs(x − P*) / P*`, tính khi truy vấn ở `decision-engine`, **không có cột lưu** |
| C2 | Độ lệch diện tích so với mong muốn | % | Chi phí | `mat_bang.dien_tich_m2`, `bo_uu_tien.dien_tich_mong_muon` | `d = abs(x − A*) / A*`, tính khi truy vấn, **không có cột lưu** |
| C3 | Mật độ dân số phường | điểm 1–5 | Lợi ích | `khu_vuc.dan_so`, `khu_vuc.dien_tich_km2` | `dan_so / dien_tich_km2` (người/km²) rồi chia ngưỡng 1–5; mặt bằng cùng phường cùng giá trị |
| C4 | Lưu lượng người qua lại | điểm 1–5 | Lợi ích | `mat_bang.luot_qua_lai_gio` | Lượt/giờ quy đổi điểm 1–5 (Q8); cột bắt buộc, `NOT NULL` trong CSDL và bộ nạp |
| C5 | Số đối thủ trong 500 m | cửa hàng | Chi phí | `mat_bang_doi_thu.khoang_cach_m` | `COUNT(*)` các dòng có `khoang_cach_m <= 500`; không có dòng nào thì 0 |
| C6 | Số tiện ích trong 500 m | nơi | Lợi ích | `mat_bang_tien_ich.khoang_cach_di_bo_m` | `COUNT(*)` tiện ích (mọi `loai_ti`) có `khoang_cach_di_bo_m <= 500`; số thô, cùng cách đếm với C5 |
| C7 | Chỗ để xe | điểm 1–5 | Lợi ích | `mat_bang.dien_tich_de_xe_m2` | Diện tích để xe quy đổi điểm 1–5 |
| C8 | Tình trạng và pháp lý | điểm 1–5 | Lợi ích | `mat_bang.tinh_trang_nha`, `thoi_han_hd_nam`, `la_chinh_chu` | Kết hợp ba cột thành điểm 1–5 |

5 tiêu chí lợi ích (C3, C4, C6, C7, C8), 3 tiêu chí chi phí (C1, C2, C5).

## Rubric quy đổi điểm 1–5

Tất cả ngưỡng dưới đây là `[đề xuất — nhóm duyệt]`, trừ C3 lấy từ slide 9 của báo cáo.

**C3 — mật độ dân số (người/km²)**

| Điểm | Khoảng |
|------|--------|
| 1 | dưới 15.000 |
| 2 | 15.000 – dưới 25.000 |
| 3 | 25.000 – dưới 35.000 |
| 4 | 35.000 – dưới 45.000 |
| 5 | từ 45.000 trở lên |

**C4 — lưu lượng (lượt/giờ)** (slide 9 của báo cáo)

| Điểm | Khoảng |
|------|--------|
| 1 | dưới 200 |
| 2 | 200 – dưới 500 |
| 3 | 500 – dưới 1.000 |
| 4 | 1.000 – dưới 2.000 |
| 5 | từ 2.000 trở lên |

**C7 — diện tích để xe (m², vỉa hè/sân)** (slide 9 của báo cáo)

| Điểm | Khoảng |
|------|--------|
| 1 | dưới 6 (0 hoặc thiếu cũng là 1) |
| 2 | 6 – dưới 10 |
| 3 | 10 – dưới 16 |
| 4 | 16 – dưới 24 |
| 5 | từ 24 trở lên |

Quy ước biên cho mọi bảng: giá trị đúng bằng mốc thì lên mức cao hơn (báo cáo ghi khoảng chung mốc, ví dụ "200–500" và "500–1.000").

**C8 — tình trạng và pháp lý** (mốc từng thành phần theo slide 9; cách trung bình ba thành phần và điểm chính chủ là quy ước của nhóm, báo cáo không nêu)

Điểm = làm tròn trung bình của ba thành phần, mỗi thành phần 1–5:

| Thành phần | 1 | 2 | 3 | 4 | 5 |
|-----------|---|---|---|---|---|
| `tinh_trang_nha` | `XUONG_CAP_NANG` | `SUA_CHUA_LON` | `SON_SUA_CO_BAN` | `SAN_DUNG` | `BAN_GIAO_NGAY` |
| `thoi_han_hd_nam` | dưới 1 | 1 – dưới 2 | 2 – dưới 3 | 3 – dưới 5 | từ 5 |
| `la_chinh_chu` | — | `FALSE` (thuê lại) | — | — | `TRUE` (chính chủ) |

Giá trị thiếu của một thành phần thì bỏ thành phần đó khỏi trung bình; thiếu cả ba thì báo lỗi dữ liệu, không âm thầm tính tiếp.

**Đơn giản hóa cho tập dữ liệu khảo sát hiện có** (file `du_lieu_mat_bang_sieu_thi_mini_ha_noi.csv`, chỉ có loại hợp đồng, không có tình trạng nhà dạng 5 mức và không có chính chủ): để trống `tinh_trang_nha` và `la_chinh_chu`, C8 chỉ còn điểm thời hạn hợp đồng. Chữ trong `loai_hop_dong` đổi thành số năm: "Dài hạn (5 năm)" → 5; "Dài hạn (3-5 năm)", "Dài hạn (3 năm)", "Dài hạn (>= 3 năm)" → 3 (lấy cận dưới, thận trọng). Kết quả C8 chỉ nhận 4 hoặc 5 điểm, nên C8 gần như không phân biệt được mặt bằng. Không đổi code, vì `score_c8` đã bỏ qua thành phần thiếu.

## Quy ước dữ liệu

- `mat_bang.nguon_url` và `ngay_thu_thap` cho phép NULL ở CSDL (Q1) nhưng bộ nạp bắt buộc có cả hai. Dữ liệu giả lập điền `nguon_url = 'SYNTHETIC:...'`.
- `bo_uu_tien.ty_so_cr` NULL nghĩa là chưa tính AHP (Q2).
- `so_sanh_cap` lưu nửa trên đường chéo của ma trận AHP (`ma_tc_i < ma_tc_j`), giá trị theo thang Saaty (Q5).
- Giá thuê tính bằng triệu đồng/tháng, diện tích bằng m², khoảng cách bằng mét, ngày dạng `YYYY-MM-DD`.

## Chạy CSDL

Yêu cầu: Docker Desktop (hoặc Docker Engine + Compose v2) đang chạy.

```bash
cp .env.example .env              # rồi mở .env và đặt POSTGRES_PASSWORD (không commit .env)
docker compose up -d              # khởi động PostgreSQL, tự nạp schema và 8 tiêu chí lần đầu
docker compose ps                 # chờ trạng thái healthy
docker compose exec db psql -U dss -d store_dss    # mở psql
docker compose down               # dừng (giữ dữ liệu)
docker compose down -v            # dừng và XÓA dữ liệu (lần khởi động sau nạp lại schema)
```

Kiểm tra nhanh:

```bash
docker compose exec -T db psql -U dss -d store_dss -tAc "select count(*) from information_schema.tables where table_schema='public'"   # 11
docker compose exec -T db psql -U dss -d store_dss -tAc "select ma_ky_hieu, kieu_tc from tieu_chi order by ma_ky_hieu"
docker compose exec -T db psql -U dss -d store_dss < db/check_constraints.sql   # mọi lệnh phải báo lỗi CHECK
```

Schema chỉ được nạp khi volume dữ liệu còn trống; sửa `db/schema.sql` xong phải `docker compose down -v` rồi `up -d`.
