# Workflow: Plan Phase

Tạo các file `PLAN.md` có thể thực thi cho một phase.

## Input

- Phase (slug) (bắt buộc)
- `@gs-dev/phase-prompt.md`
- `@gs-dev/references/planner-prompt.md` (khi spawn planner subagent)
- `.planning/PROJECT.md`, `ROADMAP.md` (Phase Index), `STATE.md` (dashboard)
- `.planning/phases/{phase}/{phase}-REQUIREMENTS.md`, `{phase}-STATE.md`
- `.planning/phases/{phase}/{phase}-SPEC.md` (nếu có — xem `@gs-dev/workflows/explore-requirement.md`)
- `.planning/phases/{phase}/{phase}-DESIGN.md` (nếu có — phương án đã chốt, xem `@gs-dev/references/optional/design.md`)
- `.planning/CAPABILITIES.md`, `.planning/capabilities/{cap}/{cap}-CAPABILITY.md` của capability phase chạm tới (nguồn hiện trạng cho REQ `modify`/`remove`)

## Điều kiện tiên quyết

1. Đọc PROJECT, ROADMAP (Phase Index), `{phase}-REQUIREMENTS.md`, `{phase}-STATE.md`. Nếu Trạng thái phase hiện tại là `not_started`, chạy `@gs-dev/workflows/update-state.md` để set Trạng thái phase → `planning` (không có event riêng — chỉ áp dụng rule "Luôn cập nhật"; đây là nơi transition `not_started`→`planning` xảy ra, dù phase có qua `explore-requirement` trước hay không).
2. Nếu phase chưa có `REQ-*` ID nào dùng được, dừng lại và hỏi user điền `{phase}-REQUIREMENTS.md` (hoặc chạy `@gs-dev/workflows/explore-requirement.md`).
3. Không tự bịa `REQ-*` ID nếu `{phase}-REQUIREMENTS.md` chưa có.
4. Nếu bất kỳ `REQ-*` nào của phase có Acceptance mơ hồ/placeholder hoặc còn điểm chưa rõ, và chưa có `{phase}-SPEC.md`, dừng lại và chạy `@gs-dev/workflows/explore-requirement.md` trước — không đoán mò scope.
5. Nếu `{phase}-SPEC.md` đã tồn tại, nó là nguồn chân lý (source of truth) cho scope/acceptance; văn bản `{phase}-REQUIREMENTS.md` chỉ là phụ.
5b. Nếu `{phase}-DESIGN.md` đã tồn tại, nó là nguồn chân lý cho **cách làm**: task phải theo phương án ở mục **Quyết định**, không tự chọn hướng khác. Thấy phương án đó sai/không khả thi khi đi vào chi tiết → **dừng**, báo user sửa DESIGN trước, rồi mới plan lại; không lặng lẽ plan theo hướng khác.
5c. `{phase}-DESIGN.md` có mục **Câu hỏi còn mở** → mỗi câu phải thành một task `checkpoint:decision` trong plan sở hữu phần việc đó. Không tự quyết hộ user.
6. Mọi `REQ-*` phải có `Kind` + `Capability`. Thiếu → dừng, chạy `@gs-dev/workflows/explore-requirement.md` (Bước 0) — không tự gán.
7. Mọi REQ `Kind = modify | remove` phải có block **Delta chi tiết** với **Current** trỏ `{cap}:BHV-NN` thật và có `path:line`. Thiếu path, hoặc trỏ tới BHV không tồn tại trong `{cap}-CAPABILITY.md` → dừng, quay lại `explore-requirement.md` Bước 0. Plan một REQ `modify` mà không biết code cũ ở đâu thì agent lúc execute sẽ viết đường code thứ hai song song.
8. `Kind = modify|remove` trỏ tới capability chưa có file `{cap}-CAPABILITY.md` → dừng, chạy `@gs-dev/workflows/adopt-codebase.md` (mode `one-capability`) cho capability đó trước.

## Các bước

1. Liệt kê mọi `REQ-*` của phase.
1b. **Blast radius** — với mọi REQ `Kind = modify | remove`, từ path ghi ở **Current** của block Delta, tra: caller trực tiếp (ai import/gọi), test có sẵn cover file đó hoặc caller của nó, và BHV nào của capability liệt kê file đó trong `Key files`. Chi tiết cách tra + giới hạn độ sâu: `@gs-dev/phase-prompt.md` mục **Blast radius**.
   - Tra ra BHV chưa có trong `Regression guard` của REQ → bổ sung vào `{phase}-REQUIREMENTS.md` trước, rồi mới copy xuống `must_haves.preserved`. Không ghi thẳng vào plan (2 nguồn sẽ lệch nhau).
   - Kết quả tra ghi vào `<impact>` của PLAN sẽ viết ở bước 3.
2. Theo Agent Checklist trong `phase-prompt.md`:
   - Vertical slice; `wave` / `depends_on` / `files_modified`
   - Task cụ thể với `read_first`, `verify`, `acceptance_criteria`
   - `must_haves` đầy đủ, gồm `preserved` copy từ `Regression guard` của các REQ plan sở hữu
   - `<impact>` (bắt buộc khi plan có REQ `modify`/`remove`): callers, tests đụng, BHV có thể vỡ — từ bước 1b
   - Có DESIGN → `<context>` attach thêm `{phase}-DESIGN.md`; `<action>` của task ghi rõ đang theo quyết định nào
   - Caller phải sửa → có trong `files_modified`; test có sẵn đụng tới → lệnh chạy nằm trong `<verify>` của task
   - REQ `modify`/`remove`: `read_first` của task ghi đúng path ở **Current**; `files_modified` gồm file đó
   - `<context>` attach `{cap}-CAPABILITY.md` của capability plan chạm tới
   - `autonomous: false` nếu có bất kỳ `checkpoint:*`
   - `user_setup` chỉ dùng cho config chỉ con người làm được
3. Ghi `.planning/phases/{phase}/{phase}-{plan}-PLAN.md`.
4. Set `<execution_context>` của mỗi PLAN thành:
   - `@gs-dev/workflows/execute-plan.md`
   - `@gs-dev/references/summary.md`
   - `@gs-dev/references/checkpoints.md` (nếu có checkpoint)
5. Cập nhật STATE (`@gs-dev/workflows/update-state.md`, event `planned`).

## Quality gate

- [ ] Mọi `REQ-*` của phase xuất hiện trong ≥1 plan `requirements:`
- [ ] Không có `REQ-*` lạ trên các plan
- [ ] Frontmatter đầy đủ
- [ ] Plan có REQ `modify`/`remove` → `must_haves.preserved` không rỗng và mỗi dòng là `{cap}:BHV-NN` thật
- [ ] Plan có REQ `modify`/`remove` → `<impact>` có callers (hoặc ghi rõ "không có caller nào" sau khi đã tra) và tests đụng
- [ ] Có `{phase}-DESIGN.md` → không task nào đi ngược phương án đã chốt; mọi **Câu hỏi còn mở** đã thành task `checkpoint:decision`
- [ ] 2–3 task mỗi plan

## Mode: gap_closure

Đọc `{phase}-VERIFICATION.md` và các SUMMARY trước đó; tạo fix plan chỉ để đóng các gap đã liệt kê. Chạy lại y hệt "Các bước" 1–5 ở trên (input là danh sách gap thay vì `{phase}-REQUIREMENTS.md` mới) — kể cả bước 5, chạy `update-state.md` event `planned`, để đẩy phase quay lại `reviewing` và fix plan phải qua `review-plan` → `execute-plan` → `review-execution` → `verify-phase` lại từ đầu, không được bỏ qua gate.

## Mode: task_fix (gọi từ `review-plan.md` khi user reject 1 task)

1. Input: PLAN.md đang review, task bị reject, lý do reject.
2. Chỉ sửa đúng task đó trong PLAN.md theo Agent Checklist ở trên — không đụng task khác trong cùng PLAN, không đụng PLAN khác của phase.
3. Không chạy `update-state.md` — STATE chưa đổi ở mode này; `review-plan.md` sẽ tự cập nhật STATE khi toàn bộ review hoàn tất (event `plan_reviewed`).
4. Trả điều khiển về `@gs-dev/workflows/review-plan.md`, tiếp tục Bước 2 từ đúng task vừa sửa.

## Mode: plan_fix (gọi từ `review-plan.md` Bước 1 khi agent-check fail, hoặc từ `review-execution.md` mục "Sau khi xong" khi PLAN trước lệch làm PLAN này lỗi thời)

1. Input: PLAN.md cần sửa, danh sách mục fail (coverage thiếu, checklist item sai, frontmatter lỗi...) hoặc danh sách điểm lệch từ SUMMARY của PLAN trước (tên cũ → tên mới).
2. Chỉ sửa PLAN.md đó cho hết các mục fail đã liệt kê — không đụng PLAN khác của phase, không chạy lại toàn bộ Bước "Các bước" phía trên cho các plan khác.
3. Không chạy `update-state.md` — event `planned` không fire ở mode này (tránh reset dòng plan của các PLAN khác trong phase về `todo`).
4. Trả điều khiển về `@gs-dev/workflows/review-plan.md`, chạy lại Bước 1 cho đúng PLAN vừa sửa (gọi từ `review-execution.md` → xong review lại thì trả về `review-execution.md`).

## Xong khi

File PLAN đã tồn tại, coverage không còn dòng `unmapped` nào cho phase, STATE next action là review.

## Tiếp theo

`@gs-dev/workflows/review-plan.md`
