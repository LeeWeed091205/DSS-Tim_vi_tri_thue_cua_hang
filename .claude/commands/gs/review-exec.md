---
description: gs-dev — gate cứng - duyệt kết quả execute (diff + SUMMARY + smoke UI) trước khi ghi plan_done
argument-hint: <đường dẫn PLAN.md>
---

Đọc và làm theo `gs-dev/workflows/review-execution.md` cho PLAN: `$ARGUMENTS`

Đối số rỗng → hỏi PLAN nào, không tự chọn.

Nhắc lại điều dễ bỏ:

- Bước 1 gồm check brownfield: diff phải **sửa đúng chỗ code ở `Current`**, không tạo đường code thứ hai song song; mỗi dòng `must_haves.preserved` phải chạy lại bằng chứng của BHV đó.
- `kind: unit` trong SUMMARY phải là test thật chạy được bằng test runner của Stack — không chấp nhận `tsc`/`grep` đội lốt.
- PLAN đụng UI/FE → Bước 2 smoke bằng script Playwright (fallback MCP), phạm vi đúng phần PLAN này vừa làm. Không tắt dev server ở bước này.
- Fail lặp không hội tụ, hoặc user dừng → event `plan_failed`, không lặp vô hạn.
- Trước `plan_done`: code lệch PLAN (Deviations, fix đổi symbol/chữ ký/API/schema) → quét PLAN `todo`/`reviewed` cùng phase; PLAN bị ảnh hưởng → trình user, đồng ý thì `plan_fix` + review-plan lại PLAN đó. Không tự sửa PLAN khác, không sửa PLAN vừa execute.

Pass hết 3 bước thì tự chạy `update-state` event `plan_done`. Còn plan khác → `/gs:execute <plan kế tiếp>`; hết plan → `/gs:verify <phase>`.
