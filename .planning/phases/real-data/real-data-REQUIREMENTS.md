# Requirements — Phase `real-data`

**Mục tiêu:** `Thu thập, nạp và khóa bộ dữ liệu thật 10–20 mặt bằng vào PostgreSQL; chạy lại xếp hạng và demo trên dữ liệu thật, thay cho dữ liệu giả lập đã dùng khi phát triển logic và giao diện.`
**Phụ thuộc:** `demo-app`

> Tách từ phase `store-location` ngày 2026-11-25 theo quyết định của user: dữ liệu thật chỉ nạp vào lúc cuối cùng; logic (`decision-engine`) và giao diện (`demo-app`) chạy trước trên dữ liệu giả lập trong các bảng của ERD.

## Requirements (Yêu cầu)

| ID | Kind | Capability | Requirement | Acceptance (tiêu chí đạt) | Priority |
|----|------|-----------|-------------|------------|----------|
| `REQ-DATA-02` | `add` | `location-data` | `Thu thập và nạp bộ dữ liệu thật 10–20 mặt bằng cùng một khu vực vào PostgreSQL.` | `Ranh giới khu vực khảo sát được xác minh từ nguồn chính thức; 10–20 mặt bằng thật cùng một khu vực, mỗi mặt bằng có nguon_url, ngay_thu_thap, giá thuê, diện tích, dữ liệu thô cho C3–C8, đối thủ và tiện ích quanh mặt bằng; nạp qua bộ nạp validate không lỗi; báo cáo chất lượng chỉ tính dữ liệu thật (loại tiền tố SYNTHETIC:); nhóm xác nhận khóa dataset.` | P0 |
| `REQ-REAL-01` | `add` | `real-data-validation` | `Chạy lại độ lệch, AHP, TOPSIS và demo trên dữ liệu thật, cập nhật các sản phẩm phụ thuộc dữ liệu.` | `Thứ hạng trên dữ liệu thật khớp tính tay/Excel cho ít nhất 3 mặt bằng; P* và A* mặc định chốt lại gần trung vị của dữ liệu thật; có db/seed_real.sql chỉ chứa dữ liệu thật và không có mật khẩu; README và demo dự phòng (ảnh hoặc video) cập nhật theo dữ liệu thật.` | P0 |

**Kind** — `add`: phase greenfield bổ sung hành vi chưa tồn tại trong capability index.

## Delta chi tiết

Không có. Đây là phase greenfield; mọi requirement hiện tại đều `Kind = add`.

## Gợi ý chia plan (Suggested plan slices)

| Gợi ý plan | Bao phủ | Wave | Ghi chú |
|-----------|--------|------|-------|
| `real-data-01` | `REQ-DATA-02` | 1 | Thu thập pilot 5 mặt bằng thật và nạp vào CSDL (`BLK-01`); `depends_on: ["store-location-02"]` |
| `real-data-02` | `REQ-DATA-02` | 2 | Mở rộng, làm sạch và khóa dataset thật 10–20 địa điểm, báo cáo chất lượng; `depends_on: ["real-data-01"]` |
| `real-data-03` | `REQ-REAL-01` | 3 | Chạy lại xếp hạng và demo trên dữ liệu thật, chốt lại P*/A*, dump dữ liệu thật, cập nhật README và demo dự phòng; `depends_on: ["real-data-02", "decision-engine-03", "demo-app-04"]` |

## Phase must-haves (khởi tạo)

    truths: []
    preserved: []
    artifacts: []
    key_links: []

`preserved` = hợp của mọi Regression guard; phase greenfield hiện chưa có hành vi cũ cần bảo toàn.
