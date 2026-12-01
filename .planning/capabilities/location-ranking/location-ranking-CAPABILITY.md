# Capability `location-ranking`

| Field | Giá trị |
|-------|-------|
| **Tên hiển thị** | `Xếp hạng mặt bằng` |
| **Purpose** | `Xếp hạng mặt bằng bằng TOPSIS từ ma trận quyết định và trọng số AHP hợp lệ, chạy trọn luồng độ lệch → AHP → TOPSIS trên dữ liệu trong CSDL.` |
| **Key files** | `src/topsis.py, src/run_ranking.py, tests/fixtures/topsis_reference.json, docs/validation.md` |
| **Cập nhật lần cuối** | `2026-11-30 — phase decision-engine` |

## Behaviors (hành vi hiện tại)

| ID | Hành vi | Bằng chứng | Nguồn |
|----|---------|-----------|-------|
| `BHV-01` | TOPSIS chuẩn hóa đúng chiều (C1, C2, C5 chi phí; C3, C4, C6, C7, C8 lợi ích), tính phương án lý tưởng tốt/xấu theo min/max từng cột, điểm trong [0,1] và thứ hạng; khớp bộ đối chiếu tính tay. | `tests/test_topsis.py`, `tests/fixtures/topsis_reference.json` | `verified` |
| `BHV-02` | Cột có mọi giá trị bằng nhau và D⁺ + D⁻ = 0 không gây chia cho 0 (điểm 0,5); chỉ 1 mặt bằng thì trả về mặt bằng đó hạng 1 không kèm điểm. | `tests/test_topsis.py` | `verified` |
| `BHV-03` | `python -m src.run_ranking --ma-bo N` chạy trọn luồng trên dữ liệu trong CSDL, in bảng thứ hạng mọi mặt bằng (tên, giá, diện tích, độ lệch, điểm, hạng); chặn khi CR > 0,10; thứ hạng khớp tính lại độc lập bằng Decimal (sai số 2,53e-16, hạng trùng 16/16 trên dữ liệu giả lập). | `tests/test_criteria_query.py`, `docs/validation.md` | `verified` |

Nguồn: `verified` | `inferred-from-code` | `declared-by-user`

## Lịch sử thay đổi

| Ngày | Phase | Thay đổi |
|------|-------|----------|
| `2026-11-30` | `decision-engine` | `+BHV-01, +BHV-02, +BHV-03` |
