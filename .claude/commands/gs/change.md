---
description: gs-dev — lane nhẹ cho việc nhỏ (1 file CHANGE, 2 gate, không cần phase)
argument-hint: <mô tả việc cần làm>
---

Đọc và làm theo `gs-dev/workflows/quick-change.md` cho việc: `$ARGUMENTS`

Đối số rỗng → hỏi user làm gì, không tự chọn.

Kiểm **điều kiện dùng lane** trước tiên, bằng con số thật tra được, không phải ước lượng. Phải đúng **tất cả**: ≤3 task, ≤5 file, 1 subsystem, ≤1 capability, không cần truth `[e2e]`, không cần `user_setup`, không đụng file của phase đang làm dở. Sai một dòng → dừng, bảo user đi lane phase: `/gs:explore <mô tả>`.

Phần brownfield không được cắt:

- `kind = modify|remove` bắt buộc có `Current` = `{cap}:BHV-NN` + `path:line`; tra không ra thì chưa được bắt đầu.
- `must_haves.preserved` rỗng khi `modify`/`remove` là lỗi, không phải "không có gì cần giữ".
- Xong (`status: done`) mới chạy `sync-capabilities` mode `change`, rồi ghi 1 dòng mục **Changes** của `.planning/STATE.md`.

Vượt ngưỡng giữa đường → `status: graduated`, giữ file CHANGE làm dấu vết, báo user chạy `/gs:explore` để mở phase mang theo `Current` + `Impact` đã tra.
