# Capability `sensitivity-analysis`

| Field | Giá trị |
|-------|-------|
| **Tên hiển thị** | `Phân tích độ nhạy` |
| **Purpose** | `Thử các kịch bản đổi trọng số (what-if) và đổi nhu cầu P*, A* theo mức %, tính lại xếp hạng và chỉ ra mặt bằng nào đổi hạng, vì yếu tố nào.` |
| **Key files** | `src/sensitivity.py, src/ui.py, tests/test_sensitivity.py` |
| **Cập nhật lần cuối** | `2026-12-01 — phase demo-app` |

## Behaviors (hành vi hiện tại)

| ID | Hành vi | Bằng chứng | Nguồn |
|----|---------|-----------|-------|
| `BHV-01` | Bảy kịch bản mặc định: ba kịch bản trọng số (Cân bằng, Ưu tiên nhu cầu C1 C2, Ưu tiên vị trí C3 C4; nhóm ưu tiên chiếm 60% tổng) gắn nhãn what-if, không phải kết quả AHP, và bốn kịch bản P*, A* ± mức % (5–50%, mặc định 20%, là mức thực nghiệm); `pct` ngoài (0, 1) bị chặn. | `tests/test_sensitivity.py`, `tests/test_app.py::test_sensitivity_pct_is_set_by_the_slider` | `verified` |
| `BHV-02` | Tính lại xếp hạng bằng `topsis` cho từng kịch bản và so với xếp hạng gốc; kịch bản không đổi cho thứ hạng giống gốc; kịch bản P*, A* dựng lại độ lệch C1, C2. | `tests/test_sensitivity.py` | `verified` |
| `BHV-03` | Tab Độ nhạy: bảng hạng theo kịch bản tô cam mặt bằng đổi hạng, dropdown chọn từng kịch bản để xem mặt bằng đổi hạng và yếu tố gây ra, biểu đồ đổi hạng top 5, modal giải thích từng kịch bản; lỗi đầu vào, CR chặn, không chọn kịch bản, 1 mặt bằng đều có thông báo. | `tests/test_app.py::test_sensitivity_runs_the_default_scenarios_from_the_ui`, `test_sensitivity_shows_changes_of_one_scenario_chosen_by_dropdown`, `test_sensitivity_scenario_info_button_opens_without_error` | `verified` |

Nguồn: `verified` | `inferred-from-code` | `declared-by-user`

## Lịch sử thay đổi

| Ngày | Phase | Thay đổi |
|------|-------|----------|
| `2026-12-01` | `demo-app` | `+BHV-01, +BHV-02, +BHV-03` |
