# Workflow: Review Execution

Duyệt kết quả `execute-plan` cho 1 PLAN (code diff + SUMMARY) trước khi ghi nhận `plan_done`. Chạy sau `execute-plan`, trước `update-state`.

## Input

- `{phase}-{plan}-PLAN.md` và `{phase}-{plan}-SUMMARY.md` vừa ghi (bắt buộc)
- Code/diff đã thay đổi (theo `key-files` trong SUMMARY)
- `.planning/phases/{phase}/{phase}-REQUIREMENTS.md` (Acceptance của `REQ-*` liên quan)
- `.planning/capabilities/{cap}/{cap}-CAPABILITY.md` của capability PLAN chạm tới (bằng chứng của `BHV-*` trong `must_haves.preserved`)
- `.planning/PROJECT.md` mục App Runtime (`app_url`/dev server cmd/`test_accounts`) — cần khi PLAN đụng UI/FE (Bước 2)
- `.planning/RULES-BE.md`, `.planning/RULES-FE.md` (nếu tồn tại)
- `@gs-dev/references/e2e-script.md` (khi PLAN đụng UI/FE — Bước 2)

## Điều kiện tiên quyết

1. SUMMARY.md đã ghi xong (execute-plan mục "Sau khi xong task" bước 0–3).
2. Chưa chạy `update-state.md` event `plan_done` cho PLAN này.

## Bước 1 — Agent tự check

1. Đối chiếu SUMMARY với PLAN: mỗi task đạt `acceptance_criteria`; dòng `coverage` chỉ auto-pass khi `human_judgment: false` và mọi `verification` là `status: pass`; sai khác thực tế đã ghi ở Deviations; `requirements-completed` khớp `requirements:` của PLAN.
2. Với mỗi dòng `coverage` có `verification[].kind: unit`: xác nhận `ref` trỏ tới file test thật, chạy được bằng test runner thật của Stack (vd Vitest/Jest/JUnit) — không chấp nhận `tsc --noEmit`, `grep`, hay kiểm tra tĩnh khác đội lốt `kind: unit`. Không rõ ràng → fail mục này, yêu cầu sửa lại `kind` (`build`/`manual`) hoặc viết test thật.
3. Xác nhận SUMMARY có ghi kết quả chạy lại full test suite cuối PLAN (bước 0 của `execute-plan.md` mục "Sau khi xong task") và kết quả là pass; nếu có known-fail, xác nhận đã ghi rõ lý do ở Deviations — không chấp nhận full suite fail mà không có ghi chú.
4. Soi code đã sửa (`key-files.created/modified`): bug correctness, scope creep (đụng file ngoài `files_modified` của PLAN mà không giải thích), code thừa/không cần thiết, vấn đề bảo mật cơ bản; nếu `RULES-BE.md`/`RULES-FE.md` tồn tại, đối chiếu code với rule tương ứng (naming, layer, error handling, response format…) — bao gồm logic trùng lặp ≥2 nơi mà chưa tách hàm/component chung (mục Tái sử dụng code).
4b. Brownfield — PLAN có `REQ-*` `Kind = modify | remove`: xác nhận diff **sửa đúng chỗ code ghi ở Current** của block Delta, không phải thêm đường code thứ hai làm cùng việc (hàm/component/endpoint mới song song với cái cũ vẫn còn nguyên). Có đường code cũ bị bỏ lại không ai gọi → fail, yêu cầu xoá hoặc giải thích ở Deviations. `remove` → xác nhận hành vi cũ thật sự không còn gọi được, không chỉ bị ẩn ở UI. Caller mà `<impact>` ghi "không sửa, giữ tương thích" → xác nhận chữ ký/hành vi của nó không đổi. Có caller sửa mà không nằm trong `files_modified`/`<impact>` → fail (scope creep), trừ khi đã ghi ở Deviations kèm lý do.
4c. Với mỗi dòng `must_haves.preserved` của PLAN: chạy lại bằng chứng của `BHV-NN` đó (test path → chạy; `path:line` → đọc) để bắt regression sớm. Vỡ → fail Bước 1. Đây là check rẻ ở cấp plan; `verify-phase` vẫn kiểm lại toàn bộ `preserved` của phase cuối cùng.
5. Fail bất kỳ mục nào → gọi `@gs-dev/workflows/execute-plan.md` Mode `fix` với danh sách vấn đề đã liệt kê; sau khi sửa, chạy lại Bước 1. Không sang Bước 2 tới khi Bước 1 pass.
6. Nếu cùng một vấn đề vẫn fail sau khi đã fix lặp lại (không hội tụ), hoặc user chủ động yêu cầu dừng: dừng vòng lặp fix, chạy `@gs-dev/workflows/update-state.md` (event `plan_failed`) thay vì tiếp tục lặp vô hạn.
7. Pass toàn bộ → sang Bước 2.

## Bước 2 — Agent verify UI/FE (nếu PLAN đụng UI/FE) — script Playwright trước, MCP khi cần

1. Xác định PLAN có đụng UI/FE không, dựa vào SUMMARY (`subsystem: ui`, hoặc `key-files` chứa route/component FE, hoặc endpoint được FE gọi trực tiếp trong luồng vừa đổi). Không đụng UI/FE → skip bước này, ghi rõ lý do skip, sang Bước 3.
2. Đụng UI/FE → đọc `.planning/PROJECT.md` mục App Runtime. Thiếu `app_url`/dev server cmd → dừng lại, yêu cầu user điền trước khi tiếp tục — không đoán URL/lệnh.
3. Khởi động dev server (reuse nếu đã chạy sẵn) — theo `@gs-dev/references/e2e-script.md` mục "Reuse dev server".
4. Kiểm tra điều kiện dùng script — theo `@gs-dev/references/e2e-script.md` mục "Điều kiện dùng được". Đủ điều kiện → Bước 5. Không đủ (fallback) → Bước 6.
5. **Cách chính — script Playwright chạy qua Bash:** viết + chạy file `*.spec.ts` theo cấu trúc và path ở `@gs-dev/references/e2e-script.md`, phạm vi đúng **phần PLAN này vừa làm** (không phải toàn bộ must_haves của phase — việc đó thuộc `verify-phase.md`); mỗi `acceptance_criteria` của task liên quan UI trong PLAN ánh xạ ít nhất 1 `expect()` cụ thể. Fail → sang Bước 7 (debug) trước khi kết luận fail.
6. **Fallback — Playwright MCP step-by-step** (chỉ khi rơi vào điều kiện fallback ở Bước 4): dùng `browser_navigate`/`browser_click`/`browser_type`/`browser_snapshot` thao tác đúng như user thật qua UI, đi đúng luồng liên quan tới phần PLAN này vừa làm; đăng nhập bằng `test_accounts` nếu cần; chụp snapshot/screenshot ở bước quan trọng; quan sát response/lỗi từ BE (`browser_console_messages`/`browser_network_requests` khi cần).
7. Script fail → debug theo `@gs-dev/references/e2e-script.md` mục "Fail → debug trước khi kết luận fail" (đọc log/screenshot/error-context.md/trace trước; chỉ mở MCP tạm thời khi không đủ để xác định nguyên nhân, và chỉ tái hiện đúng đoạn bị fail — không toàn luồng); sửa rồi chạy lại — theo mục "Chạy lại sau khi fix" (chỉ target đúng `test()` bị fail qua `--grep`, trừ khi fix ảnh hưởng chung) tới khi pass hoặc xác nhận thật sự fail.
8. Fail (không hội tụ sau debug) → coi như fail Bước 1: gọi `@gs-dev/workflows/execute-plan.md` Mode `fix`, sau khi sửa quay lại chạy lại từ Bước 1. Sau khi Mode `fix` sửa xong quay lại Bước 2: chạy lại đúng `test()` bị fail (không chạy lại cả file trừ khi fix ảnh hưởng chung).
9. Pass hoặc skip (do không đụng UI/FE) → đóng browser MCP (nếu có mở ở Bước 6/7). KHÔNG tắt dev server dù tự khởi động ở bước 3 — để lại chạy cho PLAN kế tiếp trong cùng phase tái sử dụng và cho `verify-phase.md` dọn dẹp cuối cùng (theo `@gs-dev/references/e2e-script.md` mục "Reuse dev server") → sang Bước 3.

## Bước 3 — Duyệt cùng user

1. Trình bày: câu tóm tắt 1 dòng của SUMMARY, danh sách file đã đổi, kết quả agent-check (Bước 1 pass), kết quả kiểm chứng UI (Bước 2 — script hoặc MCP, pass/skip kèm lý do, evidence), diff quan trọng nếu có, và mục "Cần xem kỹ" của SUMMARY nếu có (các điểm cảm quan/thẩm mỹ từ task `checkpoint:human-verify`, gộp vào để user xem đúng 1 lần ở đây — không hỏi lại riêng).
2. User reject 1 điểm (bug/scope/thiếu sót):
   - Ghi lại lý do reject.
   - Gọi `@gs-dev/workflows/execute-plan.md` Mode `fix` — chỉ sửa đúng điểm đó.
   - Sau khi sửa, tiếp tục duyệt lại đúng điểm vừa sửa (không lặp lại các điểm đã approve).
   - Nếu cùng điểm bị reject lặp lại không hội tụ, hoặc user chủ động dừng: chạy `@gs-dev/workflows/update-state.md` (event `plan_failed`) thay vì lặp vô hạn.
3. User approve toàn bộ → PLAN này pass review-execution.

## Sau khi xong

Khi pass Bước 1 + Bước 2 + Bước 3:

1. Nếu Mode `fix` từng chạy, xác nhận SUMMARY (Deviations/Issues) đã phản ánh đúng thay đổi thực tế.
2. Lan truyền sang PLAN chưa execute:
   1. Lấy danh sách thay đổi lệch PLAN này: mục Deviations của SUMMARY + file/symbol/chữ ký hàm/endpoint/schema/route đã đổi khác so với PLAN (kể cả thay đổi do Mode `fix`).
   2. Không có sai khác nào → ghi "Ảnh hưởng PLAN khác: không có (không lệch PLAN)" vào SUMMARY, sang bước 3.
   3. Có → quét các PLAN cùng phase có Trạng thái plan `todo`/`reviewed` (ưu tiên PLAN có `depends_on` trỏ tới PLAN này): tìm tham chiếu tới từng mục đã lệch trong `<context>`, `<read_first>`, `<action>`, `<impact>`, `files_modified`, `must_haves`.
   4. Không PLAN nào bị ảnh hưởng → ghi "Ảnh hưởng PLAN khác: không có" vào SUMMARY, sang bước 3.
   5. Có PLAN bị ảnh hưởng → trình user: mỗi PLAN + điểm lệch (PLAN ghi gì / thực tế là gì). Không tự sửa PLAN khác khi user chưa đồng ý.
   6. User đồng ý → với từng PLAN đó: gọi `@gs-dev/workflows/plan-phase.md` Mode `plan_fix` (input = danh sách điểm lệch), rồi chạy lại `@gs-dev/workflows/review-plan.md` Bước 1 cho PLAN đó và cho user duyệt đúng các task vừa sửa. PLAN đó chưa pass lại review → không được execute.
   7. User không đồng ý / để sau → ghi danh sách PLAN + điểm lệch vào SUMMARY mục "Ảnh hưởng PLAN khác" và vào blocker của `{phase}-STATE.md` (qua bước 3), để `execute-plan` của PLAN đó thấy trước khi chạy.
   8. Không sửa lại PLAN hiện tại (đã execute) — SUMMARY Deviations là bản ghi thực tế của nó.
3. Chạy `@gs-dev/workflows/update-state.md` (event `plan_done`).

## Xong khi

- [ ] Agent check (Bước 1) pass
- [ ] Kiểm chứng UI (Bước 2 — script hoặc MCP) pass hoặc skip có lý do
- [ ] User đã approve (Bước 3)
- [ ] SUMMARY phản ánh đúng thực tế sau fix (nếu có)
- [ ] Đã quét PLAN chưa execute của phase; PLAN bị ảnh hưởng đã `plan_fix` + review lại, hoặc đã ghi vào SUMMARY + blocker
- [ ] STATE đã cập nhật (`plan_done`)

## Tiếp theo

Còn plan khác trong phase chưa `done` → `execute-plan` cho plan kế tiếp (theo wave/`depends_on`).
Mọi plan đã `done` → `@gs-dev/workflows/verify-phase.md`.
