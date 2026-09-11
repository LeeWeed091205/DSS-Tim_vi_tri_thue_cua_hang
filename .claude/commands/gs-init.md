---
description: gs-dev — khởi tạo .planning/ cho project (khung rỗng, chưa tạo phase nào)
argument-hint: [tên project] [stack] [goal]
---

Đọc và làm theo `gs-dev/workflows/init.md`.

Đối số (nếu có): `$ARGUMENTS` — tên project / stack / goal. Thiếu thì hỏi user, không tự đặt tên hộ.

Nhớ 2 điều của workflow đó:

- Phải hỏi "project này có phải project app không" để quyết định điền App Runtime và tạo `RULES-BE.md`/`RULES-FE.md`.
- `init` **không tạo phase nào**. Xong thì báo user bước tiếp theo: repo đã có code sẵn → `/gs-adopt`; repo trống → `/gs-explore <mô tả yêu cầu đầu tiên>`.
