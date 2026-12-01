# State — Phase `store-location`

## Hiện tại (Current)

| Field | Giá trị |
|-------|-------|
| **Trạng thái phase** | `done` |
| **Bước tiếp theo** | `—` (phase đã `done`; tiếp tục `decision-engine`) |
| **Cập nhật lần cuối** | `2026-11-26` |

## Trạng thái plan

| Plan ID | File | Wave | Autonomous | Trạng thái | SUMMARY |
|---------|------|------|------------|--------|---------|
| `store-location-01` | `.planning/phases/store-location/store-location-01-PLAN.md` | 1 | false | `done` | `store-location-01-SUMMARY.md` (review-exec pass 2026-11-26) |
| `store-location-02` | `.planning/phases/store-location/store-location-02-PLAN.md` | 2 | true | `done` | `store-location-02-SUMMARY.md` (review-exec pass 2026-11-26) |
## Bao phủ requirement (Requirement coverage)

| Requirement | Plan sở hữu | Trạng thái |
|-------------|-----------------|--------|
| `REQ-DATA-01` | `store-location-01`, `store-location-02` | `planned` |
| `REQ-CRITERIA-01` | `store-location-01` | `planned` |

## Nhật ký quyết định (Decisions log)

| Ngày | Plan | Quyết định | Lựa chọn | Ghi chú |
|------|------|----------|--------|-------|
| `2026-10-22` | — | Phase đầu tiên | `store-location`, thứ tự 1, không phụ thuộc | User xác nhận |
| `2026-10-22` | — | Stack demo | `Python + Streamlit + Pandas + NumPy + Plotly` | User xác nhận |
| `2026-10-22` | — | Granularity của plan | `Cho phép chia nhiều plan nhỏ` | User yêu cầu nới rộng số lượng plan |
| `2026-10-22` | — | Phạm vi địa lý | `10–20 mặt bằng tại khu vực Cầu Giấy, Hà Nội` | Phải xác minh ranh giới khảo sát hiện hành; không trộn khu vực chỉ để đủ dữ liệu |
| `2026-10-22` | — | Trọng tâm chất lượng | `Dữ liệu và thuật toán` | UI giữ gọn, ưu tiên truy vết nguồn và kiểm chứng AHP–TOPSIS |
| `2026-10-22` | — | Yêu cầu giảng viên | `Chưa có yêu cầu riêng` | Bám đề cương hiện tại cho đến khi có cập nhật |
| `2026-11-24` | — | Giá thuê và diện tích theo phản biện giảng viên | `Độ lệch hai phía d = |x − p| / p, tiêu chí chi phí, không lọc cứng, AHP 8 tiêu chí` | Phần thuật toán chuyển sang `decision-engine` (xem `decision-engine-DESIGN.md`); phase này giữ dữ liệu gốc giá thuê và diện tích |
| `2026-11-24` | — | Đồng bộ slide roadmap (Google Docs) và thiết kế CSDL | `Slide 4–7, 10–12, 19–21 và phản biện đã sửa theo độ lệch hai phía; ERD: NGUOI_DUNG bỏ ngan_sach_max/dien_tich_min, BO_UU_TIEN thêm gia_mong_muon/dien_tich_mong_muon` | Dữ liệu giả lập: data/locations_synthetic.csv (SYNTHETIC, không phải dữ liệu thật) |
| `2026-11-24` | — | Tách phase | `store-location` (CSDL, tiêu chí, dữ liệu) / `decision-engine` (thứ tự 2) / `demo-app` (thứ tự 3) | User chọn "3 phase" và xác nhận slug, thứ tự, phụ thuộc |
| `2026-11-24` | — | CSDL demo | `Giữ ERD 10 bảng; PostgreSQL chạy bằng Docker Compose; offline = server cục bộ + dump + demo dự phòng` | User chọn PostgreSQL và Docker; CSV/SQLite/MySQL bị loại; xem `store-location-DESIGN.md`; thay quyết định "CSV vs ERD" còn mở trước đó |
| `2026-11-25` | — | Cách tính C3 và C6 | `C6 = số tiện ích (mọi loai_ti) trong 500 m, tiêu chí lợi ích, cùng cách đếm với C5; C3 = dan_so / dien_tich_km2 theo phường (bỏ đếm chung cư); 5 lợi ích (C3, C4, C6, C7, C8) và 3 chi phí (C1, C2, C5)` | User chấp nhận đề xuất; đã sửa Google Doc (slide 6, 7, 9, 12, 13, công thức SAW) và .planning; thay Q7 và Q9 của plan 01 |
| `2026-11-25` | — | Dữ liệu giả lập | `Bỏ CSV giả lập cũ (data/locations_synthetic.csv); sinh dữ liệu giả lập thẳng vào PostgreSQL theo ERD ngay sau khi dựng DB và bộ nạp (plan store-location-02), đánh dấu SYNTHETIC; dữ liệu thật thu sau ở plan 03 và 04` | User xác nhận "CSV giả lập cũ" không đạt tiêu chuẩn và "hiện chưa có dữ liệu thật, thế nên tôi mới bảo bạn làm giả lập trước"; thay Q10 của plan 01; thay lựa chọn "cuối phase" ghi nhầm trước đó |
| `2026-11-25` | — | Dữ liệu thật dời sang phase cuối | `Tạo phase real-data (thứ tự 4, phụ thuộc demo-app) chứa thu thập, nạp, khóa dữ liệu thật và chạy lại xếp hạng/demo; store-location chỉ còn plan 01 và 02` | User: "dữ liệu thật chỉ được nạp vào lúc cuối cùng, code logic và giao diện sẽ được chạy trước với dữ liệu giả lập trên các bảng"; chuyển BLK-01 sang real-data; REQ-DATA-01 thu hẹp |
| `2026-11-26` | 01 | Q1 nguồn | `mat_bang.nguon_url` và `ngay_thu_thap` cho phép NULL | User chọn "Cho phép NULL" (khác đề xuất NOT NULL); bộ nạp (store-location-02) phải kiểm bắt buộc có nguồn và ngày khi nạp, dữ liệu giả lập vẫn điền `SYNTHETIC:` |
| `2026-11-26` | 01 | Q2 ty_so_cr | `bo_uu_tien.ty_so_cr` cho phép NULL đến khi tính AHP | User chọn theo đề xuất |
| `2026-11-26` | 01 | Q3 CHECK | Áp dụng đủ: `gia_mong_muon > 0`, `dien_tich_mong_muon > 0`, `gia_thue_tr > 0`, `dien_tich_m2 > 0`, `0 < trong_so_w < 1` | User chọn theo đề xuất; kiểm bằng `db/check_constraints.sql` |
| `2026-11-26` | 01 | Q4 ten_mat_bang | Thêm cột `mat_bang.ten_mat_bang` | User chọn theo đề xuất (thay đổi nhỏ ngoài ERD ảnh) |
| `2026-11-26` | 01 | Q5 ma trận AHP | Thêm bảng `so_sanh_cap` (bảng thứ 11, ngoài ERD 10 bảng) để lưu ma trận so sánh cặp | User chọn phương án C (khác đề xuất B); số bảng kỳ vọng ở kiểm tra Task 3 là 11; `decision-engine-02` cần lưu/đọc ma trận ở bảng này (cập nhật plan đó khi execute) |
| `2026-11-26` | 01 | Q6 driver | `psycopg 3` | User chọn theo đề xuất; [Unverified] chưa kiểm cài trên Python 3.13 |
| `2026-11-26` | 02 | Dữ liệu giả lập, xóa CSV cũ | Dữ liệu giả lập 16 mặt bằng (seed 2026) hợp lý; đã xóa `data/locations_synthetic.csv` | User xác nhận "Hợp lý, xóa CSV cũ"; file chưa commit nên không khôi phục từ git; CSDL đang có 16 mặt bằng `SYNTHETIC:` |
| `2026-11-26` | 02 | Commit giao dịch | Thêm `commit_if_needed(conn)` sau giao dịch ghi; `demo-app-01`, `demo-app-02`, `decision-engine-02` sửa theo | Lỗi tìm ra khi kiểm chứng: psycopg 3 coi `conn.transaction()` là savepoint nếu đã có giao dịch ngầm; user duyệt lại 3 plan |
| `2026-11-26` | 01 | Q8 C4 | C4 quy đổi điểm 1–5 theo rubric (ngưỡng agent đề xuất ở Task 3, nhóm duyệt); C7, C8 cũng quy đổi 1–5 | User: "Làm theo kế hoạch đã nêu"; theo `store-location-DESIGN.md` dòng 24 (C4, C7, C8 quy đổi theo rubric) |

## Blocker & setup cần user

| ID | Loại | Mô tả | Đang chờ gì | Tín hiệu để gỡ chặn |
|----|------|-------------|------------|----------------|
| `BLK-03` | `setup` | `[Unverified] Chưa xác nhận Docker (Docker Desktop hoặc tương đương) chạy được trên máy các thành viên và máy dùng để demo.` | `Từng thành viên chạy thử docker compose với image PostgreSQL` | `Có ít nhất máy demo chạy được PostgreSQL bằng Docker, hoặc đã chốt phương án dự phòng` |

(`BLK-02` — ma trận AHP — đã chuyển sang `decision-engine-STATE.md`.)

## Verification (Kiểm chứng)

| must_haves pass? | Verify lần cuối | Gap / fix plan |
|------------------|-------------|------------------|
| — | — | — |

## Context cho lượt agent tiếp theo

```text
Active: store-location
Read: .planning/PROJECT.md, .planning/phases/store-location/store-location-REQUIREMENTS.md, store-location-SPEC.md (đã chốt, đọc trước khi plan), store-location-DESIGN.md (đã chốt PostgreSQL + Docker + ERD 10 bảng, task phải theo), store-location-STATE.md này
Do: 2 PLAN (01 quyết định + schema/Docker, 02 bộ nạp CSV + dữ liệu giả lập). PLAN 01 đã được user duyệt (trước các sửa C3/C6/Q10: cần user xem lại nếu muốn); chạy /gs:review-plan trên store-location-02-PLAN.md rồi báo user. 7 Câu hỏi còn mở của DESIGN (Q1–Q6, Q8) nằm ở 2 task checkpoint:decision của plan 01 (gom theo chủ đề, mỗi câu có ô quyết định riêng); Q7 (C3), Q9 (C6), Q10 (dữ liệu giả lập) đã chốt 2026-11-25. Plan 02 gồm bộ nạp CSV và sinh dữ liệu giả lập (SYNTHETIC); thu thập, nạp và khóa dữ liệu thật đã chuyển sang phase `real-data` (chạy lúc cuối cùng). Hai phase mới tách ra (decision-engine, demo-app) đã có REQUIREMENTS + SPEC + STATE; mỗi phase tự chạy plan-phase.
Avoid: Không quay lại CSV làm nguồn chính và không đổi hệ quản trị (người dùng chọn PostgreSQL + Docker). Không sửa ERD ngoài 10 bảng khi chưa hỏi. Không trộn khu vực chỉ để đủ dữ liệu; không dùng dữ liệu synthetic làm dữ liệu thật. BLK-01 (dữ liệu pilot) đã chuyển sang phase real-data; BLK-03 (Docker) cần xác nhận trước khi plan 01 chạy xong.
```
