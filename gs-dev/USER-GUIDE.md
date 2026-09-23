# Hướng dẫn sử dụng gs-dev

Cách chạy vòng lặp phát triển Lean với pack cục bộ này.

## Bạn có được gì

| Path | Mục đích |
|------|------|
| `gs-dev/workflows/` | Các bước: init → [adopt-codebase] → explore (tạo phase) → plan → review-plan → execute → review-execution → verify → [sync-capabilities] → update-state. Lane nhẹ cho việc nhỏ: quick-change. Dọn dẹp tùy chọn: archive-phase |
| `gs-dev/phase-prompt.md` | Cách viết `PLAN.md` |
| `gs-dev/references/` | Template và contract |
| `gs-dev/diagrams/` | Sơ đồ workflow (HTML mở bằng trình duyệt) — xem [diagrams/README.md](./diagrams/README.md) |
| `.claude/commands/gs/*.md` | 11 slash command `/gs:*` cho Claude Code — wrapper mỏng gọi đúng workflow tương ứng |
| `.planning/` | Dữ liệu project sống **của bạn** (không thuộc bản copy của pack) |
| `.planning/capabilities/` | Hiện trạng hệ thống (`BHV-*`) — cần cho brownfield, xem mục 1.2 |
| `.planning/changes/` | Việc nhỏ làm ở lane nhẹ, xem mục 1.3 |

## Xem sơ đồ trước

Chưa quen luồng: mở `gs-dev/diagrams/*.html` bằng trình duyệt — `gs-dev-entry` (vào việc, chọn lane), `gs-dev-phase-loop` (vòng lặp phase + mọi nhánh fail), `gs-dev-quick-change` (vòng đời việc nhỏ).

## Điều kiện tiên quyết

- Có git repo (khuyến nghị)
- Một AI agent có thể `@`-attach file (Cursor, Claude Code, v.v.)
- Claude Code: 11 slash command `/gs:*` có sẵn trong `.claude/commands/gs/` của workspace này — không cần cài gì. Gõ `/gs` để xem danh sách. Chưa thấy gợi ý thì mở lại session
- Thư mục `gs-dev/` này nằm trong repo (hoặc path bạn có thể attach)
- Team nhiều project/nhiều repo code (BE/FE...) dùng chung `gs-dev`: đọc `README.md` mục "Dùng cho team nhiều project" trước khi init (mô hình fork + upstream)

## 1. Khởi tạo planning pack

```
/gs:init
```

<details><summary>Agent không phải Claude Code (Cursor…)</summary>

```
@gs-dev/workflows/init.md

Init planning for project "[name]".
Stack: [framework / language / db].
Goal: [one sentence].
```

</details>

Tạo ra:

- `.planning/PROJECT.md` (global)
- `.planning/ROADMAP.md` (global — Phase Index, rỗng)
- `.planning/STATE.md` (global — dashboard, rỗng)
- `.planning/CAPABILITIES.md` (global — index capability, rỗng)

Điền nốt các giá trị `[PLACEHOLDER]` còn lại trong `PROJECT.md`. `init.md` **không tạo phase nào** — chưa có `.planning/phases/`, kể cả phase đầu tiên; tạo phase là việc của bước 1.5 dưới đây.

Nếu trả lời project này là **project app**: `init.md` hỏi thêm `app_url`/cmd chạy app (điền luôn vào PROJECT.md mục App Runtime) và tạo thêm `.planning/RULES-BE.md`, `.planning/RULES-FE.md` — 2 file rule code BE/FE để `execute-plan`/`review-plan`/`review-execution` đối chiếu khi viết/duyệt code.

## 1.2 Project đã có code sẵn (brownfield) — bắt buộc chạy adopt

Bỏ qua mục này nếu project làm từ đầu (greenfield).

```
/gs:adopt
```

<details><summary>Agent không phải Claude Code (Cursor…)</summary>

```
@gs-dev/workflows/adopt-codebase.md

Adopt codebase. Repo code: shop-be/, shop-fe/.
```

</details>

Tạo ra / điền vào:

- `.planning/PROJECT.md` — Stack, Architecture Snapshot, External Services, App Runtime, Quality Bar **đọc từ code thật** (không còn placeholder)
- `.planning/RULES-BE.md`, `RULES-FE.md` — mục Project-specific derive từ convention thật trong code, mỗi rule kèm path bằng chứng
- `.planning/CAPABILITIES.md` — index capability
- `.planning/capabilities/{cap}/{cap}-CAPABILITY.md` — mỗi capability 3–8 `BHV-*` (hành vi hiện tại + `path:line`)

Vì sao bắt buộc: brownfield thì mọi requirement là "đổi hành vi A thành B". Không có chỗ ghi A thì `plan-phase` đoán mò, và agent sẽ viết đường code mới song song thay vì sửa code cũ. `BHV-*` là chỗ ghi A.

Agent duyệt với bạn danh sách capability trước khi ghi, và báo cáo cuối cùng những gì nó **chưa** tra ra được — đọc kỹ phần đó.

Capability phát hiện muộn (phase sau chạm vào vùng code chưa adopt) → chạy lại workflow này mode `one-capability`, không cần adopt lại toàn bộ.

## 1.3 Việc nhỏ → lane nhẹ (không cần phase)

```
/gs:change sửa filter đơn hàng không reset khi đổi tab
```

<details><summary>Agent không phải Claude Code (Cursor…)</summary>

```
@gs-dev/workflows/quick-change.md

Sửa filter đơn hàng không reset khi đổi tab.
```

</details>

Tất cả gói trong 1 file `.planning/changes/{change}/{change}-CHANGE.md`: hiện trạng + target + acceptance + impact + task + verification. 1 gate trước khi code (xác nhận hiện trạng + scope), 1 gate sau (duyệt diff + verification) — không có review-plan từng task.

Dùng được khi **tất cả** đúng: ≤3 task, ≤5 file, 1 subsystem, ≤1 capability, không cần truth `[e2e]`, không cần secret/thao tác dashboard, không đụng file của phase đang làm dở. Sai một dòng → đi lane phase (mục 1.5 trở đi).

Vượt ngưỡng giữa đường → `status: graduated`, workflow chuyển nội dung đã tra được sang phase mới, không tra lại.

Phần brownfield **không** được cắt ở lane này: `modify`/`remove` vẫn phải có hiện trạng `{cap}:BHV-NN` + `path:line`, vẫn có `preserved`, vẫn sync capability khi xong.

## 1.5 Tạo/explore một phase (bắt buộc cho phase đầu tiên và mọi phase sau)

```
/gs:explore auth
```

<details><summary>Agent không phải Claude Code (Cursor…)</summary>

```
@gs-dev/workflows/explore-requirement.md

Explore phase auth.
```

</details>

Nếu phase `auth` chưa có trong ROADMAP Phase Index → chạy **Mode: tạo phase mới** trước (tạo `.planning/phases/auth/auth-REQUIREMENTS.md`, `auth-STATE.md`, append dòng vào `ROADMAP.md`/`STATE.md` global), rồi chạy tiếp **Mode: làm rõ phase**: hỏi-đáp (Q&A) cùng bạn để làm rõ các Acceptance criteria `REQ-*` còn mơ hồ/placeholder trước khi lập plan. Tạo `.planning/phases/auth/auth-SPEC.md` và cập nhật cột Acceptance trong `auth-REQUIREMENTS.md`. Nếu phase đã tồn tại và mọi `REQ-*` đã có Acceptance cụ thể, kiểm chứng được → bỏ qua, đi thẳng bước 2.

## 2. Lập plan cho một phase

```
/gs:plan auth
```

<details><summary>Agent không phải Claude Code (Cursor…)</summary>

```
@gs-dev/workflows/plan-phase.md
@gs-dev/phase-prompt.md

Plan phase auth.
```

</details>

Tạo ra:

- `.planning/phases/auth/auth-01-PLAN.md`
- `auth-02-PLAN.md`, … nếu cần
- Cập nhật `.planning/phases/auth/auth-STATE.md` (coverage → `planned`)

Phase có REQ `Kind = modify`/`remove`: mỗi PLAN thêm block `<impact>` — callers của chỗ code sắp sửa, test có sẵn đụng tới, BHV có thể vỡ. Agent tra trước khi viết task, `review-plan` xác minh lại 1–2 caller. Mục đích: biết ai đang dùng code đó **trước** khi sửa, không phải lúc test đỏ.

Mọi `REQ-*` trong `auth-REQUIREMENTS.md` của phase đó phải xuất hiện trên ≥1 plan.

## 2.5 Review plan (bắt buộc trước khi execute)

```
/gs:review-plan .planning/phases/auth/auth-01-PLAN.md
```

<details><summary>Agent không phải Claude Code (Cursor…)</summary>

```
@gs-dev/workflows/review-plan.md

Review .planning/phases/auth/auth-01-PLAN.md
```

</details>

Agent tự check coverage/checklist trước, rồi trình bày từng task để bạn approve/reject. Pass xong mới cập nhật `{phase}-STATE.md` (`plan_reviewed`) — `execute-plan.md` từ chối chạy nếu plan chưa ở trạng thái `reviewed`.

## 3. Thực thi plan (theo wave)

```
/gs:execute .planning/phases/auth/auth-01-PLAN.md
```

<details><summary>Agent không phải Claude Code (Cursor…)</summary>

```
@gs-dev/workflows/execute-plan.md

Execute .planning/phases/auth/auth-01-PLAN.md
```

</details>

Tạo `{phase}-{plan}-SUMMARY.md` và cập nhật `{phase}-STATE.md`.

Nguyên tắc chung:

- Chạy plan Wave 1 trước (không có `depends_on`)
- Cùng wave + không trùng file → có thể chạy song song (chat agent riêng)
- Wave sau chờ SUMMARY được liệt kê trong `depends_on`
- Khi gặp `checkpoint:decision`/`checkpoint:human-action`, trả lời bằng đúng resume-signal (vd `approved`). `checkpoint:human-verify` không dừng — được ghi vào mục "Cần xem kỹ" của SUMMARY, bạn xem 1 lần ở bước 3.5 (review-execution)

## 3.5 Review execution (bắt buộc trước khi ghi nhận xong)

```
/gs:review-exec .planning/phases/auth/auth-01-PLAN.md
```

<details><summary>Agent không phải Claude Code (Cursor…)</summary>

```
@gs-dev/workflows/review-execution.md

Review execution của .planning/phases/auth/auth-01-PLAN.md
```

</details>

Agent tự check SUMMARY + diff trước, rồi bạn approve/reject. Code thực tế lệch PLAN (Deviations, hoặc fix đổi tên hàm/API/schema) → agent quét các PLAN chưa execute của phase, liệt kê PLAN bị ảnh hưởng để bạn chọn sửa ngay (`plan_fix` + review lại) hoặc để sau (ghi vào SUMMARY + blocker). Xong mới chạy `update-state` (event `plan_done`).

## 4. Verify (kiểm chứng) phase

Sau khi mọi plan đã có SUMMARY:

```
/gs:verify auth
```

<details><summary>Agent không phải Claude Code (Cursor…)</summary>

```
@gs-dev/workflows/verify-phase.md

Verify phase auth.
```

</details>

Ghi ra `{phase}-VERIFICATION.md`.

Verify kiểm 2 loại: `must_haves.preserved` (hành vi cũ **không được vỡ** — kiểm trước) và `must_haves.truths` (hành vi mới). Vỡ `preserved` = gap, phase không được `done` dù truths mới pass hết.

Pass → tự chạy `sync-capabilities.md`: ghi hành vi vừa kiểm chứng vào `.planning/capabilities/` để phase sau tra được hiện trạng.

Nếu có gap: chạy `/gs:plan <phase> gap_closure`, thực thi fix plan, rồi verify lại.

## 4.5 Dọn dẹp (tùy chọn)

Phase `done` tự rời bảng "Tiến độ theo phase" của `.planning/STATE.md` xuống bảng "Lịch sử phase" — `update-state.md` làm, không cần gõ gì. Dashboard luôn chỉ hiện phase đang sống.

Thư mục phase thì **giữ nguyên chỗ cũ**, vì phase sau còn tra `{phase}-SUMMARY.md` của nó. Project tích quá nhiều phase và muốn dọn cả thư mục:

```
/gs:archive foundation auth
```

<details><summary>Agent không phải Claude Code (Cursor…)</summary>

```
@gs-dev/workflows/archive-phase.md

Archive phase foundation, auth.
```

</details>

Nó quét và cập nhật mọi reference trỏ tới path cũ trước khi di chuyển, và từ chối archive phase mà phase đang sống còn phụ thuộc. Chạy có chủ đích, không tự động — di chuyển thư mục làm chết đường dẫn đã ghi trong capability/summary nếu quét sót.

## 5. Bàn giao State (State handoff)

`update-state` chạy tự động ở cuối bước plan / execute / verify. Bạn cũng có thể chạy ép buộc:

```
/gs:state plan_done auth auth-01
```

<details><summary>Agent không phải Claude Code (Cursor…)</summary>

```
@gs-dev/workflows/update-state.md

Event: plan_done
Phase: auth
Plan: auth-01
```

</details>

Luôn đọc mục **Context for next agent turn** trong `{phase}-STATE.md` của đúng phase trước khi bắt đầu chat mới.

---

## Bảng tra nhanh lệnh (Cheat sheet)

Cột **Lệnh** dùng cho Claude Code (gõ `/gs` để autocomplete hiện đủ — 11 lệnh nằm trong namespace `gs` nên không đụng bộ lệnh khác của workspace). Cột **Prompt** dùng cho agent khác — hai dạng chạy cùng một workflow, không cái nào thay cái nào.

| Mục tiêu | Lệnh (Claude Code) | Prompt (agent khác) |
|------|--------|--------|
| Project mới | `/gs:init` | `@gs-dev/workflows/init.md` + tên/stack/goal |
| Project có code sẵn (brownfield) | `/gs:adopt` | `@gs-dev/workflows/adopt-codebase.md` (sau init) |
| Adopt lẻ 1 capability | `/gs:adopt one-capability <cap>` | như trên + "mode one-capability" |
| Việc nhỏ (≤3 task, 1 subsystem) | `/gs:change <mô tả>` | `@gs-dev/workflows/quick-change.md` + mô tả |
| Tạo phase / làm rõ requirement | `/gs:explore <phase\|mô tả>` | `@gs-dev/workflows/explore-requirement.md` + phase (slug) hoặc mô tả thô |
| Plan phase | `/gs:plan <phase>` | `@gs-dev/workflows/plan-phase.md` + phase (slug) |
| Plan đóng gap | `/gs:plan <phase> gap_closure` | như trên + "mode gap_closure" |
| Review plan | `/gs:review-plan <path PLAN>` | `@gs-dev/workflows/review-plan.md` + đường dẫn PLAN |
| Chạy một plan | `/gs:execute <path PLAN>` | `@gs-dev/workflows/execute-plan.md` + đường dẫn PLAN |
| Review execution | `/gs:review-exec <path PLAN>` | `@gs-dev/workflows/review-execution.md` + đường dẫn PLAN |
| Verify phase | `/gs:verify <phase>` | `@gs-dev/workflows/verify-phase.md` + phase (slug) |
| Làm mới STATE | `/gs:state <event> <phase> [plan]` | `@gs-dev/workflows/update-state.md` + event |
| Dọn thư mục phase cũ (tùy chọn) | `/gs:archive <slug>…` | `@gs-dev/workflows/archive-phase.md` + danh sách slug |
| Ghi hiện trạng sau khi verify pass | — (tự chạy từ verify-phase) | `@gs-dev/workflows/sync-capabilities.md` + phase |

`sync-capabilities` cố ý **không có lệnh**: nó luôn được `verify-phase`/`quick-change` gọi đúng thời điểm; gõ tay là sai thứ tự.

### Quy tắc đối số

- Thiếu đối số → lệnh vẫn chạy, agent hỏi lại. `/gs:plan` một mình sẽ hỏi phase nào, **không tự đoán**.
- Đối số 1 là danh tính chính: phase slug, đường dẫn PLAN, hoặc mô tả việc.
- Đối số 2 là mode: `gap_closure`, `one-capability`.
- `/gs:change` nhận cả câu tự nhiên, không cần dấu nháy.

### `/` và `@` khác nhau ở đâu

| | Dùng khi |
|---|---|
| `/gs-*` | **Người gõ** một bước của vòng lặp, trong Claude Code |
| `@gs-dev/...` | **Agent/artifact** cần nội dung file: `<execution_context>` trong PLAN, workflow gọi workflow, `Bước tiếp theo` trong `{phase}-STATE.md` |

`.planning/` cố ý vẫn ghi dạng `@` — dữ liệu đó phải đọc được bởi mọi agent, không khoá cứng vào Claude Code.

## Sơ đồ artifact

```
.planning/
  PROJECT.md                (global)
  ROADMAP.md                (global — Phase Index)
  STATE.md                  (global — dashboard)
  CAPABILITIES.md           (global — index capability)
  RULES-BE.md               (chỉ khi project app)
  RULES-FE.md               (chỉ khi project app)
  capabilities/
    {cap}/
      {cap}-CAPABILITY.md        (hiện trạng: BHV-* + bằng chứng)
  changes/
    {change}/
      {change}-CHANGE.md         (lane nhẹ — chỉ khi dùng quick-change)
  phases/
    _archive/                    (chỉ khi đã chạy archive-phase)
    {phase}/
      {phase}-REQUIREMENTS.md
      {phase}-STATE.md
      {phase}-SPEC.md            (chỉ khi đã chạy explore-requirement)
      {phase}-DESIGN.md          (chỉ khi phase có ngã ba thật về cách làm)
      {phase}-01-PLAN.md
      {phase}-01-SUMMARY.md
      {phase}-VERIFICATION.md
      {phase}-USER-SETUP.md      (chỉ khi cần)
```

## Quy ước

| Mục | Định dạng |
|------|--------|
| Thư mục phase | `{phase}` — slug, vd `auth` (identity duy nhất của phase, không dùng số) |
| Thư mục capability | `{cap}` — slug, vd `order-list` (identity duy nhất của capability) |
| Thư mục change | `{change}` — slug, vd `fix-order-filter-reset` (lane nhẹ) |
| File plan/summary | `{phase}-{plan}-PLAN.md`/`SUMMARY.md`, vd `auth-01-PLAN.md` |
| File SPEC/VERIFICATION/USER-SETUP/REQUIREMENTS/STATE | `{phase}-SPEC.md` v.v., vd `auth-SPEC.md` — cùng dùng `{phase}` (slug), thống nhất 1 kiểu key cho mọi loại file trong phase |
| Requirement ID | `REQ-<AREA>-<NN>` |
| Behavior ID | `BHV-<NN>` trong file capability; tham chiếu từ file khác dùng `{cap}:BHV-<NN>` |
| Kind của REQ | `add` \| `modify` \| `remove` — `modify`/`remove` bắt buộc có block Delta chi tiết |
| Wave | Số nguyên `1, 2, 3…` được gán sẵn trong frontmatter |

## Checkpoint cho con người

Chỉ `checkpoint:decision`/`checkpoint:human-action` làm plan tạm dừng:

1. Đọc khối checkpoint (`decision` / `human-action`)
2. Trả lời đúng bằng **resume-signal**
3. Chat mới → gõ lại `/gs:execute <đường dẫn PLAN đó>` trước khi đưa resume-signal (agent khác: attach lại `@gs-dev/workflows/execute-plan.md` cùng file PLAN)

`checkpoint:human-verify` không tạm dừng — agent tự ghi lại và chạy tiếp; bạn xem đúng 1 lần ở bước review-execution (3.5), không cần resume-signal riêng.

Secret/config bên ngoài: xem `@gs-dev/references/user-setup.md`.

## SPEC và DESIGN (đều tùy chọn)

Lean **không** bắt buộc có file nào trong hai file này. `{phase}-REQUIREMENTS.md` `REQ-*` + plan-phase là đủ.

| File | Trả lời | Tạo khi |
|------|---------|---------|
| `{phase}-SPEC.md` | **WHAT** — Current/Target/Acceptance, Boundaries | Requirement còn mơ hồ → `/gs:explore` làm rõ rồi ghi |
| `{phase}-DESIGN.md` | **HOW** — chọn phương án nào, vì sao, loại cái gì | Phase có **ngã ba thật** về cách làm (xem trigger dưới) |

`/gs:explore` tự đề xuất tạo `DESIGN` khi gặp **ít nhất một**:

- ≥2 phương án khả thi mà `files_modified` / `preserved` / số caller bị chạm **khác nhau đáng kể**
- Quyết định **khó đảo**: schema DB, contract API đã publish, chọn thư viện nền, chiến lược migration
- Phương án chạm ≥2 capability

Không trigger nào đúng → bỏ qua. Phase chỉ có một cách làm hiển nhiên mà vẫn viết DESIGN là thủ tục rỗng.

Brownfield hay rơi vào đây hơn: một REQ `modify` thường có ≥2 cách thật sự khác nhau — sửa tại chỗ / thêm adapter giữ tương thích / refactor rồi mới sửa — blast radius khác hẳn nhau.

Có DESIGN thì:

- `/gs:plan` coi nó là nguồn chân lý cho **cách làm** — task không tự chọn hướng khác; thấy phương án sai thì **dừng**, sửa DESIGN trước
- `/gs:review-plan` có thêm design gate: task đi ngược quyết định = fail
- Mỗi **Câu hỏi còn mở** trong DESIGN phải thành một task `checkpoint:decision`
- Phase pass verify → mục **Quyết định** được copy sang `PROJECT.md` → Key decisions. DESIGN ở lại làm dấu vết (giữ cả phương án bị loại kèm lý do)

## Xử lý sự cố (Troubleshooting)

| Vấn đề | Cách xử lý |
|---------|-----|
| Agent tự bịa requirement | Điền `REQ-*` vào `{phase}-REQUIREMENTS.md`; chạy lại `/gs:plan <phase>` |
| Agent viết code mới song song thay vì sửa code cũ | REQ bị gán `Kind = add` sai; sửa thành `modify` + điền block Delta chi tiết (Current có `path:line`), plan lại |
| Sửa tính năng này làm vỡ tính năng khác | `Regression guard` của REQ để trống → `must_haves.preserved` rỗng → verify không chặn. Điền BHV cần giữ vào Regression guard, plan lại. Vỡ ở chỗ không ai ngờ → `<impact>` của PLAN thiếu caller |
| `Current` không tra ra được | Capability chưa adopt → `/gs:adopt one-capability <cap>` |
| Việc nhỏ mà phải qua 7 bước | Dùng `/gs:change <mô tả>` (mục 1.3) — nếu đủ điều kiện lane |
| Change ở lane nhẹ phình ra | `status: graduated` → workflow tự chuyển sang phase, không làm lại từ đầu |
| Dashboard STATE.md quá dài | Phase `done` phải nằm ở bảng Lịch sử phase, không phải bảng Tiến độ — chạy `update-state.md` đúng event |
| `@` path chết sau khi archive | Bước quét reference của `archive-phase.md` bị sót → sửa reference sang `.planning/phases/_archive/{phase}/` |
| Execute bỏ qua verify | Agent phải chạy `<verify>` trước khi đánh dấu task xong |
| Phase "done" nhưng vẫn lỗi | Chạy `/gs:verify <phase>`; đóng gap bằng `/gs:plan <phase> gap_closure` |
| Path `@` chết (dead) | Attach file dưới `gs-dev/…` từ pack này |
| Gõ `/gs` không ra lệnh nào | `.claude/commands/gs/` chưa có trong workspace (clone/copy thiếu), hoặc cần mở lại session |
| STATE cũ (stale) | Chạy `/gs:state <event> <phase>` |
