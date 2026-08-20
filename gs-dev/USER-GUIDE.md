# Hướng dẫn sử dụng gs-dev

Cách chạy vòng lặp phát triển Lean với pack cục bộ này.

## Bạn có được gì

| Path | Mục đích |
|------|------|
| `gs-dev/workflows/` | Các bước: init → explore (tạo phase) → plan → review-plan → execute → review-execution → verify → update-state |
| `gs-dev/phase-prompt.md` | Cách viết `PLAN.md` |
| `gs-dev/references/` | Template và contract |
| `.planning/` | Dữ liệu project sống **của bạn** (không thuộc bản copy của pack) |

## Điều kiện tiên quyết

- Có git repo (khuyến nghị)
- Một AI agent có thể `@`-attach file (Cursor, Claude Code, v.v.)
- Thư mục `gs-dev/` này nằm trong repo (hoặc path bạn có thể attach)
- Team nhiều project/nhiều repo code (BE/FE...) dùng chung `gs-dev`: đọc `README.md` mục "Dùng cho team nhiều project" trước khi init (mô hình fork + upstream)

## 1. Khởi tạo planning pack

```
@gs-dev/workflows/init.md

Init planning for project "[name]".
Stack: [framework / language / db].
Goal: [one sentence].
```

Tạo ra:

- `.planning/PROJECT.md` (global)
- `.planning/ROADMAP.md` (global — Phase Index, rỗng)
- `.planning/STATE.md` (global — dashboard, rỗng)

Điền nốt các giá trị `[PLACEHOLDER]` còn lại trong `PROJECT.md`. `init.md` **không tạo phase nào** — chưa có `.planning/phases/`, kể cả phase đầu tiên; tạo phase là việc của bước 1.5 dưới đây.

Nếu trả lời project này là **project app**: `init.md` hỏi thêm `app_url`/cmd chạy app (điền luôn vào PROJECT.md mục App Runtime) và tạo thêm `.planning/RULES-BE.md`, `.planning/RULES-FE.md` — 2 file rule code BE/FE để `execute-plan`/`review-plan`/`review-execution` đối chiếu khi viết/duyệt code.

## 1.5 Tạo/explore một phase (bắt buộc cho phase đầu tiên và mọi phase sau)

```
@gs-dev/workflows/explore-requirement.md

Explore phase auth.
```

Nếu phase `auth` chưa có trong ROADMAP Phase Index → chạy **Mode: tạo phase mới** trước (tạo `.planning/phases/auth/auth-REQUIREMENTS.md`, `auth-STATE.md`, append dòng vào `ROADMAP.md`/`STATE.md` global), rồi chạy tiếp **Mode: làm rõ phase**: hỏi-đáp (Q&A) cùng bạn để làm rõ các Acceptance criteria `REQ-*` còn mơ hồ/placeholder trước khi lập plan. Tạo `.planning/phases/auth/auth-SPEC.md` và cập nhật cột Acceptance trong `auth-REQUIREMENTS.md`. Nếu phase đã tồn tại và mọi `REQ-*` đã có Acceptance cụ thể, kiểm chứng được → bỏ qua, đi thẳng bước 2.

## 2. Lập plan cho một phase

```
@gs-dev/workflows/plan-phase.md
@gs-dev/phase-prompt.md

Plan phase auth.
```

Tạo ra:

- `.planning/phases/auth/auth-01-PLAN.md`
- `auth-02-PLAN.md`, … nếu cần
- Cập nhật `.planning/phases/auth/auth-STATE.md` (coverage → `planned`)

Mọi `REQ-*` trong `auth-REQUIREMENTS.md` của phase đó phải xuất hiện trên ≥1 plan.

## 2.5 Review plan (bắt buộc trước khi execute)

```
@gs-dev/workflows/review-plan.md

Review .planning/phases/auth/auth-01-PLAN.md
```

Agent tự check coverage/checklist trước, rồi trình bày từng task để bạn approve/reject. Pass xong mới cập nhật `{phase}-STATE.md` (`plan_reviewed`) — `execute-plan.md` từ chối chạy nếu plan chưa ở trạng thái `reviewed`.

## 3. Thực thi plan (theo wave)

```
@gs-dev/workflows/execute-plan.md

Execute .planning/phases/auth/auth-01-PLAN.md
```

Tạo `{phase}-{plan}-SUMMARY.md` và cập nhật `{phase}-STATE.md`.

Nguyên tắc chung:

- Chạy plan Wave 1 trước (không có `depends_on`)
- Cùng wave + không trùng file → có thể chạy song song (chat agent riêng)
- Wave sau chờ SUMMARY được liệt kê trong `depends_on`
- Khi gặp `checkpoint:decision`/`checkpoint:human-action`, trả lời bằng đúng resume-signal (vd `approved`). `checkpoint:human-verify` không dừng — được ghi vào mục "Cần xem kỹ" của SUMMARY, bạn xem 1 lần ở bước 3.5 (review-execution)

## 3.5 Review execution (bắt buộc trước khi ghi nhận xong)

```
@gs-dev/workflows/review-execution.md

Review execution của .planning/phases/auth/auth-01-PLAN.md
```

Agent tự check SUMMARY + diff trước, rồi bạn approve/reject. Pass xong mới chạy `update-state` (event `plan_done`).

## 4. Verify (kiểm chứng) phase

Sau khi mọi plan đã có SUMMARY:

```
@gs-dev/workflows/verify-phase.md

Verify phase auth.
```

Ghi ra `{phase}-VERIFICATION.md`.
Nếu có gap: chạy lại plan-phase ở chế độ `gap_closure`, thực thi fix plan, rồi verify lại.

## 5. Bàn giao State (State handoff)

`update-state` chạy tự động ở cuối bước plan / execute / verify. Bạn cũng có thể chạy ép buộc:

```
@gs-dev/workflows/update-state.md

Event: plan_done
Phase: auth
Plan: auth-01
```

Luôn đọc mục **Context for next agent turn** trong `{phase}-STATE.md` của đúng phase trước khi bắt đầu chat mới.

---

## Bảng tra nhanh lệnh (Cheat sheet)

| Mục tiêu | Prompt |
|------|--------|
| Project mới | `@gs-dev/workflows/init.md` + tên/stack/goal |
| Làm rõ requirement chưa rõ | `@gs-dev/workflows/explore-requirement.md` + phase (slug) (hoặc mô tả thô nếu chưa có phase) |
| Plan phase | `@gs-dev/workflows/plan-phase.md` + phase (slug) |
| Review plan | `@gs-dev/workflows/review-plan.md` + đường dẫn PLAN |
| Chạy một plan | `@gs-dev/workflows/execute-plan.md` + đường dẫn PLAN |
| Review execution | `@gs-dev/workflows/review-execution.md` + đường dẫn PLAN |
| Verify phase | `@gs-dev/workflows/verify-phase.md` + phase (slug) |
| Làm mới STATE | `@gs-dev/workflows/update-state.md` + event |

## Sơ đồ artifact

```
.planning/
  PROJECT.md                (global)
  ROADMAP.md                (global — Phase Index)
  STATE.md                  (global — dashboard)
  RULES-BE.md               (chỉ khi project app)
  RULES-FE.md               (chỉ khi project app)
  phases/
    {phase}/
      {phase}-REQUIREMENTS.md
      {phase}-STATE.md
      {phase}-SPEC.md            (chỉ khi đã chạy explore-requirement)
      {phase}-01-PLAN.md
      {phase}-01-SUMMARY.md
      {phase}-VERIFICATION.md
      {phase}-USER-SETUP.md      (chỉ khi cần)
```

## Quy ước

| Mục | Định dạng |
|------|--------|
| Thư mục phase | `{phase}` — slug, vd `auth` (identity duy nhất của phase, không dùng số) |
| File plan/summary | `{phase}-{plan}-PLAN.md`/`SUMMARY.md`, vd `auth-01-PLAN.md` |
| File SPEC/VERIFICATION/USER-SETUP/REQUIREMENTS/STATE | `{phase}-SPEC.md` v.v., vd `auth-SPEC.md` — cùng dùng `{phase}` (slug), thống nhất 1 kiểu key cho mọi loại file trong phase |
| Requirement ID | `REQ-<AREA>-<NN>` |
| Wave | Số nguyên `1, 2, 3…` được gán sẵn trong frontmatter |

## Checkpoint cho con người

Chỉ `checkpoint:decision`/`checkpoint:human-action` làm plan tạm dừng:

1. Đọc khối checkpoint (`decision` / `human-action`)
2. Trả lời đúng bằng **resume-signal**
3. Attach lại `@gs-dev/workflows/execute-plan.md` và cùng file PLAN đó nếu là chat mới

`checkpoint:human-verify` không tạm dừng — agent tự ghi lại và chạy tiếp; bạn xem đúng 1 lần ở bước review-execution (3.5), không cần resume-signal riêng.

Secret/config bên ngoài: xem `@gs-dev/references/user-setup.md`.

## SPEC tùy chọn

Lean **không** bắt buộc phải có SPEC. `{phase}-REQUIREMENTS.md` `REQ-*` + plan-phase là đủ.
Nếu requirement chưa rõ, chạy `@gs-dev/workflows/explore-requirement.md` trước — nó làm rõ cùng bạn rồi ghi phần WHAT đã chốt vào output theo template của `gs-dev/references/optional/spec.md` (`{phase}-SPEC.md`).

## Xử lý sự cố (Troubleshooting)

| Vấn đề | Cách xử lý |
|---------|-----|
| Agent tự bịa requirement | Điền `REQ-*` vào `{phase}-REQUIREMENTS.md`; chạy lại plan-phase |
| Execute bỏ qua verify | Agent phải chạy `<verify>` trước khi đánh dấu task xong |
| Phase "done" nhưng vẫn lỗi | Chạy verify-phase; đóng gap bằng fix plan |
| Path `@` chết (dead) | Attach file dưới `gs-dev/…` từ pack này |
| STATE cũ (stale) | Chạy update-state với đúng event |
