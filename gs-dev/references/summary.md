# Template SUMMARY.md

Output của `@gs-dev/workflows/execute-plan.md`:
`.planning/phases/{phase}/{phase}-{plan}-SUMMARY.md`

```markdown
---
phase: auth
plan: YY
subsystem: [auth | api | ui | database | infra | testing | other]
tags: []

requires: []
provides: []
affects: []

tech-stack:
  added: []
  patterns: []

key-files:
  created: []
  modified: []

key-decisions: []
patterns-established: []

requirements-completed: []
capabilities-touched: []

coverage:
  - id: D1
    description: "[deliverable]"
    requirement: "[REQ-ID]"
    verification:
      - kind: unit
        ref: "[test hoặc lệnh]"
        status: pass
    human_judgment: false

duration: Xmin
completed: YYYY-MM-DD
status: complete
---

# Phase {phase} — Tổng kết Plan YY

**[Câu 1 dòng, thực chất, mô tả cái gì đã ship]**

## Việc đã làm (Accomplishments)
- …

## File đã tạo/sửa
- `path` — vì sao

## Quyết định đã đưa ra
…

## Sai khác so với Plan (Deviations)
Không có — hoặc liệt kê kèm verification

## Sự cố gặp phải (Issues)
Không có — hoặc liệt kê

## Ảnh hưởng PLAN khác
Không có — hoặc liệt kê mỗi PLAN chưa execute bị lệch: PLAN + điểm lệch (PLAN ghi gì / thực tế là gì) + trạng thái xử lý (`plan_fix` xong / để sau) — ghi ở `review-execution.md` mục "Sau khi xong"

## Cần xem kỹ (checkpoint:human-verify)
Không có — hoặc liệt kê mỗi item: `what-built` + `how-to-verify` (từ task `checkpoint:human-verify` gặp trong lúc chạy, chưa qua user xem — xem 1 lần ở `review-execution.md` Bước 3)

## Setup cần user
Không có — hoặc link `./{phase}-USER-SETUP.md`

## Sẵn sàng cho phase tiếp theo
…
```

Quy tắc:

- `requirements-completed` = copy từ `requirements:` của plan
- `capabilities-touched` = slug capability của mọi REQ plan này sở hữu (cột `Capability` trong `{phase}-REQUIREMENTS.md`) — `@gs-dev/workflows/sync-capabilities.md` dùng field này để biết phải mở file capability nào, khỏi phải suy ra từ path
- Chỉ auto-pass một dòng coverage khi `human_judgment: false` và mọi verification đều `status: pass`
- Câu 1 dòng phải mô tả cái gì đã ship, không phải "plan đã xong"
- `kind: unit` bắt buộc là test thật — file test chạy được bằng test runner thật của Stack (vd Vitest/Jest/JUnit); không chấp nhận `tsc --noEmit`, `grep`, hay build check đội lốt `kind: unit`
- Giá trị `kind` hợp lệ: `unit` (test thật), `build` (lệnh build/compile), `manual` (kiểm tra thủ công có ghi lại), `e2e` (kiểm chứng qua UI thật — ưu tiên script Playwright (`*.spec.ts` chạy qua `e2e_runner_cmd`, xem `@gs-dev/references/e2e-script.md`), fallback Playwright MCP step-by-step khi rơi điều kiện fallback (project chưa có Playwright test runner, hoặc luồng cần thăm dò/debug); `ref` phải ghi rõ **cách nào đã dùng**: path file `*.spec.ts` thật nếu là script (không đội lốt — phải chạy được bằng đúng `e2e_runner_cmd`), hoặc ghi "MCP step-by-step" kèm lý do fallback nếu không phải script; dùng ở `@gs-dev/workflows/verify-phase.md` khi ghi Bằng chứng cho truth `[e2e]`; cũng chạy per-PLAN ở `@gs-dev/workflows/review-execution.md` Bước 2 khi PLAN đụng UI/FE, nhưng đó là kiểm tra sống lúc duyệt — xảy ra sau khi SUMMARY đã ghi xong, nên không quay lại ghi vào coverage của SUMMARY)
- Mục "Cần xem kỹ" chỉ có khi PLAN có task `checkpoint:human-verify` — không dùng để ghi hành vi nghiệp vụ (thuộc `coverage`/Playwright), chỉ ghi phần cảm quan/thẩm mỹ chưa qua user xem

Sau khi ghi xong: `@gs-dev/workflows/update-state.md` event `plan_done`.
