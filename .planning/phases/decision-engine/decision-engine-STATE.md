# State — Phase `decision-engine`

## Hiện tại (Current)

| Field | Giá trị |
|-------|-------|
| **Trạng thái phase** | `done` |
| **Bước tiếp theo** | `/gs:execute .planning/phases/demo-app/demo-app-01-PLAN.md` |
| **Cập nhật lần cuối** | `2026-11-30` |

## Trạng thái plan

| Plan ID | File | Wave | Autonomous | Trạng thái | SUMMARY |
|---------|------|------|------------|--------|---------|
| `decision-engine-01` | `.planning/phases/decision-engine/decision-engine-01-PLAN.md` | 1 | false | `done` | [SUMMARY](decision-engine-01-SUMMARY.md) |
| `decision-engine-02` | `.planning/phases/decision-engine/decision-engine-02-PLAN.md` | 1 | false | `done` | [SUMMARY](decision-engine-02-SUMMARY.md) |
| `decision-engine-03` | `.planning/phases/decision-engine/decision-engine-03-PLAN.md` | 2 | false | `done` | [SUMMARY](decision-engine-03-SUMMARY.md) |

## Bao phủ requirement (Requirement coverage)

| Requirement | Plan sở hữu | Trạng thái |
|-------------|-----------------|--------|
| `REQ-NEED-01` | `decision-engine-01`, `decision-engine-03` | `done` |
| `REQ-AHP-01` | `decision-engine-02`, `decision-engine-03` | `done` |
| `REQ-TOPSIS-01` | `decision-engine-01`, `decision-engine-03` | `done` |

## Nhật ký quyết định (Decisions log)

| Ngày | Plan | Quyết định | Lựa chọn | Ghi chú |
|------|------|----------|--------|-------|
| `2026-11-24` | — | Tách phase từ `store-location` | `decision-engine`, thứ tự 2, phụ thuộc `store-location` | User xác nhận qua AskUserQuestion |
| `2026-11-26` | 01 | A⁺/A⁻ cho hai cột độ lệch | Option A: min/max của từng cột sau chuẩn hóa và nhân trọng số (chuẩn TOPSIS) | User chọn theo đề xuất; dễ đối chiếu Excel; điểm không so sánh trực tiếp giữa các lần đổi P*/A* |
| `2026-11-26` | 01 | Giá thuê hai phía hay một phía | Giữ hai phía `d = abs(x − p) / p`, **giảng viên đã xác nhận (user báo 2026-11-30)** | User chọn Option 3 (khuyến nghị); giảng viên xác nhận do user báo trong chat, chưa có văn bản kèm theo. Dự phòng một phía `max(0, x − p) / p` vẫn nằm ở `src/scoring.py` nếu cần đổi |
| `2026-11-30` | 03 | P*, A* mặc định (Câu hỏi mở số 1 của DESIGN) | P* = 25 triệu/tháng, A* = 120 m², điền sẵn trên form, người dùng nhập đè được | User nhấn mạnh P*, A* là do người dùng nhập tay; mặc định chỉ là giá trị khởi tạo ô nhập, tạm theo dữ liệu giả lập (trung vị 27,7 / 134,5), chốt lại ở real-data-03 |
| `2026-11-24` | — | Giá thuê và diện tích theo phản biện giảng viên | `Độ lệch hai phía d = |x − p| / p, tiêu chí chi phí, không lọc cứng, AHP 8 tiêu chí` | Chuyển nguyên từ phase gốc; xem `decision-engine-DESIGN.md`; phương án một phía cho giá thuê giữ làm dự phòng |

## Blocker & setup cần user

| ID | Loại | Mô tả | Đang chờ gì | Tín hiệu để gỡ chặn |
|----|------|-------------|------------|----------------|
| `BLK-02` | `AHP-input` | `Đã gỡ 2026-11-28: ma trận mô phỏng nội bộ, CR = 0,0123 (docs/ahp-survey.md). Thay bằng ma trận khảo sát nếu nhóm thu được.` | `—` | `Đã gỡ` |

## Verification (Kiểm chứng)

| must_haves pass? | Verify lần cuối | Gap / fix plan |
|------------------|-------------|------------------|
| pass | 2026-11-30 | [VERIFICATION](decision-engine-VERIFICATION.md): không có gap chặn; 2 điều kiện mở (ma trận AHP mô phỏng chờ nhóm duyệt; `real-data-03` dọn bộ ưu tiên `SYNTHETIC:`) |

## Context cho lượt agent tiếp theo

```text
Active: decision-engine
Read: .planning/PROJECT.md, .planning/phases/decision-engine/decision-engine-REQUIREMENTS.md, decision-engine-SPEC.md (đã chốt, đọc trước khi plan), decision-engine-DESIGN.md (đã chốt độ lệch hai phía, task phải theo), decision-engine-STATE.md này
Do: Chạy @gs-dev/workflows/plan-phase.md decision-engine; dùng bảng "Gợi ý chia plan" trong REQUIREMENTS (3 plan). Mỗi Câu hỏi còn mở trong DESIGN phải thành task checkpoint:decision (A⁺/A⁻ ở decision-engine-01, P*/A* mặc định ở decision-engine-03).
Avoid: Không quay lại lọc cứng (giảng viên đã loại) và không đưa giá thuê/diện tích về "càng rẻ/càng lớn càng tốt". Phụ thuộc `store-location-01` (schema, tiêu chí) trước khi plan 01, 02 chạy; plan 03 chạy trên dữ liệu giả lập đúng ERD có sẵn sau `store-location-02` (dữ liệu thật chỉ nạp ở phase `real-data` lúc cuối; P*/A* chốt ở plan 03 chỉ là tạm). BLK-02 (ma trận AHP) cần nhóm xử lý trước plan 02.
```
