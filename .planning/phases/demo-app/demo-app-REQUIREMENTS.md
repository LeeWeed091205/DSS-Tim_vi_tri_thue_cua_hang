# Requirements — Phase `demo-app`

**Mục tiêu:** `Dựng demo Streamlit chạy cục bộ cho toàn bộ luồng: xem dữ liệu, nhập nhu cầu, AHP, xếp hạng, giải thích, độ nhạy; cùng PostgreSQL bằng Docker, test, README và bản demo dự phòng.`
**Phụ thuộc:** `decision-engine`

> Tách từ phase `store-location` ban đầu ngày 2026-11-24. `REQ-OFFLINE-01` được sửa theo quyết định dùng PostgreSQL chạy bằng Docker (xem `store-location-DESIGN.md`).

## Requirements (Yêu cầu)

| ID | Kind | Capability | Requirement | Acceptance (tiêu chí đạt) | Priority |
|----|------|-----------|-------------|------------|----------|
| `REQ-UI-01` | `add` | `decision-interface` | `Cung cấp giao diện Streamlit cho toàn bộ luồng đánh giá.` | `Người dùng xem được dữ liệu mặt bằng từ PostgreSQL, nhập 2 tham số nhu cầu, thấy cột độ lệch của từng mặt bằng, thiết lập đầu vào AHP, chạy xếp hạng, xem bảng kết quả và ít nhất một biểu đồ so sánh; lỗi đầu vào hoặc mất kết nối CSDL được hiển thị mà app không bị dừng đột ngột.` | P0 |
| `REQ-EXPLAIN-01` | `add` | `decision-explanation` | `Giải thích kết quả hỗ trợ quyết định.` | `Với từng địa điểm: điểm TOPSIS, thứ hạng, ít nhất hai điểm mạnh và hai điểm yếu khi có đủ tiêu chí; nêu độ lệch giá thuê và diện tích so với mong muốn (vd "giá 30 triệu, lệch 36% so với mong muốn 22 triệu"); địa điểm đứng đầu có lý do đề xuất và cảnh báo rằng quyết định cuối cùng thuộc người dùng.` | P0 |
| `REQ-SENSITIVITY-01` | `add` | `sensitivity-analysis` | `Cho phép thử các kịch bản và quan sát độ nhạy của kết quả.` | `Có tối thiểu ba kịch bản, gồm ít nhất một kịch bản đổi trọng số và một kịch bản đổi tham số nhu cầu (vd giá thuê mong muốn ±20%); hệ thống tính lại và chỉ ra mặt bằng nào đổi hạng và yếu tố gây ra thay đổi.` | P1 |
| `REQ-OFFLINE-01` | `add` | `reproducible-demo` | `Bảo đảm demo có thể chạy lại ổn định và kiểm chứng được với PostgreSQL chạy bằng Docker.` | `README ghi thứ tự: docker compose khởi động PostgreSQL (nạp schema.sql và seed.sql) rồi streamlit run app.py; demo không cần internet sau khi image đã được kéo sẵn; test độ lệch (bằng 0, đối xứng hai phía, tham số sai) và công thức AHP/TOPSIS (kể cả cột hằng số, 1 mặt bằng) pass; có schema.sql, seed.sql hoặc dump dự phòng, ảnh hoặc video demo dự phòng khi máy trình chiếu không dựng được Docker.` | P0 |

**Kind** — `add`: phase greenfield bổ sung hành vi chưa tồn tại trong capability index.

## Delta chi tiết

Không có. Đây là phase greenfield; mọi requirement hiện tại đều `Kind = add`.

## Gợi ý chia plan (Suggested plan slices)

| Gợi ý plan | Bao phủ | Wave | Ghi chú |
|-----------|--------|------|-------|
| `demo-app-01` | `REQ-UI-01` | 1 | App Streamlit: kết nối PostgreSQL, xem/validate dữ liệu, form 2 tham số nhu cầu, nhập ma trận AHP; có thể bắt đầu trước khi `decision-engine` xong nếu dùng kết quả giả |
| `demo-app-02` | `REQ-UI-01`, `REQ-EXPLAIN-01` | 2 | Tích hợp độ lệch, AHP, TOPSIS, bảng kết quả, biểu đồ và giải thích; `depends_on: ["demo-app-01"]`, cần `decision-engine-03` hoàn tất |
| `demo-app-03` | `REQ-SENSITIVITY-01` | 3 | Kịch bản đổi trọng số và đổi tham số nhu cầu, phân tích đổi hạng; `depends_on: ["demo-app-02"]` |
| `demo-app-04` | `REQ-OFFLINE-01` | 4 | Docker Compose hoàn chỉnh, test, README, dump dự phòng, ảnh/video demo; `depends_on: ["demo-app-03"]` |

## Phase must-haves (khởi tạo)

    truths: []
    preserved: []
    artifacts: []
    key_links: []

`preserved` = hợp của mọi Regression guard; phase greenfield hiện chưa có hành vi cũ cần bảo toàn.
