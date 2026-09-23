# Workflow: Execute Plan

Thực thi một `.planning/phases/{phase}/{phase}-{plan}-PLAN.md`.

## Input

- Đường dẫn tới PLAN.md (bắt buộc)
- `@gs-dev/references/summary.md`
- `@gs-dev/references/checkpoints.md` (nếu có task `checkpoint:*`)
- `@gs-dev/references/user-setup.md` (nếu `user_setup` không rỗng)
- `.planning/RULES-BE.md`, `.planning/RULES-FE.md` (nếu tồn tại)

## Điều kiện tiên quyết

1. Xác nhận STATE có Trạng thái plan = `reviewed` cho PLAN này (xem `@gs-dev/workflows/review-plan.md`); nếu chưa, dừng lại và chạy review-plan trước — trừ khi user ghi đè.
2. Đọc frontmatter, `<impact>` (nếu có) và task của PLAN.
3. Đọc các file liệt kê trong `<context>`.
4. Nếu có set `depends_on`, xác nhận SUMMARY trước đó đã tồn tại (trừ khi user ghi đè). SUMMARY đó có mục "Ảnh hưởng PLAN khác" nhắc tới PLAN này mà chưa xử lý (hoặc `{phase}-STATE.md` có blocker tương ứng) → dừng, báo user chọn `plan_fix` PLAN này trước hay chạy tiếp theo PLAN cũ.
5. Nếu `user_setup` cần secret/env còn thiếu, ghi `{phase}-USER-SETUP.md`, chạy `@gs-dev/workflows/update-state.md` (event `blocked`) để ghi vào bảng Blocker & setup cần user, rồi tạm dừng.

## Quy tắc

0. Trước task đầu tiên: chạy `@gs-dev/workflows/update-state.md` (event `plan_started`) để đánh dấu Trạng thái plan → `in_progress`.
1. Chạy task theo đúng thứ tự.
2. Với mỗi task `auto`: đọc `<read_first>`, implement `<action>`, đạt `<verify>` và `<acceptance_criteria>`. Code viết ra phải tuân `RULES-BE.md`/`RULES-FE.md` tương ứng nếu file đó tồn tại (layer, naming, error handling, response format… theo đã khai).
2b. Trước khi viết logic mới: tìm hàm/component/service đã có trong codebase làm việc tương tự — dùng lại. Nếu logic giống đang lặp ≥2 nơi (do task trước đó trong cùng PLAN, task khác, hoặc phase phụ thuộc qua `depends_on`), tách ra hàm/component dùng chung trước khi viết thêm bản mới — không copy-paste rồi sửa nhỏ (xem `RULES-BE.md`/`RULES-FE.md` mục Tái sử dụng code).
2c. Nếu `<action>`/`<read_first>` tham chiếu "giống màn X" / "logic phase Y" mà chưa có path cụ thể: tra theo nguồn cấu trúc trước — `{phase}-SUMMARY.md` của Y (`key-files`, `must_haves.artifacts`) và ROADMAP (tên/mục tiêu phase Y) — để xác định đúng file/hàm. Chỉ grep/tự tìm text tự do trong codebase khi các nguồn đó không đủ hoặc thiếu.
2d. PLAN có `<impact>`: coi danh sách ở đó là phạm vi đã được duyệt. Sửa caller nào thì caller đó phải có trong `files_modified`; phát hiện caller **chưa** được liệt kê mà bắt buộc phải sửa → không tự sửa lan ra: ghi vào Deviations của SUMMARY và trả về `review-execution.md` xử lý (scope của plan đã qua gate user, mở rộng âm thầm là scope creep). Caller mà `<impact>` ghi "không sửa, giữ tương thích" → giữ đúng chữ ký/hành vi cũ cho nó.
3. Task `auto` đụng business logic: viết kèm unit test thật cùng lúc với code (xem `@gs-dev/phase-prompt.md` mục "Unit test cho task auto"); test pass là một phần `acceptance_criteria` — task đó chưa tính `done` nếu test fail.
4. Với `checkpoint:decision`/`checkpoint:human-action`: chạy `@gs-dev/workflows/update-state.md` (event `checkpoint`) để ghi blocker + resume-signal vào STATE, rồi theo `checkpoints.md`; tạm dừng tới khi có resume-signal.
4b. Với `checkpoint:human-verify`: **không** dừng. Ghi `what-built`/`how-to-verify` vào mục "Cần xem kỹ" của SUMMARY (xem `references/summary.md`), chạy tiếp task kế tiếp ngay — user sẽ xem đúng 1 lần ở `review-execution.md` Bước 3, không hỏi lại giữa lúc chạy.
5. Không mở rộng scope. Ghi các fix cần thiết vào mục Deviations của SUMMARY.
6. Một lần chạy = một file PLAN. Các plan cùng wave, không trùng file, có thể chạy song song dưới một orchestrator cha.

## Sau khi xong task

0. Sau khi mọi task trong PLAN đã hoàn thành (không còn task nào đang chờ, kể cả checkpoint): chạy lại toàn bộ test suite liên quan tới PLAN này (mọi unit test đã viết ở các task + test có sẵn đụng tới `files_modified` + mọi test liệt kê ở `<impact>` mục "tests đụng") để bắt regression. Ghi rõ lệnh đã chạy và kết quả pass/fail.
1. Test suite fail → coi task tương ứng chưa `done`; quay lại sửa, không được ghi SUMMARY tới khi suite pass — trừ khi fail đó là known-fail đã xác định rõ nguyên nhân ngoài phạm vi PLAN này; khi đó ghi rõ vào Deviations của SUMMARY kèm lý do, không được bỏ qua âm thầm.
2. Test suite pass (hoặc known-fail đã ghi rõ) → ghi `{phase}-{plan}-SUMMARY.md` theo `references/summary.md`.
3. Copy `requirements` của plan → `requirements-completed`.
4. Chạy `@gs-dev/workflows/review-execution.md` — review pass thì workflow đó tự chạy `update-state.md` (event `plan_done`).

## Mode: fix (gọi từ `review-execution.md` khi review fail)

1. Input: PLAN.md, SUMMARY.md, danh sách vấn đề fail (agent-check hoặc user reject).
2. Chỉ sửa đúng vấn đề đã liệt kê — không mở rộng scope, không đụng task/file khác ngoài vấn đề đó (trừ khi vấn đề chính là scope creep cần revert).
3. Cập nhật SUMMARY (Deviations/Issues) nếu hành vi thực tế đổi sau fix. Fix đổi file/symbol/chữ ký hàm/endpoint/schema/route so với PLAN → ghi rõ tên cũ → tên mới vào Deviations (`review-execution.md` mục "Sau khi xong" dùng danh sách này để quét PLAN chưa execute).
4. Không chạy `update-state.md` ở mode này.
5. Trả điều khiển về `@gs-dev/workflows/review-execution.md`, tiếp tục đúng bước vừa fail.

## Xong khi

- [ ] Mọi task đã hoàn thành (hoặc tạm dừng ở checkpoint)
- [ ] Test suite cuối PLAN đã pass (hoặc known-fail đã ghi rõ lý do trong Deviations)
- [ ] SUMMARY đã ghi
- [ ] `review-execution.md` đã pass
- [ ] STATE đã cập nhật

## Tiếp theo

`@gs-dev/workflows/review-execution.md` cho PLAN vừa xong.
Sau khi review-execution pass và update-state chạy: còn plan → thực thi theo wave / `depends_on`; mọi plan xong → `@gs-dev/workflows/verify-phase.md`.
