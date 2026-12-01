# Ma trận so sánh cặp AHP mặc định (BLK-02)

## Nguồn

**Mô phỏng nội bộ, không phải khảo sát.** Không có người đánh giá nào điền ma trận này (số người: 0). Ma trận do trợ lý AI đề xuất theo yêu cầu của người dùng (chọn "Mô phỏng nội bộ", 2026-11-27) và **chờ nhóm duyệt**. Khi báo cáo, phải ghi đúng là ma trận mô phỏng.

## Cách dựng

1. Gán mức ưu tiên thô cho từng tiêu chí (đề xuất, chưa có dữ liệu hay phản biện nào kiểm chứng):

   | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 |
   |----|----|----|----|----|----|----|----|
   | 5 | 3 | 4 | 5 | 4 | 2 | 2 | 3 |

2. Với mỗi cặp (i < j), tỷ số `r = mức_i / mức_j` làm tròn về thang Saaty: `r ≥ 1` lấy `round(r)` (kẹp 1–9), `r < 1` lấy `1 / round(1 / r)`. Ô dưới đường chéo là nghịch đảo.
3. Ma trận lưu ở `data/ahp/default_matrix.csv`, thứ tự hàng/cột C1..C8, 6 chữ số thập phân.

Vì mức ưu tiên chênh nhau ít (2 đến 5), mọi ô nằm trong 1/2 … 2: ma trận "phẳng", trọng số không chênh lệch nhiều. Nhóm nên sửa các cặp nếu muốn thể hiện ưu tiên rõ hơn.

## Kết quả (chạy `ahp_weights` ngày 2026-11-27)

| Tiêu chí | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 |
|----------|----|----|----|----|----|----|----|----|
| Trọng số | 0,1699 | 0,1195 | 0,1404 | 0,1699 | 0,1404 | 0,0702 | 0,0702 | 0,1195 |

- λmax = 8,1213; CI = 0,0173; **CR = 0,0123** (RI(8) = 1,41), thấp hơn ngưỡng 0,10.
- Cách gộp: không gộp (một ma trận duy nhất). Khi có nhiều người đánh giá, dùng `aggregate_matrices` (trung bình nhân từng ô).

## Giới hạn

- CR thấp chỉ cho biết ma trận nhất quán nội tại, **không** cho biết trọng số phản ánh đúng ưu tiên của chủ cửa hàng.
- Nếu nhóm khảo sát được 3–5 người, thay `default_matrix.csv` bằng ma trận gộp và cập nhật mục "Nguồn" ở trên.
