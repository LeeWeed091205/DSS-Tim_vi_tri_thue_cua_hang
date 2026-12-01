# Capabilities

## Index

| Capability | Tên hiển thị | Purpose (1 câu) | # BHV | Thư mục |
|-----------|------|------|-------|-----------|
| `location-data` | `Dữ liệu mặt bằng` | `Quản lý dữ liệu mặt bằng, đối thủ, tiện ích trong PostgreSQL (Docker), nạp qua bộ nạp CSV có kiểm tra và dữ liệu giả lập.` | `7` | `.planning/capabilities/location-data/` |
| `evaluation-criteria` | `Tiêu chí đánh giá` | `Bộ 8 tiêu chí đánh giá mặt bằng, chiều lợi ích/chi phí và quy tắc đo từ CSDL.` | `2` | `.planning/capabilities/evaluation-criteria/` |
| `need-deviation` | `Độ lệch so với nhu cầu` | `Tính độ lệch hai phía của giá thuê và diện tích so với P*, A* người dùng đặt, và truy vấn đủ 8 tiêu chí C1–C8 từ CSDL thành ma trận quyết định.` | `3` | `.planning/capabilities/need-deviation/` |
| `ahp-weighting` | `Trọng số AHP` | `Xác định trọng số 8 tiêu chí bằng AHP từ ma trận so sánh cặp 8×8, kiểm tra CR và lưu trọng số, CR, ma trận vào PostgreSQL.` | `5` | `.planning/capabilities/ahp-weighting/` |
| `location-ranking` | `Xếp hạng mặt bằng` | `Xếp hạng mặt bằng bằng TOPSIS từ ma trận quyết định và trọng số AHP hợp lệ, chạy trọn luồng độ lệch → AHP → TOPSIS trên dữ liệu trong CSDL.` | `3` | `.planning/capabilities/location-ranking/` |
| `decision-interface` | `Giao diện hỗ trợ quyết định` | `Ứng dụng Streamlit nhiều trang: danh sách bộ ưu tiên dạng thẻ, dữ liệu mặt bằng dùng chung, màn thông tin từng bộ (nhu cầu P*/A*, ma trận AHP sửa trực tiếp, kết quả xếp hạng).` | `7` | `.planning/capabilities/decision-interface/` |
| `decision-explanation` | `Giải thích kết quả` | `Giải thích thứ hạng từng mặt bằng bằng câu có số cụ thể: độ lệch so với nhu cầu, điểm mạnh, điểm yếu, lý do đề xuất kèm cảnh báo quyết định thuộc người dùng.` | `3` | `.planning/capabilities/decision-explanation/` |
| `sensitivity-analysis` | `Phân tích độ nhạy` | `Thử các kịch bản đổi trọng số (what-if) và đổi P*, A* theo mức %, tính lại xếp hạng và chỉ ra mặt bằng đổi hạng, vì yếu tố nào.` | `3` | `.planning/capabilities/sensitivity-analysis/` |
| `reproducible-demo` | `Demo tái lập được` | `Dựng và chạy demo bằng một thứ tự lệnh có tài liệu (Docker cho CSDL, Streamlit cho giao diện), có dump dữ liệu và ảnh chụp dự phòng.` | `4` | `.planning/capabilities/reproducible-demo/` |

Greenfield: capability sẽ được bổ sung sau khi phase pass verify thông qua `@gs-dev/workflows/sync-capabilities.md`.
