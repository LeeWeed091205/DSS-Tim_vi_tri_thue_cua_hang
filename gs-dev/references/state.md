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

## Quy tắc ghi (team nhiều người)

- Không có khái niệm "Active phase" chung — nhiều phase có thể active song song, mỗi phase tự quản lý qua `{phase}-STATE.md` riêng của nó.
- Mỗi lần `@gs-dev/workflows/update-state.md` chạy cho 1 phase: ghi chi tiết vào `{phase}-STATE.md` của đúng phase đó trước, rồi đồng bộ lại đúng 1 dòng dashboard này.
- Luôn giữ thứ tự dòng cố định theo lúc phase được tạo — chỉ append dòng mới, không resort hàng loạt.
- Conflict lúc merge → xem `@gs-dev/references/merge-conflict.md`.
