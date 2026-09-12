---
description: gs-dev — thực thi một PLAN (code + test + SUMMARY)
argument-hint: <đường dẫn PLAN.md>
---

Đọc và làm theo `gs-dev/workflows/execute-plan.md` cho PLAN: `$ARGUMENTS`

Đối số rỗng → hỏi PLAN nào, không tự chọn.

Trước khi chạy task đầu tiên:

- Xác nhận STATE có trạng thái plan = `reviewed`. Chưa thì dừng, bảo user chạy `/gs:review-plan <path>` trước — trừ khi user ghi đè rõ ràng.
- Đọc `<impact>` của PLAN (nếu có): đó là phạm vi đã được duyệt. Caller chưa liệt kê mà bắt buộc phải sửa → ghi Deviations, không tự sửa lan.

Đang ở chat mới sau khi dừng vì checkpoint: lệnh này chính là bước "attach lại workflow + PLAN". Sau khi nó đọc xong, đưa **resume-signal** (vd `approved`) để chạy tiếp.

Xong thì tự chạy tiếp `review-execution` — báo user nếu cần chạy tay: `/gs:review-exec <đường dẫn PLAN>`.
