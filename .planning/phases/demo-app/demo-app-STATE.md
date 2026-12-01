# State — Phase `demo-app`

## Hiện tại (Current)

| Field | Giá trị |
|-------|-------|
| **Trạng thái phase** | `done` |
| **Bước tiếp theo** | `/gs:execute .planning/phases/real-data/real-data-01-PLAN.md` (phase `real-data`, chạy cuối; có dữ liệu Cầu Giấy 8 bản ghi tạm chấp nhận, đối thủ/tiện ích đang pending) |
| **Cập nhật lần cuối** | `2026-12-01` |

## Trạng thái plan

| Plan ID | File | Wave | Autonomous | Trạng thái | SUMMARY |
|---------|------|------|------------|--------|---------|
| `demo-app-01` | `.planning/phases/demo-app/demo-app-01-PLAN.md` | 1 | true | `done` | [SUMMARY](demo-app-01-SUMMARY.md) |
| `demo-app-02` | `.planning/phases/demo-app/demo-app-02-PLAN.md` | 2 | true | `done` | [SUMMARY](demo-app-02-SUMMARY.md) |
| `demo-app-03` | `.planning/phases/demo-app/demo-app-03-PLAN.md` | 3 | true | `done` | [SUMMARY](demo-app-03-SUMMARY.md) |
| `demo-app-04` | `.planning/phases/demo-app/demo-app-04-PLAN.md` | 4 | false | `done` | [SUMMARY](demo-app-04-SUMMARY.md) — Task 3 mới làm một phần (còn chạy thử không mạng, BLK-03) |

## Bao phủ requirement (Requirement coverage)

| Requirement | Plan sở hữu | Trạng thái |
|-------------|-----------------|--------|
| `REQ-UI-01` | `demo-app-01`, `demo-app-02` | `done` |
| `REQ-EXPLAIN-01` | `demo-app-02` | `done` |
| `REQ-SENSITIVITY-01` | `demo-app-03` | `done` |
| `REQ-OFFLINE-01` | `demo-app-04` | `done` (offline kiểm gián tiếp, xem BLK-03) |

## Nhật ký quyết định (Decisions log)

| Ngày | Plan | Quyết định | Lựa chọn | Ghi chú |
|------|------|----------|--------|-------|
| `2026-11-24` | — | Tách phase từ `store-location` | `demo-app`, thứ tự 3, phụ thuộc `decision-engine` | User xác nhận qua AskUserQuestion |
| `2026-12-01` | 01 | Cấu trúc giao diện | Menu thanh bên (Danh sách bộ, Dữ liệu dùng chung); danh sách bộ dạng thẻ, bấm thẻ vào màn thông tin của bộ (tab Nhu cầu, AHP, Kết quả); thêm bộ bằng hộp thoại (Tên bộ, P*, A*, gán người dùng chung); P*, A* lưu theo bộ; bảng ma trận AHP sửa trực tiếp, sửa sai thì trả về giá trị hợp lệ trước đó; theme tối | User yêu cầu qua chat 2026-12-01; PLAN 02 và 03 sửa chữ cho khớp (plan_fix): tab Kết quả và Độ nhạy nằm trong màn thông tin của bộ, tính xếp hạng bằng trọng số trong st.session_state, không gọi run_ranking, bỏ `set_needs` trong src/db.py |
| `2026-12-01` | — | Chốt verify phase demo-app | Pass, giữ BLK-03 mở | User yêu cầu "làm nốt verification" dù chưa chạy thử thật khi tắt mạng; agent đã kiểm gián tiếp (136 yêu cầu chỉ tới localhost, docker `--pull never`). README demo gộp vào đầu `README.md` theo lựa chọn của user |
| `2026-12-01` | 04 | Dạng demo dự phòng (Điểm còn mở của SPEC) | Ảnh chụp các bước chính lưu trong `docs/demo-backup/` (không dùng video) | User chọn qua AskUserQuestion; nhẹ cho repo, agent chụp từ app đang chạy; hệ quả: kém sinh động hơn video |
| `2026-12-01` | 01 | C4 bắt buộc | `mat_bang.luot_qua_lai_gio` NOT NULL trong CSDL và bộ nạp | User yêu cầu; ảnh hưởng real-data (mọi mặt bằng thật phải có C4); capability location-data BHV-07 |
| `2026-11-24` | — | CSDL và cách chạy offline | `PostgreSQL chạy bằng Docker Compose; schema.sql + seed.sql; dump và ảnh/video demo dự phòng` | User chọn PostgreSQL, Docker, và phương án "server cục bộ + dump + demo dự phòng"; REQ-OFFLINE-01 đã sửa; xem `store-location-DESIGN.md` |

## Blocker & setup cần user

| ID | Loại | Mô tả | Đang chờ gì | Tín hiệu để gỡ chặn |
|----|------|-------------|------------|----------------|
| `BLK-03` | `demo-machine` | `Docker và chạy offline mới kiểm trên máy dev này (gián tiếp: luồng chỉ gọi localhost, Docker dựng được với --pull never); chưa chạy thử thật khi tắt mạng trên máy demo.` | `Nhóm chạy thử theo README.md trên máy demo hoặc bản clone sạch khi tắt mạng` | `Ghi kết quả vào STATE này và gỡ BLK-03` |

## Verification (Kiểm chứng)

| must_haves pass? | Verify lần cuối | Gap / fix plan |
|------------------|-------------|------------------|
| pass | 2026-12-01 | [VERIFICATION](demo-app-VERIFICATION.md): không có gap chặn; rủi ro còn lại là chạy thử thật khi tắt mạng trên máy demo (BLK-03) |

## Context cho lượt agent tiếp theo

```text
Active: demo-app
Read: .planning/PROJECT.md, .planning/phases/demo-app/demo-app-REQUIREMENTS.md, demo-app-SPEC.md (đã chốt, đọc trước khi plan), demo-app-STATE.md này; đọc thêm store-location-DESIGN.md (PostgreSQL + Docker) và decision-engine-DESIGN.md (độ lệch hai phía)
Do: Chạy @gs-dev/workflows/plan-phase.md demo-app; dùng bảng "Gợi ý chia plan" trong REQUIREMENTS (4 plan). Chưa execute trước khi decision-engine có hàm độ lệch/AHP/TOPSIS (plan 01 có thể làm với kết quả giả).
Avoid: Không quay lại lọc cứng; không đưa giá thuê/diện tích về "càng rẻ/càng lớn càng tốt"; không để demo phụ thuộc internet (kéo image Docker trước); không đổi sang bài toán nhà trọ.
```
