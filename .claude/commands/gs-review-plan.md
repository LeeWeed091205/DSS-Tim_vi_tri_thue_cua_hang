---
description: gs-dev — gate cứng - duyệt PLAN trước khi execute (agent-check + user approve)
argument-hint: <đường dẫn PLAN.md>
---

Đọc và làm theo `gs-dev/workflows/review-plan.md` cho PLAN: `$ARGUMENTS`

Đối số rỗng → liệt kê các PLAN chưa `reviewed` của phase đang làm và hỏi user chọn, không tự chọn.

Nhắc lại điều dễ bỏ:

- Bước 1 (agent tự check) phải pass **trước** khi trình bày cho user, gồm design gate (có DESIGN thì không task nào đi ngược phương án đã chốt, Câu hỏi còn mở đã thành `checkpoint:decision`) và brownfield gate: `must_haves.preserved` khớp `Regression guard`, `read_first` có path ghi ở `Current`, `<impact>` tra thật (mở file xác minh 1–2 caller).
- Fail → gọi `plan-phase` Mode `plan_fix` / `task_fix`, **không** chạy `update-state`, rồi check lại đúng PLAN đó.
- Phase có nhiều PLAN → review hết mọi PLAN rồi mới fire `plan_reviewed`; chưa xong thì chưa được execute cái nào.

Xong thì báo user: `/gs-execute <đường dẫn PLAN>`.
