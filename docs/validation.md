# Kiểm chứng luồng độ lệch → AHP → TOPSIS (decision-engine-03)

Ngày chạy: 2026-11-30 (chạy lại sau khi đổi mốc rubric C4, C7 cho khớp slide 9 của báo cáo). Dữ liệu: 16 mặt bằng giả lập `SYNTHETIC:` trong PostgreSQL (`docs/data-quality.md`). **Chạy lại trên dữ liệu thật ở `real-data-03`.**

`ma_mb` đổi sau mỗi lần nạp lại dữ liệu giả lập, nên bảng dưới gọi mặt bằng theo tên "giả lập NN".

## P*, A* mặc định (quyết định của user, 2026-11-30)

| Tham số | Giá trị mặc định | Ý nghĩa |
|---------|------------------|---------|
| P* | **25** triệu đồng/tháng | Giá trị khởi tạo của ô nhập trên form demo |
| A* | **120** m² | Giá trị khởi tạo của ô nhập trên form demo |

- Người dùng **nhập tay** P* và A* trên form; hệ thống đọc hai giá trị đó rồi tính lại độ lệch và TOPSIS. Mặc định chỉ là số điền sẵn, sửa được bất cứ lúc nào.
- Đây là giá trị **tạm**, đặt gần trung vị dữ liệu giả lập (giá thuê 27,7; diện tích 134,5). Chốt lại ở `real-data-03`.
- Phân bố dữ liệu giả lập: giá thuê min 9,3 / Q1 21,5 / trung vị 27,7 / Q3 36,5 / max 58,8; diện tích min 35 / Q1 88 / trung vị 134,5 / Q3 159 / max 184.
- Bộ ưu tiên mẫu `ma_bo = 1` (`SYNTHETIC:`) dùng P* = 25, A* = 120.

## Rubric dùng cho C3, C4, C7, C8

Mốc theo slide 9 của báo cáo (C3: 15.000/25.000/35.000/45.000; C4: 200/500/1.000/2.000 lượt/giờ; C7: 6/10/16/24 m²; C8: mốc từng thành phần). Cách trung bình ba thành phần của C8 và điểm chính chủ (5/2) là quy ước của nhóm, báo cáo không nêu. Chi tiết: `docs/data-dictionary.md`. Trước 2026-11-30 code dùng mốc C4/C7 do agent đề xuất (100/250/500/800 và 5/10/20); đã thay.

## Thứ hạng với P* = 25, A* = 120

Lệnh: `python -m src.run_ranking --ma-bo 1`. Trọng số lấy từ `data/ahp/default_matrix.csv` (mô phỏng, CR = 0,0123, xem `docs/ahp-survey.md`).

| Hạng | Mặt bằng | Giá (triệu) | Diện tích (m²) | Lệch giá | Lệch DT | Điểm C |
|------|----------|-------------|----------------|----------|---------|--------|
| 1 | giả lập 05 | 25,9 | 147 | 0,0360 | 0,2250 | 0,7465 |
| 2 | giả lập 11 | 28,8 | 119 | 0,1520 | 0,0083 | 0,7070 |
| 3 | giả lập 07 | 23,0 | 91 | 0,0800 | 0,2417 | 0,7044 |
| … | … | … | … | … | … | … |
| 16 | giả lập 01 | 49,1 | 184 | 0,9640 | 0,5333 | 0,2300 |

(16 mặt bằng, không mặt bằng nào bị loại; bảng đầy đủ do lệnh trên in ra.)

## Đối chiếu tính lại độc lập

**Cách làm:** script riêng tính lại toàn bộ từ dữ liệu thô trong CSDL, không import `src.scoring`, `src.topsis`, `src.criteria_query`: tự viết lại rubric C3–C8 và đếm 500 m, tự tính trọng số AHP bằng phép lặp lũy thừa, rồi chuẩn hóa vector, nhân trọng số, A⁺/A⁻, D⁺, D⁻, C. Dùng `decimal` 40 chữ số (không phải Excel hay tính tay trên giấy; PLAN ghi "tay/Excel", đây là cách thay thế có thể chạy lại được). Script nằm ngoài repo (thư mục tạm của phiên); mốc rubric trong script đã đổi theo slide 9.

Kết quả: sai số lớn nhất trên cả 16 mặt bằng là **2,53e-16** (ngưỡng 1e-6); thứ hạng trùng khớp 16/16.

| Mặt bằng | Vector C1..C8 | D⁺ | D⁻ | C (tính lại) | C (chương trình) | Sai số |
|----------|---------------|----|----|--------------|------------------|--------|
| giả lập 05 (hạng 1) | 0,036; 0,225; 5; 3; 2; 3; 3; 3 | 0,041431 | 0,121994 | 0,746486 | 0,746486 | 6,1e-17 |
| giả lập 10 (hạng 9) | 0,324; 0,5833; 5; 3; 3; 2; 3; 3 | 0,069679 | 0,097493 | 0,583190 | 0,583190 | 7,7e-17 |
| giả lập 01 (hạng 16) | 0,964; 0,5333; 1; 2; 6; 1; 3; 3 | 0,122513 | 0,036601 | 0,230032 | 0,230032 | 1,1e-16 |

A⁺ = (0,00152; 0,00063; 0,05450; 0,05560; 0; 0,03830; 0,02547; 0,04215), A⁻ = (0,08570; 0,05365; 0,01090; 0,01853; 0,07891; 0; 0,00509; 0,01686).

Trọng số C1..C8: 0,1699 / 0,1195 / 0,1404 / 0,1699 / 0,1404 / 0,0702 / 0,0702 / 0,1195.

## Thử đổi P* ±20% (A* giữ 120)

| P* | Số mặt bằng đổi hạng | Hạng 1 | Mặt bằng đổi hạng (giả lập NN: hạng gốc → hạng mới) |
|----|----------------------|--------|-----------------------------------------------------|
| 20 (−20%) | 9 | giả lập 05, không đổi | 02: 7→8; 03: 8→10; 04: 4→5; 07: 3→2; 08: 6→9; 10: 9→7; 11: 2→3; 14: 5→4; 16: 10→6 |
| 30 (+20%) | 10 | giả lập 05, không đổi | 02: 7→5; 03: 8→7; 04: 4→6; 08: 6→4; 09: 13→12; 10: 9→10; 12: 12→9; 13: 11→13; 14: 5→8; 16: 10→11 |

Nhận xét: mặt bằng hạng 1 bền với P* ±20% trên dữ liệu giả lập; thứ hạng giữa các mặt bằng cùng nhóm đổi nhiều. ±20% là mức thử nghiệm, không phải con số mà mô hình quy định.

## Giới hạn

- Dữ liệu giả lập và ma trận AHP mô phỏng: kết quả chỉ chứng minh luồng tính đúng, **không** nói gì về địa điểm thật.
- Mốc C3, C4, C7 và mốc từng thành phần C8 theo báo cáo; cách kết hợp ba thành phần C8 là quy ước của nhóm.
- Điểm TOPSIS với A⁺/A⁻ theo dữ liệu không so sánh trực tiếp giữa các lần đổi P*, A* (xem `decision-engine-01-SUMMARY.md`).
- Giá thuê dùng độ lệch hai phía; user báo giảng viên đã xác nhận (2026-11-30), chưa có văn bản.
