# Capability `need-deviation`

| Field | Giá trị |
|-------|-------|
| **Tên hiển thị** | `Độ lệch so với nhu cầu` |
| **Purpose** | `Tính độ lệch hai phía của giá thuê và diện tích so với P*, A* người dùng đặt, và truy vấn đủ 8 tiêu chí C1–C8 từ CSDL thành ma trận quyết định.` |
| **Key files** | `src/scoring.py, src/criteria_query.py, src/run_ranking.py, docs/data-dictionary.md` |
| **Cập nhật lần cuối** | `2026-11-30 — phase decision-engine` |

## Behaviors (hành vi hiện tại)

| ID | Hành vi | Bằng chứng | Nguồn |
|----|---------|-----------|-------|
| `BHV-01` | Độ lệch hai phía `d = abs(x − p) / p` cho giá thuê và diện tích: bằng 0 khi đúng nhu cầu, cao hơn hay thấp hơn p cùng tỷ lệ cho cùng d; p ≤ 0 hoặc không phải số bị chặn bằng lỗi nêu cụ thể. | `tests/test_scoring.py` | `verified` |
| `BHV-02` | Truy vấn C1–C8 cho mọi mặt bằng từ PostgreSQL; C1, C2 là độ lệch (tính khi truy vấn, không lưu), cột giá thuê và diện tích gốc giữ nguyên; mặt bằng không có đối thủ hay tiện ích vẫn có mặt (đếm 0); rubric C3, C4, C7, C8 theo bảng slide 9 của báo cáo. | `tests/test_criteria_query.py` | `verified` |
| `BHV-03` | Chạy xếp hạng nhận P*, A* ghi đè từ tham số, mặc định lấy từ bộ ưu tiên (P* = 25, A* = 120 là giá trị điền sẵn tạm); tạo bộ ưu tiên mẫu `SYNTHETIC:` khi `ma_bo` chưa có. | `tests/test_criteria_query.py`, `src/run_ranking.py` | `verified` |

Nguồn: `verified` | `inferred-from-code` | `declared-by-user`

## Lịch sử thay đổi

| Ngày | Phase | Thay đổi |
|------|-------|----------|
| `2026-11-30` | `decision-engine` | `+BHV-01, +BHV-02, +BHV-03` |
