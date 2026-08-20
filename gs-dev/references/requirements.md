# Template {phase}-REQUIREMENTS.md

Copy sang `.planning/phases/{phase}/{phase}-REQUIREMENTS.md` qua `@gs-dev/workflows/explore-requirement.md` (Mode tạo phase mới) — dùng cho mọi phase, kể cả phase đầu tiên (init.md không tạo phase).

File này chứa toàn bộ nội dung chi tiết của 1 phase — tách ra khỏi `ROADMAP.md` (giờ chỉ còn Phase Index) để nhiều người làm phase khác nhau không đụng cùng file.

Mỗi `REQ-*` phải xuất hiện trong ≥1 plan `requirements:`.

# Requirements — Phase `{phase}`

**Mục tiêu:** `[…]`
**Phụ thuộc:** `[— hoặc slug phase khác, vd: foundation]`

## Requirements (Yêu cầu)

| ID | Requirement | Acceptance (tiêu chí đạt) | Priority |
|----|-------------|------------|----------|
| `REQ-[AREA]-01` | `[…]` | `[Kiểm tra quan sát được]` | P0 |

## Gợi ý chia plan (Suggested plan slices)

| Gợi ý plan | Bao phủ | Wave | Ghi chú |
|-----------|--------|------|-------|
| `{phase}-01` | `[REQ-…]` | 1 | |
| `{phase}-02` | `[REQ-…]` | 2 | `depends_on: ["{phase}-01"]` |

## Phase must-haves (khởi tạo)

    truths: []
    artifacts: []
    key_links: []

## Quy tắc bao phủ (Coverage rule)

Trước khi kết thúc plan-phase:

- [ ] Mọi `REQ-*` của phase đều nằm trên ≥1 PLAN
- [ ] Không PLAN nào dùng `REQ-*` chưa biết
- [ ] Mục P0 không bị hoãn mà không sửa file này

## Quy tắc ghi (team nhiều người)

`Phụ thuộc` khai bằng **slug** phase khác (không phải số) — ổn định tuyệt đối, không đổi khi thêm/xoá phase khác. File này do đúng 1 người/1 phase sở hữu — phase khác chạy song song không đụng file này.
