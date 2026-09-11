# Template STATE.md

Copy sang `.planning/STATE.md` qua `@gs-dev/workflows/init.md`.
Cập nhật qua `@gs-dev/workflows/update-state.md`.

File này là **dashboard tổng hợp** — 1 dòng/phase, best-effort/derived. Nguồn thật của từng phase là `.planning/phases/{phase}/{phase}-STATE.md` — xem `@gs-dev/references/phase-state.md`.

# State (Dashboard)

## Tiến độ theo phase

| Phase | Trạng thái | Next action tóm tắt | Blocker tóm tắt |
|-------|--------|------------|----------|
| `foundation` | `not_started` | — | — |

Trạng thái phase: `not_started` | `planning` | `reviewing` | `executing` | `verifying` | `done` | `blocked`

## Lịch sử phase (đã done)

Phase `done` rời khỏi bảng trên, xuống đây — 1 dòng, không còn Next action/Blocker. Mục đích: bảng "Tiến độ theo phase" chỉ còn phase đang sống, đọc được ở mọi kích cỡ project. Thư mục phase **không bị di chuyển** (xem `@gs-dev/workflows/archive-phase.md`).

| Phase | Ngày done | Verification | Thư mục |
|-------|-----------|--------------|---------|
| `[slug]` | `[YYYY-MM-DD]` | `[{phase}-VERIFICATION.md: pass]` | `.planning/phases/[slug]/` |

Phase quay lại trạng thái khác `done` (gap phát hiện muộn, rollback) → xoá dòng ở đây, thêm lại vào bảng "Tiến độ theo phase" với trạng thái mới.

## Changes (lane nhẹ)

Việc nhỏ làm qua `@gs-dev/workflows/quick-change.md` — không thuộc phase nào, không có dòng trong ROADMAP. Bảng để trống khi chưa có change nào.

| Change | Kind | Capability | Trạng thái | Ghi chú |
|--------|------|-----------|--------|-------|
| `[slug]` | `add`/`modify`/`remove` | `[slug cap]` | `draft` | — |

Trạng thái change: `draft` | `confirmed` | `in_progress` | `done` | `failed` | `graduated`
Nguồn thật của 1 change là `.planning/changes/{change}/{change}-CHANGE.md` — bảng này là tóm tắt, ghi trực tiếp bởi `quick-change.md` (không qua `update-state.md`).

## Quy tắc ghi (team nhiều người)

- Không có khái niệm "Active phase" chung — nhiều phase có thể active song song, mỗi phase tự quản lý qua `{phase}-STATE.md` riêng của nó.
- Mỗi lần `@gs-dev/workflows/update-state.md` chạy cho 1 phase: ghi chi tiết vào `{phase}-STATE.md` của đúng phase đó trước, rồi đồng bộ lại đúng 1 dòng dashboard này.
- Luôn giữ thứ tự dòng cố định theo lúc phase được tạo — chỉ append dòng mới, không resort hàng loạt.
- Bảng **Lịch sử phase** cũng append-only. Phase `done` → xoá dòng ở bảng "Tiến độ theo phase", append dòng ở đây (`update-state.md` event `phase_verified` làm việc này). Conflict thì giữ cả 2 dòng của 2 bên.
- Bảng **Changes** cũng append-only, 1 dòng/change, mỗi dòng 1 người sở hữu. `quick-change.md` ghi trực tiếp bảng này; `update-state.md` không đụng tới nó (workflow đó là hợp đồng của lane phase).
- Conflict lúc merge → xem `@gs-dev/references/merge-conflict.md`.
