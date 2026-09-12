---
description: gs-dev — tạo phase mới hoặc làm rõ REQ của phase đã có (chốt hiện trạng trước khi hỏi)
argument-hint: <phase-slug | mô tả yêu cầu thô>
---

Đọc và làm theo `gs-dev/workflows/explore-requirement.md`.

Đối số: `$ARGUMENTS`. Rỗng → hỏi user, không tự chọn phase.

Chọn mode theo đối số:

- Là **slug phase đã có** trong ROADMAP Phase Index → đi thẳng **Mode: làm rõ phase**.
- Là **mô tả thô** chưa ứng với phase nào → chạy **Mode: tạo phase mới** trước (chốt slug/tên/thứ tự/phụ thuộc qua `AskUserQuestion`), rồi tiếp **Mode: làm rõ phase**.

Bắt buộc theo đúng thứ tự của workflow đó:

- **Bước 0 (chốt hiện trạng) chạy trước mọi câu hỏi về mong muốn.** Xác định `Kind` cho từng REQ; `modify`/`remove` phải tra ra `Current` = `{cap}:BHV-NN` + `path:line` và `Regression guard`.
- Capability chưa được adopt → dừng, bảo user chạy `/gs:adopt one-capability <cap>` rồi quay lại.
- Không gán `Kind = add` khi chưa đọc code để loại trừ khả năng hành vi đó đã tồn tại.

Trước khi kết thúc (bước 8b): kiểm 3 trigger của `{phase}-DESIGN.md` — ≥2 phương án có blast radius khác nhau đáng kể / quyết định khó đảo (schema, contract API, thư viện nền, migration) / chạm ≥2 capability. Có trigger → tra blast radius từng phương án, cho user chọn qua `AskUserQuestion`, ghi `{phase}-DESIGN.md`. Không trigger nào → bỏ qua, đừng viết cho có.
