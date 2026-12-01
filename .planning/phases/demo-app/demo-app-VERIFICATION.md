# Verification Phase demo-app

**Ngày:** 2026-12-01
**Kết quả:** pass (kèm một rủi ro còn lại: chưa chạy thử thật khi tắt mạng trên máy demo, đã kiểm gián tiếp; user chốt verify phase 2026-12-01, `BLK-03` giữ mở)

Chạy thật 2026-12-01: `pytest tests -q` → 241 passed (PostgreSQL `store_dss_db` healthy), sau đó nạp lại dữ liệu giả lập. Ứng dụng chạy bằng `streamlit run app.py` (cổng 8501) và được mở bằng Playwright.

## Preserved (hành vi cũ không được vỡ)
| BHV | Hành vi | Kết quả | Bằng chứng đã chạy lại |
|-----|---------|--------|------------------------|
| — | Cả 4 plan có `preserved: []` (phase greenfield) | n/a | — |

Ghi chú: trong phase có hai thay đổi vào hành vi đã verify ở phase trước, đã cập nhật capability `location-data` BHV-07 (C4 `NOT NULL`) và rubric C4/C7/C8 theo slide 9; các test cũ vẫn pass trong 241 test.

## Truths
| Truth | Kết quả | Bằng chứng |
|-------|--------|----------|
| 01: Xem danh sách mặt bằng đọc từ PostgreSQL | pass | kind: unit, `tests/test_app.py::test_data_page_lists_every_site` |
| 01: Form P*, A* chặn ≤ 0, không phải số, app không dừng | pass | kind: unit, `test_invalid_p_star_shows_error_and_app_keeps_running`, `test_invalid_a_star_shows_error` |
| 01: Bảng độ lệch C1, C2 cạnh giá thuê, diện tích gốc | pass | kind: unit, `test_valid_needs_show_deviation_for_every_site` |
| 01: Xem/chỉnh ma trận AHP, thấy λmax, CI, CR; CR > 0,10 bị báo và chặn | pass (đổi cách) | kind: unit, `tests/test_ahp_input.py` (14), `test_inconsistent_edit_is_reverted_with_the_cause` và các test AHP khác; sửa sai thì báo nguyên nhân và trả bảng về ma trận hợp lệ trước đó |
| 01: Mất kết nối CSDL hiện lỗi, app không dừng | pass | kind: unit, `tests/test_db.py` (4), `test_lost_database_connection_shows_error_not_crash` |
| 02: [e2e] Nhập P*, A*, bấm chạy xếp hạng, thấy bảng và biểu đồ | pass | kind: e2e (Playwright MCP, không có file spec: dự án Python không có test runner Playwright), `docs/demo-backup/03..07*.png`; user xem và xác nhận "có vẻ ổn" |
| 02: Mỗi mặt bằng có điểm, hạng, ≥ 2 điểm mạnh và 2 điểm yếu khi đủ tiêu chí | pass | kind: unit, `tests/test_explanations.py` |
| 02: Giải thích nêu độ lệch giá, diện tích bằng câu có số cụ thể | pass | kind: unit, `test_price_deviation_sentence_has_the_real_numbers` |
| 02: Mặt bằng đầu có lý do và cảnh báo quyết định thuộc người dùng | pass | kind: unit, `test_top_site_has_a_reason_and_the_user_decision_warning` |
| 02: Lỗi đầu vào hoặc CR > 0,10 hiện thông báo, app không dừng | pass | kind: unit, `test_invalid_needs_block_the_ranking_with_a_message`, `test_ranking_is_blocked_when_the_saved_matrix_is_inconsistent` |
| 03: ≥ 3 kịch bản (trọng số và P*/A* theo mức % người dùng chỉnh, mặc định 20%, nêu mức thực nghiệm) | pass | kind: unit, `tests/test_sensitivity.py`, `test_sensitivity_pct_is_set_by_the_slider` |
| 03: Tính lại xếp hạng từng kịch bản và so với gốc | pass | kind: unit, `test_scenario_that_changes_nothing...`, `test_need_scenarios_rebuild_the_deviation_columns` |
| 03: Bảng chỉ ra mặt bằng đổi hạng và yếu tố gây ra | pass | kind: unit + manual, `test_sensitivity_shows_changes_of_one_scenario_chosen_by_dropdown`, ảnh `docs/demo-backup/08..12*.png` |
| 03: Kịch bản trọng số ghi rõ what-if, không phải AHP | pass | kind: unit, `test_defaults_have_at_least_three_scenarios...` |
| 04: README ghi đúng thứ tự docker compose rồi streamlit run app.py | pass | `README.md` (mục demo gộp vào đầu file theo lựa chọn của user) |
| 04: Sau khi image được kéo, demo chạy không cần internet | pass (kiểm gián tiếp) | kind: manual. Playwright chạy cả luồng: 136 yêu cầu, tất cả tới `localhost:8501`, không yêu cầu ra ngoài (đã gỡ favicon tải từ `fonts.gstatic.com`); `docker compose up -d --wait --pull never` dựng được (image `postgres:16-alpine` có sẵn). **Không tắt được mạng thật**, nên chưa chạy thử trên máy demo khi tắt mạng: [Inference] chưa chứng minh chạy được trên máy khác |
| 04: Toàn bộ test pass | pass | kind: unit, `pytest tests -q`: 241 passed |
| 04: Có schema.sql, dump dữ liệu, ảnh demo dự phòng | pass | `db/schema.sql`, `db/seed_demo.sql` (nạp được trong DB tạm), `docs/demo-backup/` 12 ảnh |
| 04: Không có mật khẩu hoặc dữ liệu cá nhân trong git | pass | tìm mật khẩu thật trong 204 file chưa gitignore: không có; `.env` gitignore; `.env.example` trống mật khẩu |

## Artifacts
| Path | Kết quả | Ghi chú |
|------|--------|-------|
| `app.py` | pass | chứa `streamlit` (router `st.navigation`) |
| `src/db.py` | pass | `get_connection` |
| `tests/test_app.py` | pass | AppTest |
| `src/explanations.py` | pass | `explain_site`, `explain_top` |
| `src/ui.py` | pass | chứa `render_result`, `render_sensitivity` |
| `tests/test_explanations.py` | pass | 11 test |
| `src/sensitivity.py` | pass | `run_scenarios`, `rank_changes` |
| `tests/test_sensitivity.py` | pass | 10 test |
| `README.md` | pass | chứa "docker compose up -d" và "streamlit run app.py"; mục demo ở đầu file, tài liệu gs-dev giữ nguyên bên dưới |
| `db/seed_demo.sql` | pass | dump 6 bảng dữ liệu giả lập |
| `docs/demo-backup/` | pass | 12 ảnh |

## Key links
| From → To | Kết quả | Ghi chú |
|-----------|--------|-------|
| `app.py` → `src/scoring.py` (độ lệch) | pass | qua `src/ui.py` (`from src.scoring import ...`, `load_decision_matrix`) |
| `app.py` → `src/ahp.py` | pass | `src/ui.py` import `ahp_weights`, `can_run_topsis` |
| `src/ui.py` → `src/topsis.py` | pass (gián tiếp) | qua `rank_with_weights` trong `src/run_ranking.py` gọi `topsis` (dùng chung với CLI) |
| `src/ui.py` → `src/explanations.py` | pass | `explain_site`, `explain_top` |
| `src/ui.py` → `src/sensitivity.py` | pass | `run_scenarios`, `default_scenarios` |
| `README.md` → `docker-compose.yml` | pass | lệnh `docker compose` |
| `README.md` → `app.py` | pass | lệnh `streamlit run app.py` |

## Bao phủ requirement
| REQ-ID | Kết quả | SUMMARY sở hữu |
|--------|--------|---------------|
| REQ-UI-01 | pass | 01, 02 |
| REQ-EXPLAIN-01 | pass | 02 |
| REQ-SENSITIVITY-01 | pass | 03 |
| REQ-OFFLINE-01 | pass (offline kiểm gián tiếp) | 04 |

## Gaps
Không có gap chặn. Một rủi ro còn lại, không đóng trong phase này:
- [ ] Chạy thử toàn bộ khi **không có mạng** trên máy demo hoặc bản clone sạch theo `README.md` (Task 3 của `demo-app-04`), rồi ghi kết quả vào `demo-app-STATE.md` và gỡ `BLK-03`. Có thể làm bất cứ lúc nào; chưa làm vì agent không tắt được mạng.
