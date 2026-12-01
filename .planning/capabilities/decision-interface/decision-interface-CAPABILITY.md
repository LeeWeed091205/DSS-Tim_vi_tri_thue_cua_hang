# Capability `decision-interface`

| Field | Giá trị |
|-------|-------|
| **Tên hiển thị** | `Giao diện hỗ trợ quyết định` |
| **Purpose** | `Ứng dụng Streamlit nhiều trang: danh sách bộ ưu tiên dạng thẻ, dữ liệu mặt bằng dùng chung, và màn thông tin của từng bộ (nhu cầu P*/A*, ma trận AHP sửa trực tiếp, kết quả xếp hạng).` |
| **Key files** | `app.py, views/danh_sach_bo.py, views/du_lieu.py, views/chi_tiet_bo.py, src/ui.py, src/db.py, src/bo_store.py, src/ahp_input.py, .streamlit/config.toml` |
| **Cập nhật lần cuối** | `2026-12-01 — phase demo-app` |

## Behaviors (hành vi hiện tại)

| ID | Hành vi | Bằng chứng | Nguồn |
|----|---------|-----------|-------|
| `BHV-01` | Menu thanh bên có Danh sách bộ (trang chủ, mỗi bộ là một thẻ bấm được, hiện tên, P*, A*, CR, ngày tạo) và Dữ liệu; theme tối. | `tests/test_app.py::test_full_app_opens_on_the_bo_list`, `test_list_page_shows_one_card_per_bo_with_its_info` | `verified` |
| `BHV-02` | Trang Dữ liệu hiển thị mọi mặt bằng đọc từ PostgreSQL, dùng chung cho mọi bộ. | `tests/test_app.py::test_data_page_lists_every_site` | `verified` |
| `BHV-03` | Thêm bộ bằng hộp thoại (Tên bộ, P*, A*), gán người dùng chung; tên rỗng, trùng không phân biệt hoa/thường hoặc P*, A* ≤ 0 bị từ chối; P*, A* lưu theo từng bộ và sửa được ở màn thông tin của bộ. | `tests/test_bo_store.py` | `verified` |
| `BHV-04` | Ô nhập P*, A* chặn rỗng, chữ, ≤ 0 bằng thông báo (app không dừng); bảng độ lệch C1, C2 của từng mặt bằng cạnh giá thuê, diện tích gốc. | `tests/test_app.py::test_invalid_p_star_shows_error_and_app_keeps_running`, `test_valid_needs_show_deviation_for_every_site` | `verified` |
| `BHV-05` | Bảng ma trận AHP 8×8 sửa trực tiếp, ô đối xứng tự lấy nghịch đảo, hiển thị trọng số, λmax, CI, CR; sửa không hợp lệ (ô sai hoặc CR > 0,10) thì báo nguyên nhân và trả bảng về ma trận hợp lệ trước đó; lưu trọng số và ma trận cho từng bộ. | `tests/test_ahp_input.py`, `tests/test_app.py::test_inconsistent_edit_is_reverted_with_the_cause`, `test_saving_the_ahp_matrix_stores_weights_for_this_bo_only` | `verified` |
| `BHV-06` | Tab Kết quả: bấm Chạy xếp hạng ra bảng thứ hạng (điểm C*), hai biểu đồ Plotly và phần giải thích; khớp `run_ranking` khi bộ dùng ma trận mặc định; lỗi đầu vào, CR > 0,10, 1 mặt bằng đều có thông báo. | `tests/test_app.py::test_run_ranking_shows_table_charts_and_explanations`, `test_ranking_on_the_ui_matches_run_ranking` | `verified` |
| `BHV-07` | Mất kết nối CSDL hiện lỗi hướng dẫn (`docker compose up -d`), không lộ mật khẩu, app không dừng. | `tests/test_db.py`, `tests/test_app.py::test_lost_database_connection_shows_error_not_crash` | `verified` |

Nguồn: `verified` | `inferred-from-code` | `declared-by-user`

## Lịch sử thay đổi

| Ngày | Phase | Thay đổi |
|------|-------|----------|
| `2026-12-01` | `demo-app` | `+BHV-01, +BHV-02, +BHV-03, +BHV-04, +BHV-05, +BHV-06, +BHV-07` |
