# Template {phase}-STATE.md

Copy sang `.planning/phases/{phase}/{phase}-STATE.md` qua `@gs-dev/workflows/explore-requirement.md` (Mode tạo phase mới) — dùng cho mọi phase, kể cả phase đầu tiên (init.md không tạo phase).
Cập nhật qua `@gs-dev/workflows/update-state.md`.

File này là **nguồn thật** cho trạng thái chi tiết của 1 phase — tách ra khỏi `STATE.md` global (giờ chỉ còn dashboard tóm tắt) để nhiều người làm phase khác nhau không đụng cùng file.

# State — Phase `{phase}`

## Hiện tại (Current)

| Field | Giá trị |
|-------|-------|
| **Trạng thái phase** | `not_started` |
| **Bước tiếp theo** | `[vd @gs-dev/workflows/plan-phase.md {phase}]` |
| **Cập nhật lần cuối** | `[YYYY-MM-DD]` |

Trạng thái phase: `not_started` | `planning` | `reviewing` | `executing` | `verifying` | `done` | `blocked`

## Trạng thái plan

| Plan ID | File | Wave | Autonomous | Trạng thái | SUMMARY |
|---------|------|------|------------|--------|---------|
| — | — | — | — | — | — |

Trạng thái plan: `todo` | `reviewed` | `in_progress` | `checkpoint` | `done` | `failed`

## Bao phủ requirement (Requirement coverage)

| Requirement | Plan sở hữu | Trạng thái |
|-------------|-----------------|--------|
| `REQ-…` | — | `unmapped` |

Coverage: `unmapped` | `planned` | `done` | `gap`

## Nhật ký quyết định (Decisions log)

| Ngày | Plan | Quyết định | Lựa chọn | Ghi chú |
|------|------|----------|--------|-------|
| — | — | — | — | — |

## Blocker & setup cần user

| ID | Loại | Mô tả | Đang chờ gì | Tín hiệu để gỡ chặn |
|----|------|-------------|------------|----------------|
| — | — | — | — | — |

## Verification (Kiểm chứng)

| must_haves pass? | Verify lần cuối | Gap / fix plan |
|------------------|-------------|------------------|
| — | — | — |

## Context cho lượt agent tiếp theo

```
Active: {phase}
Read: .planning/PROJECT.md, .planning/phases/{phase}/{phase}-REQUIREMENTS.md, {phase}-STATE.md này
Do: [bước @gs-dev/workflows/… tiếp theo]
Avoid: [cạm bẫy cần tránh]
```

## Quy tắc ghi (team nhiều người)

File này do đúng 1 người/1 phase sở hữu. Sau mỗi lần ghi, đồng bộ lại đúng 1 dòng tương ứng trong `.planning/STATE.md` (dashboard global) — xem `@gs-dev/workflows/update-state.md`.
