# Requirements — Phase `decision-engine`

**Mục tiêu:** `Cài bộ máy quyết định: độ lệch so với nhu cầu (P*, A*), trọng số AHP 8 tiêu chí và xếp hạng TOPSIS, kiểm chứng bằng bộ đối chiếu tính tay/Excel và bằng dữ liệu trong CSDL (giả lập trước, dữ liệu thật ở phase `real-data`).`
**Phụ thuộc:** `store-location`

> Tách từ phase `store-location` ban đầu ngày 2026-11-24. Quyết định thiết kế độ lệch hai phía nằm ở `decision-engine-DESIGN.md`.

## Requirements (Yêu cầu)

| ID | Kind | Capability | Requirement | Acceptance (tiêu chí đạt) | Priority |
|----|------|-----------|-------------|------------|----------|
| `REQ-NEED-01` | `add` | `need-deviation` | `Người dùng nhập 2 tham số nhu cầu (giá thuê mong muốn P*, diện tích mong muốn A*); hệ thống so sánh từng mặt bằng với tham số bằng phép so sánh hai ngôi hai phía để ra độ lệch.` | `Độ lệch d(x, p) = |x − p| / p tính cho mọi mặt bằng, với x là MAT_BANG.gia_thue_tr hoặc dien_tich_m2 và p là BO_UU_TIEN.gia_mong_muon hoặc dien_tich_mong_muon; d = 0 khi đúng nhu cầu; thấp hơn hay cao hơn p cùng một tỷ lệ cho cùng d; không mặt bằng nào bị loại; tham số ≤ 0 hoặc không phải số bị chặn kèm thông báo; tham số mặc định lấy gần trung vị của dữ liệu.` | P0 |
| `REQ-AHP-01` | `add` | `ahp-weighting` | `Xác định trọng số 8 tiêu chí bằng AHP.` | `App nạp được ma trận so sánh cặp 8×8 mặc định (28 cặp) do nhóm tổng hợp, cho phép chỉnh ở chế độ nâng cao, tính trọng số dương có tổng bằng 1 và hiển thị λmax/CI/CR (RI = 1,41 với n = 8); chỉ cho chạy TOPSIS khi CR ≤ 0,10, nếu không phải báo rõ ma trận chưa nhất quán; trọng số và CR lưu được vào TRONG_SO và BO_UU_TIEN.ty_so_cr.` | P0 |
| `REQ-TOPSIS-01` | `add` | `location-ranking` | `Xếp hạng mặt bằng bằng TOPSIS từ dữ liệu, độ lệch nhu cầu và trọng số đã hợp lệ.` | `Chuẩn hóa đúng chiều lợi ích/chi phí (hai cột độ lệch là chi phí), tính phương án lý tưởng tốt/xấu, điểm gần lý tưởng trong [0,1] và thứ hạng; cột có mọi giá trị bằng nhau (ví dụ mọi độ lệch bằng 0) và D⁺ + D⁻ = 0 được xử lý mà không chia cho 0; chỉ có 1 mặt bằng thì trả về mặt bằng đó không kèm điểm; kết quả khớp bộ đối chiếu tính tay/Excel.` | P0 |

**Kind** — `add`: phase greenfield bổ sung hành vi chưa tồn tại trong capability index.

## Delta chi tiết

Không có. Đây là phase greenfield; mọi requirement hiện tại đều `Kind = add`.

## Gợi ý chia plan (Suggested plan slices)

| Gợi ý plan | Bao phủ | Wave | Ghi chú |
|-----------|--------|------|-------|
| `decision-engine-01` | `REQ-NEED-01`, `REQ-TOPSIS-01` | 1 | Hàm độ lệch hai phía + TOPSIS thuần (nhận DataFrame/ma trận), test bằng bộ ví dụ 4 mặt bằng và các ca biên; chốt A⁺/A⁻ bằng checkpoint:decision; `depends_on: ["store-location-01"]` (cần danh sách tiêu chí và schema) |
| `decision-engine-02` | `REQ-AHP-01` | 1 | Hàm AHP (trọng số, λmax, CI, CR) + ma trận khảo sát 8×8; xử lý `BLK-02`; `depends_on: ["store-location-01"]` |
| `decision-engine-03` | `REQ-NEED-01`, `REQ-AHP-01`, `REQ-TOPSIS-01` | 2 | Truy vấn dữ liệu từ PostgreSQL (C1–C8; dữ liệu giả lập `SYNTHETIC:` trước, chạy lại trên dữ liệu thật ở phase `real-data`), kiểm chứng mô hình, chốt P*/A* mặc định tạm gần trung vị; `depends_on: ["store-location-02", "decision-engine-01", "decision-engine-02"]` |

## Phase must-haves (khởi tạo)

    truths: []
    preserved: []
    artifacts: []
    key_links: []

`preserved` = hợp của mọi Regression guard; phase greenfield hiện chưa có hành vi cũ cần bảo toàn.
