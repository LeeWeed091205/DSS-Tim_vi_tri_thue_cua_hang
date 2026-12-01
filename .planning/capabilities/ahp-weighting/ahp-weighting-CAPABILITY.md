# Capability `ahp-weighting`

| Field | Giá trị |
|-------|-------|
| **Tên hiển thị** | `Trọng số AHP` |
| **Purpose** | `Xác định trọng số 8 tiêu chí bằng AHP từ ma trận so sánh cặp 8×8, kiểm tra tính nhất quán (CR) và lưu trọng số, CR, ma trận vào PostgreSQL.` |
| **Key files** | `src/ahp.py, src/weights_store.py, data/ahp/default_matrix.csv, docs/ahp-survey.md` |
| **Cập nhật lần cuối** | `2026-11-30 — phase decision-engine` |

## Behaviors (hành vi hiện tại)

| ID | Hành vi | Bằng chứng | Nguồn |
|----|---------|-----------|-------|
| `BHV-01` | Từ ma trận 8×8 tính trọng số dương có tổng bằng 1, λmax, CI, CR (RI = 1,41 với n = 8); ma trận không vuông, không đối xứng nghịch đảo hay có giá trị không dương bị từ chối. | `tests/test_ahp.py` | `verified` |
| `BHV-02` | Chỉ cho chạy TOPSIS khi CR ≤ 0,10; CR cao hơn bị báo "Ma trận chưa nhất quán". | `tests/test_ahp.py`, `tests/test_criteria_query.py` | `verified` |
| `BHV-03` | Gộp nhiều ma trận của nhiều người đánh giá bằng trung bình nhân. | `tests/test_ahp.py` | `verified` |
| `BHV-04` | Lưu trọng số và CR vào `trong_so`, `bo_uu_tien.ty_so_cr` và 28 ô nửa trên của ma trận vào `so_sanh_cap`; đọc lại được ma trận. | `tests/test_weights_store.py` | `verified` |
| `BHV-05` | Ma trận mặc định 8×8 có CR ≤ 0,10 và ghi rõ nguồn là mô phỏng nội bộ (chưa có khảo sát), CR = 0,0123. | `data/ahp/default_matrix.csv`, `docs/ahp-survey.md` | `verified` |

Nguồn: `verified` | `inferred-from-code` | `declared-by-user`

## Lịch sử thay đổi

| Ngày | Phase | Thay đổi |
|------|-------|----------|
| `2026-11-30` | `decision-engine` | `+BHV-01, +BHV-02, +BHV-03, +BHV-04, +BHV-05` |
