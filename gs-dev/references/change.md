# Template {change}-CHANGE.md

Copy sang `.planning/changes/{change}/{change}-CHANGE.md` qua `@gs-dev/workflows/quick-change.md`.

File này là **toàn bộ** artifact của một việc nhỏ — requirement + hiện trạng + task + verification gộp trong 1 file, thay cho bộ REQUIREMENTS/PLAN/SUMMARY/VERIFICATION của lane phase. Không phải để thay phase: chỉ dùng khi việc đủ nhỏ để bộ 4 file kia là thủ tục rỗng (xem điều kiện ở `@gs-dev/workflows/quick-change.md`).

Token `{change}` = **slug** (vd `fix-order-filter-reset`), đúng tên folder `.planning/changes/{change}/`, identity duy nhất. Cùng kiểu key với `{phase}` và `{cap}`.

## Template

```markdown
---
change: fix-order-filter-reset
kind: modify            # add | modify | remove
capability: order-list  # slug capability bị chạm; add vào capability mới thì ghi slug mới
files_modified: []
status: draft           # draft | confirmed | in_progress | done | failed | graduated
must_haves:
  truths: []
  preserved: []
created: YYYY-MM-DD
completed: YYYY-MM-DD
---

# Change `{change}`

**Mục tiêu:** `[1 câu — sau khi xong thì hệ thống khác đi thế nào]`

## Hiện trạng (Current)

`[{cap}:BHV-NN]` — `[hành vi đang chạy]` — `[path/file.ts:88]`

## Target

`[hành vi sau khi đổi — với remove: hệ thống hành xử thế nào sau khi bỏ]`

## Acceptance

- [ ] `[kiểm tra quan sát được, pass/fail]`

## Impact

- callers: `[path:line]`
- tests đụng: `[path test có sẵn]`
- BHV có thể vỡ: `[{cap}:BHV-01]` → vào `must_haves.preserved`

## Tasks

- [ ] 1. `[hành động cụ thể]`
      files: `[path]`
      read_first: `[path — với modify/remove là path ở mục Hiện trạng]`
      verify: `[lệnh chạy được]`
- [ ] 2. …

## Verification

| Mục | Kết quả | Bằng chứng |
|-----|--------|-----------|
| Acceptance | — | — |
| `preserved` | — | — |
| Test suite | — | — |

## Ghi chú / Deviations

`[— hoặc sai khác so với dự định, kèm lý do]`
```

## Quy tắc

- **Tối đa 3 task.** Vượt → không viết tiếp file này: graduate thành phase (xem `@gs-dev/workflows/quick-change.md` mục Graduate).
- `kind = modify | remove` → mục **Hiện trạng** bắt buộc có `{cap}:BHV-NN` + `path:line`. Cùng rule cứng như block Delta của lane phase (`@gs-dev/references/requirements.md`). Không tra ra được → chưa được bắt đầu.
- `must_haves.preserved` không rỗng khi `kind = modify|remove`. Rỗng chỉ hợp lệ với `kind = add` không chạm code đang chạy.
- Không có truth `[e2e]` ở lane này. Cần kiểm chứng qua UI thật → việc đó không đủ nhỏ, đi lane phase.
- Không có `REQ-*` ID ở lane này: file này **là** requirement. Cần ID để nhiều plan cùng tham chiếu → đi lane phase.
- `status: graduated` → giữ file lại làm dấu vết, ghi slug phase đã thay nó vào Ghi chú; không xoá.

## Quy tắc ghi (team nhiều người)

1 change = 1 file = 1 người. Change khác chạy song song không đụng file nhau. Dòng tương ứng ở mục **Changes** của `.planning/STATE.md` là append-only (xem `@gs-dev/references/state.md`).
