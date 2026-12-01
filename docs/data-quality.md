# Chất lượng dữ liệu

## Dữ liệu giả lập

**Đây KHÔNG phải dữ liệu thật.** Dữ liệu giả lập dùng để phát triển và thử logic (`decision-engine`) và giao diện (`demo-app`) trước khi có dữ liệu thật; dữ liệu thật chỉ nạp ở phase `real-data`.

| Mục | Giá trị |
|-----|---------|
| Nguồn sinh | `src/synthetic_data.py`, hàm `generate_synthetic(n, seed)` |
| Số mặt bằng `n` | 16 |
| Hạt ngẫu nhiên `seed` | 2026 (cùng `n`, `seed` cho cùng dữ liệu) |
| Ngày sinh | 2026-11-26 |
| Số dòng đã nạp | 16 `mat_bang`, 61 `doi_thu`, 72 `tien_ich`, 5 `khu_vuc` |

### Giả định (không phải số liệu thị trường)

- Giá thuê: 8–60 triệu đồng/tháng (phân bố đều).
- Diện tích: 30–200 m² (phân bố đều); chỗ để xe: 0, 3, 8, 15 hoặc 25 m².
- Lưu lượng: 60–1000 lượt/giờ; thời hạn hợp đồng: 0,5–8 năm; chính chủ: xác suất 50%.
- 5 phường giả lập với mật độ dân số 12.000 / 22.000 / 30.000 / 40.000 / 52.000 người/km² (phủ các mức rubric C3).
- Mỗi mặt bằng có ít nhất 1 đối thủ và 1 tiện ích, khoảng cách 40–900 m (nên số đối thủ/tiện ích trong 500 m có thể bằng 0).
- Cột thô theo ERD; điểm 1–5 của C3, C4, C7, C8 được quy đổi khi truy vấn (xem `docs/data-dictionary.md`).

Thống kê trong CSDL sau khi nạp (không phản ánh thị trường thật):

| Cột | Nhỏ nhất | Trung vị | Lớn nhất |
|-----|----------|----------|----------|
| `gia_thue_tr` (triệu đồng/tháng) | 9,30 | 26,6 | 58,80 |
| `dien_tich_m2` (m²) | 35 | 125 | 184 |

### Cách nhận biết

- `mat_bang.nguon_url` bắt đầu bằng `SYNTHETIC:`.
- Phường, quận, đối thủ (`doi_thu.ten_chuoi`) và tiện ích (`tien_ich.ten_ti`) giả lập cũng có tiền tố `SYNTHETIC:`.

```sql
select count(*) from mat_bang where nguon_url like 'SYNTHETIC:%';       -- dữ liệu giả lập
select count(*) from mat_bang where nguon_url not like 'SYNTHETIC:%';   -- dữ liệu thật
```

### Nạp và gỡ

```bash
python -m src.synthetic_data load [--n 16] [--seed 2026]   # nạp (gỡ bản giả lập cũ trước, nạp lặp không nhân đôi)
python -m src.synthetic_data purge                         # gỡ toàn bộ dữ liệu giả lập, không chạm dữ liệu thật
```

Cần PostgreSQL đang chạy (`docker compose up -d`) và file `.env` (xem `docs/data-dictionary.md`, mục "Chạy CSDL").
Chạy `pytest` gỡ dữ liệu giả lập đang có trong CSDL (các test tích hợp dùng chung bảng); nạp lại bằng lệnh `load` ở trên.

### Cảnh báo

- Không đưa dữ liệu giả lập vào báo cáo kết quả thật hay trình bày như số liệu thị trường.
- Báo cáo chất lượng và xếp hạng cuối cùng chỉ tính dữ liệu thật (loại các dòng `SYNTHETIC:`), được thực hiện ở phase `real-data`.
