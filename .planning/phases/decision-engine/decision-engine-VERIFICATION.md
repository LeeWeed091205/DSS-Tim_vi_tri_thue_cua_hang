# Verification Phase decision-engine

**Ngày:** 2026-11-30
**Kết quả:** pass (kèm 3 điều kiện mở, xem mục Gaps)

Chạy thật 2026-11-30: `pytest tests -q` → 149 passed, chạy sau khi đổi mốc rubric C4/C7 theo slide 9 (PostgreSQL `store_dss_db` healthy), rồi `python -m src.synthetic_data load` nạp lại 16 mặt bằng giả lập.

## Preserved (hành vi cũ không được vỡ)
| BHV | Hành vi | Kết quả | Bằng chứng đã chạy lại |
|-----|---------|--------|------------------------|
| — | Cả 3 plan có `preserved: []` (phase greenfield) | n/a | — |

## Truths
| Truth | Kết quả | Bằng chứng |
|-------|--------|----------|
| 01: d(x,p) = abs(x−p)/p, d=0 khi đúng nhu cầu, đối xứng | pass | kind: unit, `tests/test_scoring.py` |
| 01: p ≤ 0 hoặc không phải số bị chặn có thông báo | pass | kind: unit, `tests/test_scoring.py` |
| 01: TOPSIS đúng chiều (C1,C2,C5 chi phí; còn lại lợi ích), điểm trong [0,1] | pass | kind: unit, `tests/test_topsis.py` |
| 01: cột hằng số, D⁺+D⁻=0, 1 mặt bằng không chia cho 0 | pass | kind: unit, `tests/test_topsis.py` |
| 01: TOPSIS khớp bộ đối chiếu tính tay | pass | kind: unit, `tests/fixtures/topsis_reference.json` (ghi trong SUMMARY 01) |
| 02: ma trận 8×8 cho trọng số dương, tổng 1, hiển thị λmax, CI, CR (RI=1,41) | pass | kind: unit, `tests/test_ahp.py` (21 test) |
| 02: chỉ chạy TOPSIS khi CR ≤ 0,10, CR cao báo "Ma trận chưa nhất quán" | pass | kind: unit, `tests/test_ahp.py`; `run_ranking` từ chối CR>0,10 (`tests/test_criteria_query.py`) |
| 02: ma trận mặc định CR ≤ 0,10 và ghi rõ nguồn | pass | `docs/ahp-survey.md`: mô phỏng nội bộ, CR = 0,0123 |
| 02: lưu trọng số, CR vào `trong_so`, `bo_uu_tien.ty_so_cr` | pass | kind: unit, `tests/test_weights_store.py` (17 test, đọc lại bằng kết nối thứ hai) |
| 03: truy vấn C1–C8 cho mọi mặt bằng, C1/C2 là độ lệch, cột gốc giữ nguyên | pass | kind: unit, `tests/test_criteria_query.py` (39 test) |
| 03: chạy trọn luồng độ lệch → AHP → TOPSIS trên CSDL ra thứ hạng | pass | `python -m src.run_ranking --ma-bo 1`: 16 mặt bằng, hạng 1 = "giả lập 05" (C = 0,7465) |
| 03: thứ hạng khớp đối chiếu trên ≥ 3 mặt bằng | pass (khác cách) | tính lại độc lập bằng Decimal, 3 mặt bằng chi tiết, 16/16 hạng trùng, sai số 2,53e-16 (`docs/validation.md`); **không phải Excel/tay** như chữ trong PLAN, script nằm ngoài repo |
| 03: P*, A* mặc định tạm do user chốt | pass | P* = 25, A* = 120 (Decisions log 2026-11-30) |

Không có truth `[e2e]` trong phase này.

## Artifacts
| Path | Kết quả | Ghi chú |
|------|--------|-------|
| `src/scoring.py` | pass | `deviation`, `build_matrix` |
| `src/topsis.py` | pass | `topsis` |
| `tests/fixtures/topsis_reference.json` | pass | tồn tại, được `test_topsis.py` đọc |
| `src/ahp.py` | pass | `ahp_weights`, `consistency_ratio`, `aggregate_matrices`, `can_run_topsis` |
| `src/weights_store.py` | pass | `save_weights`, `load_matrix` |
| `data/ahp/default_matrix.csv` | pass | 8×8, thứ tự C1..C8 |
| `docs/ahp-survey.md` | pass | nguồn, cách tổng hợp, CR |
| `src/criteria_query.py` | pass | `load_decision_matrix` |
| `src/run_ranking.py` | pass | CLI; tự tạo bộ ưu tiên `SYNTHETIC:` khi thiếu `ma_bo` |
| `docs/validation.md` | pass | kết quả kiểm chứng, P*/A* |

## Key links
| From → To | Kết quả | Ghi chú |
|-----------|--------|-------|
| `tests/test_topsis.py` → `src/scoring.py` | pass | import `build_matrix` |
| `tests/test_topsis.py` → `topsis_reference.json` | pass | đọc `REF` |
| `src/weights_store.py` → `db/schema.sql` | pass | ghi `trong_so`, `ty_so_cr`, `so_sanh_cap` |
| `data/ahp/default_matrix.csv` → `src/ahp.py` | pass | qua `run_ranking.weights_from_matrix` đọc CSV rồi `ahp_weights` |
| `src/run_ranking.py` → `src/topsis.py` | pass | `from src.topsis import topsis` |
| `src/criteria_query.py` → `docs/data-dictionary.md` | pass | rubric C3–C8 theo tài liệu (đọc mã, không có test tự động cho liên kết tài liệu) |

## Bao phủ requirement
| REQ-ID | Kết quả | SUMMARY sở hữu |
|--------|--------|---------------|
| REQ-NEED-01 | pass | 01, 03 |
| REQ-AHP-01 | pass | 02, 03 |
| REQ-TOPSIS-01 | pass | 01, 03 |

## Gaps
Không có gap chặn phase. Hai điều kiện mở, đã ghi nhận, không làm hỏng truth nào:
- [x] Giảng viên xác nhận giá thuê hai phía: user báo đã xác nhận (2026-11-30), chưa có văn bản.
- [ ] Nhóm chưa duyệt ma trận AHP mô phỏng. Rubric C4/C7/C8 đã khớp slide 9 của báo cáo (2026-11-30); chỉ cách trung bình ba thành phần C8 và điểm chính chủ 5/2 là quy ước của nhóm, đã ghi vào báo cáo.
- [ ] `purge_synthetic` chưa xóa bộ ưu tiên/người dùng `SYNTHETIC:`; `real-data-03` phải dọn.
