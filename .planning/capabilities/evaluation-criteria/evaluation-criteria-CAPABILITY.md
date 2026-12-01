# Capability `evaluation-criteria`

| Field | Giá trị |
|-------|-------|
| **Tên hiển thị** | `Tiêu chí đánh giá` |
| **Purpose** | `Định nghĩa bộ 8 tiêu chí đánh giá mặt bằng cho siêu thị tiện lợi, chiều lợi ích/chi phí và cách đo từng tiêu chí từ bảng/cột của CSDL.` |
| **Key files** | `db/seed_criteria.sql, docs/data-dictionary.md` |
| **Cập nhật lần cuối** | `2026-11-26 — phase store-location` |

## Behaviors (hành vi hiện tại)

| ID | Hành vi | Bằng chứng | Nguồn |
|----|---------|-----------|-------|
| `BHV-01` | Bảng `tieu_chi` có đúng 8 tiêu chí C1–C8; C1, C2, C5 là chi phí, C3, C4, C6, C7, C8 là lợi ích. | `db/seed_criteria.sql` | `verified` |
| `BHV-02` | Mỗi tiêu chí có tên, đơn vị, kiểu và quy tắc đo từ bảng/cột cụ thể; tiêu chí quy đổi (C3, C4, C7, C8) có rubric 1–5. | `docs/data-dictionary.md` | `verified` |

Nguồn: `verified` | `inferred-from-code` | `declared-by-user`

## Lịch sử thay đổi

| Ngày | Phase | Thay đổi |
|------|-------|----------|
| `2026-11-26` | `store-location` | `+BHV-01, +BHV-02` |
