# Capability `decision-explanation`

| Field | Giá trị |
|-------|-------|
| **Tên hiển thị** | `Giải thích kết quả` |
| **Purpose** | `Giải thích thứ hạng từng mặt bằng bằng câu có số cụ thể: độ lệch so với nhu cầu, điểm mạnh, điểm yếu, lý do đề xuất mặt bằng hạng 1 kèm cảnh báo quyết định thuộc người dùng.` |
| **Key files** | `src/explanations.py, src/ui.py, tests/test_explanations.py` |
| **Cập nhật lần cuối** | `2026-12-01 — phase demo-app` |

## Behaviors (hành vi hiện tại)

| ID | Hành vi | Bằng chứng | Nguồn |
|----|---------|-----------|-------|
| `BHV-01` | Điểm mạnh, điểm yếu của mặt bằng so với trung vị các mặt bằng theo đúng chiều lợi ích/chi phí, chuẩn hóa theo biên độ cột và nhân trọng số; tối đa 3 mỗi loại; ít hơn hai thì ghi rõ trong ghi chú; một mặt bằng thì không so sánh. | `tests/test_explanations.py` | `verified` |
| `BHV-02` | Câu về độ lệch giá thuê và diện tích có số thật, ví dụ "giá 30 triệu, lệch 36% so với mong muốn 22 triệu (cao hơn)"; đúng nhu cầu thì ghi "đúng nhu cầu". | `tests/test_explanations.py::test_price_deviation_sentence_has_the_real_numbers` | `verified` |
| `BHV-03` | Mặt bằng hạng 1 có lý do đề xuất (tối đa 3 tiêu chí) và cảnh báo "quyết định cuối cùng thuộc người dùng"; hiển thị trong tab Kết quả, mỗi mặt bằng một phần mở rộng. | `tests/test_explanations.py::test_top_site_has_a_reason_and_the_user_decision_warning`, `tests/test_app.py::test_run_ranking_shows_table_charts_and_explanations` | `verified` |

Nguồn: `verified` | `inferred-from-code` | `declared-by-user`

## Lịch sử thay đổi

| Ngày | Phase | Thay đổi |
|------|-------|----------|
| `2026-12-01` | `demo-app` | `+BHV-01, +BHV-02, +BHV-03` |
