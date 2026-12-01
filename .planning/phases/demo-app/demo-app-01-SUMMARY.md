---
phase: demo-app
plan: 01
subsystem: other
tags: [streamlit, ui, postgresql, ahp, multipage]
key-files:
  created:
    - app.py
    - views/danh_sach_bo.py
    - views/du_lieu.py
    - views/chi_tiet_bo.py
    - src/db.py
    - src/ui.py
    - src/bo_store.py
    - src/ahp_input.py
    - .streamlit/config.toml
    - tests/test_db.py
    - tests/test_app.py
    - tests/test_bo_store.py
    - tests/test_ahp_input.py
  modified:
    - requirements.txt
    - db/schema.sql
    - src/data_loader.py
    - src/criteria_query.py
key-decisions:
  - "Cấu trúc trang: menu thanh bên gồm Danh sách bộ và Dữ liệu (dùng chung cho mọi bộ); màn thông tin của một bộ mở khi bấm thẻ bộ, có tab Nhu cầu, AHP, Kết quả (user chốt 2026-12-01)"
  - "P*, A* thuộc từng bộ và lưu vào bo_uu_tien (gia_mong_muon, dien_tich_mong_muon); bộ mới tạo qua hộp thoại gồm Tên bộ, P*, A*, gán người dùng chung vì ma_nd bắt buộc (user: form giống các trường DB trừ người tạo)"
  - "Danh sách bộ dạng thẻ có màu tên bộ; theme tối; mọi bảng giãn theo nội dung (height='content')"
  - "Ma trận AHP sửa trực tiếp trên bảng 8×8 (st.data_editor); sửa không hợp lệ (ô sai hoặc CR > 0,10) thì báo nguyên nhân và trả bảng về ma trận hợp lệ trước đó"
  - "luot_qua_lai_gio (C4) bắt buộc: NOT NULL trong CSDL và bộ nạp"
requirements-completed: [REQ-UI-01]
capabilities-touched: [decision-interface]
coverage:
  - id: D1
    description: "Xem được danh sách mặt bằng đọc từ PostgreSQL ở trang Dữ liệu (dùng chung cho mọi bộ)"
    requirement: "REQ-UI-01"
    verification:
      - kind: unit
        ref: "tests/test_app.py::test_data_page_lists_every_site"
        status: pass
    human_judgment: false
  - id: D2
    description: "Form P*, A* chặn giá trị ≤ 0, rỗng, không phải số bằng thông báo, app không dừng; P*, A* lưu theo từng bộ"
    requirement: "REQ-UI-01"
    verification:
      - kind: unit
        ref: "tests/test_app.py::test_invalid_p_star_shows_error_and_app_keeps_running, test_invalid_a_star_shows_error, test_save_button_is_disabled_until_needs_change_then_saves; tests/test_bo_store.py"
        status: pass
    human_judgment: false
  - id: D3
    description: "Bảng độ lệch C1, C2 từng mặt bằng cạnh giá thuê, diện tích gốc, đủ số dòng, khớp công thức"
    requirement: "REQ-UI-01"
    verification:
      - kind: unit
        ref: "tests/test_app.py::test_valid_needs_show_deviation_for_every_site"
        status: pass
    human_judgment: false
  - id: D4
    description: "Panel AHP: bảng ma trận sửa trực tiếp, ô đối xứng tự cập nhật, hiển thị trọng số, λmax, CI, CR; sửa không hợp lệ báo nguyên nhân (ô sai, hoặc cặp mâu thuẫn nhất khi CR > 0,10) và trả về giá trị hợp lệ trước đó; lưu cho từng bộ"
    requirement: "REQ-UI-01"
    verification:
      - kind: unit
        ref: "tests/test_ahp_input.py (14 test), tests/test_app.py::test_valid_edit_is_accepted_and_the_symmetric_cell_follows, test_inconsistent_edit_is_reverted_with_the_cause, test_invalid_ahp_cell_is_reverted_and_names_the_cause, test_after_a_revert_the_next_valid_edit_still_works, test_saving_the_ahp_matrix_stores_weights_for_this_bo_only"
        status: pass
      - kind: manual
        ref: "user tự sửa C1/C2 = 3 và lưu trên giao diện, thấy C2/C1 = 0,3333; ảnh docs/demo-app-ahp-bang-sua.png"
        status: pass
    human_judgment: false
  - id: D5
    description: "Mất kết nối CSDL hiện lỗi hướng dẫn, app không dừng; lỗi không lộ mật khẩu"
    requirement: "REQ-UI-01"
    verification:
      - kind: unit
        ref: "tests/test_db.py (4 test), tests/test_app.py::test_lost_database_connection_shows_error_not_crash"
        status: pass
    human_judgment: false
  - id: D6
    description: "Trang Danh sách bộ: thẻ bộ (tên có màu, P*, A*, CR, ngày tạo) bấm vào mở màn thông tin của bộ; hộp thoại Thêm bộ"
    requirement: "REQ-UI-01"
    verification:
      - kind: unit
        ref: "tests/test_app.py::test_list_page_shows_one_card_per_bo_with_its_info, test_card_label_escapes_markdown_in_the_bo_name, test_full_app_opens_on_the_bo_list; tests/test_bo_store.py"
        status: pass
      - kind: manual
        ref: "Playwright: tạo bộ qua hộp thoại, bấm thẻ mở đúng màn thông tin; ảnh docs/demo-app-danh-sach-bo.png, demo-app-them-bo.png, demo-app-thong-tin-bo.png"
        status: pass
    human_judgment: false
completed: 2026-12-01
status: complete
---

# Summary — demo-app-01

**Ứng dụng Streamlit nhiều trang chạy được: Danh sách bộ (thẻ, thêm bộ), Dữ liệu dùng chung, màn thông tin của bộ với nhu cầu P*/A* lưu theo bộ, bảng ma trận AHP sửa trực tiếp có kiểm CR và trả về giá trị hợp lệ khi sửa sai.**

## File

- Tạo: `app.py` (router `st.navigation`, menu thanh bên), `views/danh_sach_bo.py`, `views/du_lieu.py`, `views/chi_tiet_bo.py`, `src/ui.py` (các hàm hiển thị và CSS), `src/db.py`, `src/bo_store.py` (tạo, liệt kê, đọc, sửa bộ ưu tiên), `src/ahp_input.py` (đọc bảng ma trận sửa, giải thích CR), `.streamlit/config.toml` (theme tối), 4 file test, ảnh chụp trong `docs/`.
- Sửa: `requirements.txt` (streamlit 1.67.0, plotly 7.2.0), `db/schema.sql` + `src/data_loader.py` + `src/criteria_query.py` (C4 bắt buộc).

## Kết quả kiểm chứng (chạy thật 2026-12-01)

- `pytest tests -q`: 204 passed (app 24, ahp_input 14, bo_store 7, db 4, các phần cũ).
- Server `streamlit run app.py` (cổng 8501) chạy; Playwright mở app, thử luồng tạo bộ, bấm thẻ, tab AHP. User tự thử sửa ma trận, lưu và xem danh sách thẻ.

## Deviations và lưu ý

- Cấu trúc đổi so với PLAN (4 tab trong một trang): theo yêu cầu của user thành menu + trang riêng + màn thông tin của bộ. PLAN 02 và 03 đã sửa chữ cho khớp (`plan_fix`).
- `src/db.py` chỉ có `get_connection` và `DatabaseError`; việc ghi P*, A* làm ở `src/bo_store.update_needs` (PLAN 02 từng dự kiến hàm `set_needs` trong `src/db.py`, không cần nữa).
- Ngoài PLAN: nhiều bộ ưu tiên (thẻ, hộp thoại thêm bộ), bảng ma trận sửa trực tiếp thay cho 28 ô nhập chữ, theme tối và CSS chung, ràng buộc C4 `NOT NULL`, rubric C4/C7 theo slide 9 và đơn giản hóa C8 theo thời hạn hợp đồng (xem `docs/data-dictionary.md`).
- Bộ `SYNTHETIC: bộ ưu tiên mẫu` hiện có CR 0,0177 vì user lưu ma trận C1/C2 = 3 từ giao diện (không còn là ma trận mặc định).
- Bấm ô chữ của bảng cũ không chọn hàng nên đã thay bằng thẻ bấm được.
- Streamlit, plotly cài bằng pip trên máy này, chưa đóng gói Docker (để cho `demo-app-04`, BLK-03). Dev server vẫn chạy ở cổng 8501; tắt ở `verify-phase`.
- Test giao diện không mô phỏng được thao tác chuột trên bảng canvas; các ca sửa ô giả lập bằng trạng thái của `st.data_editor` trong `AppTest`.

## Ảnh hưởng PLAN khác

- `demo-app-02`: dùng `st.session_state["ahp_weights"]` (dict C1..C8), `["ahp_ok"]`, `["ahp_matrix"]`, `["ahp_cr"]`, `["p_star"]`, `["a_star"]`; tính xếp hạng bằng `load_decision_matrix(conn, ma_bo, p_star, a_star)` rồi `topsis`, **không gọi `run_ranking`** (hàm đó chỉ đọc ma trận mặc định). Tab Kết quả nằm trong màn thông tin của bộ (`render_result` trong `src/ui.py`).
- `demo-app-03`: tab Độ nhạy cũng nằm trong màn thông tin của bộ, tính lại xếp hạng theo cách trên.
- `real-data`: C4 bắt buộc nên mọi mặt bằng thật phải có `luot_qua_lai_gio`.
