# Diagrams

Sơ đồ workflow của pack gs-dev. Mở file `.html` bằng trình duyệt — không cần cài gì, không cần mạng (mỗi file là 1 trang standalone, có light/dark, pan/zoom, search, focus, guided views, export PNG/SVG).

| File | Nội dung |
|------|----------|
| [gs-dev-phase-loop.html](./gs-dev-phase-loop.html) | Vòng lặp phase: đường chính + 2 gate cứng + mọi nhánh fail (`plan_fix`/`task_fix`, mode `fix`, `gap_closure`) + lan truyền sang PLAN chưa execute khi code lệch PLAN + `{phase}-DESIGN.md` (chốt phương án) + `sync-capabilities`/`update-state` |
| [gs-dev-entry.html](./gs-dev-entry.html) | Vào việc: `init` → `adopt-codebase` (greenfield vs brownfield), chọn lane phase hay lane nhẹ, `graduated`, tầng hiện trạng, `archive-phase` |
| [gs-dev-quick-change.html](./gs-dev-quick-change.html) | Vòng đời một quick-change: `draft` → `confirmed` → `in_progress` → verify+review → `done`, kèm `graduated` và `failed` |

Mỗi sơ đồ có 3–5 **guided view** (nút ở thanh trên): click để chỉ highlight nhánh đang quan tâm, ví dụ "Gate fail và fix mode" hay "Graduate".

## Sửa sơ đồ

File `.workflow.json` cạnh mỗi `.html` là nguồn. Sửa JSON rồi render lại bằng [archify](https://github.com/tt-a1i/archify):

```bash
node <archify>/bin/archify.mjs deliver workflow gs-dev-phase-loop.workflow.json gs-dev-phase-loop.html --quality showcase --json
node <archify>/bin/archify.mjs visual-check gs-dev-phase-loop.html --json
```

`deliver` phải báo 9/9 check, 0 error, 0 warning. `visual-check` phải `containment: pass` (không tràn ở 1440×900 → 2048×1320, cả light lẫn dark).

Sửa workflow trong `gs-dev/workflows/` mà đổi luồng thì cập nhật lại sơ đồ tương ứng — sơ đồ sai còn tệ hơn không có sơ đồ.

## Cái gì không nằm trên sơ đồ

- Các event còn lại của `update-state` (`explored`, `planned`, `plan_reviewed`, `plan_started`, `checkpoint`, `blocked`) — xem `@gs-dev/workflows/update-state.md`
- Chi tiết `must_haves`, block `<impact>`, template file — xem `@gs-dev/phase-prompt.md` và `gs-dev/references/`

Sơ đồ là bản đồ hướng đi, không thay tài liệu.
