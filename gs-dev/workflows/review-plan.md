# Workflow: Review Plan

Duyệt `.planning/phases/{phase}/{phase}-{plan}-PLAN.md` trước khi thực thi. Chạy sau `plan-phase`, trước `execute-plan`.

## Input

- Đường dẫn PLAN.md (bắt buộc)
- `@gs-dev/phase-prompt.md` (Agent Checklist để đối chiếu)
- `.planning/phases/{phase}/{phase}-REQUIREMENTS.md` (`REQ-*` Acceptance), `{phase}-SPEC.md` nếu có, `{phase}-DESIGN.md` nếu có
- `.planning/capabilities/{cap}/{cap}-CAPABILITY.md` của capability PLAN chạm tới (đối chiếu `preserved` với `BHV-*` thật)
- `.planning/phases/{phase}/{phase}-STATE.md`
- `.planning/RULES-BE.md`, `.planning/RULES-FE.md` (nếu tồn tại)

## Điều kiện tiên quyết

1. PLAN.md đã tồn tại (output của `plan-phase`).
2. Nếu phase có nhiều PLAN, review từng file riêng, tuần tự theo wave/`depends_on` — không gộp, không song song. Review hết mọi PLAN của phase rồi mới bắt đầu execute bất kỳ plan nào.

## Bước 1 — Agent tự check

1. Đối chiếu mọi `requirements:` trong PLAN với `REQ-*` của phase (coverage).
2. Đối chiếu Agent Checklist trong `phase-prompt.md`: vertical slice; `wave`/`depends_on`/`files_modified`; mỗi task có `read_first`/`verify`/`acceptance_criteria`; `must_haves` đầy đủ; `autonomous: false` nếu có `checkpoint:*`; `user_setup` chỉ dùng cho việc chỉ người mới làm được.
3. Nếu `RULES-BE.md`/`RULES-FE.md` tồn tại: đối chiếu `files_modified`/cấu trúc file dự kiến trong PLAN với rule tương ứng (đúng layer, đúng vị trí, đúng naming) trước khi execute.
3a. Design gate — chỉ khi `{phase}-DESIGN.md` tồn tại:
   - Không task nào đi ngược phương án ở mục **Quyết định**. Task làm theo hướng khác mà DESIGN không nói → fail, yêu cầu sửa PLAN hoặc sửa DESIGN trước (không tự chọn hộ bên nào đúng — hỏi user)
   - Mỗi **Câu hỏi còn mở** trong DESIGN có một task `checkpoint:decision` tương ứng; thiếu = fail
   - Ràng buộc ghi ở "Hệ quả cho plan" của từng quyết định có mặt trong `files_modified`/`read_first`/`<action>` đúng task
3b. Brownfield gate — với mỗi `REQ-*` của PLAN có `Kind = modify | remove` trong `{phase}-REQUIREMENTS.md`:
   - `must_haves.preserved` của PLAN chứa đúng các `{cap}:BHV-NN` ghi ở `Regression guard` của REQ đó (thiếu dòng nào = fail)
   - `read_first` của task liên quan chứa đúng path ghi ở **Current** của block Delta; `files_modified` chứa file đó
   - Task **sửa** chỗ code đó, không tạo file/hàm mới làm cùng việc song song. Đọc `action` để xác nhận; mơ hồ → fail, yêu cầu viết rõ sửa ở đâu
   - `<impact>` tồn tại và tra thật: xác minh lại **1–2 caller** trong danh sách (mở file, xác nhận nó gọi thật) — `<impact>` bịa thì `files_modified` thiếu và plan sẽ vỡ scope lúc execute. Danh sách callers trống → chỉ pass khi PLAN ghi rõ đã tra và không có caller nào
   - BHV liệt kê ở `<impact>` mục "BHV có thể vỡ" đều có mặt trong `must_haves.preserved`
   - Test có sẵn liệt kê ở `<impact>` có lệnh chạy trong `<verify>` của task tương ứng
4. Fail bất kỳ mục nào → dừng, gọi `@gs-dev/workflows/plan-phase.md` Mode `plan_fix` — chỉ sửa PLAN này, không chạy event `planned`, không đụng PLAN khác của phase; sau khi sửa, chạy lại Bước 1 cho PLAN này. Không sang Bước 2 tới khi Bước 1 pass.
5. Pass toàn bộ → sang Bước 2.

## Bước 2 — Duyệt cùng user (trình bày 1 lúc)

1. Trình bày 1 lúc: overview PLAN (mục tiêu, `REQ-*` liên quan, wave/`depends_on`) kèm toàn bộ task theo đúng thứ tự trong PLAN — mỗi task gồm `read_first`, `action`, `verify`, `acceptance_criteria`. Chờ user approve.
2. User reject 1 task:
   - Ghi lại lý do reject.
   - Gọi `@gs-dev/workflows/plan-phase.md` Mode `task_fix` — chỉ sửa task đó, không chạy event `planned`, giữ nguyên các task đã approve và các plan khác.
   - Sau khi sửa, trình bày lại overview + toàn bộ task (bước 1) để user approve lại.
3. Overview và mọi task đều approve → PLAN này pass review.

## Nhiều PLAN trong phase

Khi PLAN hiện tại pass review (Bước 1 + Bước 2): không execute ngay. Còn PLAN khác trong phase chưa review → lặp lại Bước 1–2 cho PLAN kế tiếp. Chỉ khi mọi PLAN của phase đã pass review mới sang mục "Sau khi xong".

## Review lại 1 PLAN (gọi từ `review-execution.md` sau `plan_fix` lan truyền)

Chỉ chạy Bước 1 + cho user duyệt đúng các task vừa sửa của PLAN đó. Không chạy mục "Sau khi xong", không fire `plan_reviewed` (phase đang `executing`, Trạng thái plan giữ nguyên `todo`/`reviewed`). Pass → trả điều khiển về `review-execution.md`.

## Sau khi xong

Khi mọi PLAN của phase đã pass review:

1. Không ghi file review riêng.
2. Chạy `@gs-dev/workflows/update-state.md` (event `plan_reviewed`) cho từng PLAN.

## Xong khi

- [ ] Agent check (Bước 1) pass cho mọi PLAN của phase, gồm design gate (1.3a) khi có DESIGN và brownfield gate (1.3b) với PLAN có REQ `modify`/`remove`
- [ ] Overview + mọi task của mọi PLAN đã được user approve
- [ ] STATE next action trỏ tới execute-plan

## Tiếp theo

`@gs-dev/workflows/execute-plan.md` — thực thi các PLAN đã review, theo thứ tự wave/`depends_on`.
