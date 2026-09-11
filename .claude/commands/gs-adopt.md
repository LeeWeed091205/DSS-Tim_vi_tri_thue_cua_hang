---
description: gs-dev — adopt codebase có sẵn (brownfield) - điền PROJECT/RULES từ code thật, dựng inventory BHV
argument-hint: [one-capability <cap-slug>]
---

Đọc và làm theo `gs-dev/workflows/adopt-codebase.md`.

Chọn mode theo đối số:

- `$1` rỗng → **mode `full`**: chạy đủ Bước 1–7 (khoanh vùng repo code, điền PROJECT.md, derive RULES-BE/FE, dựng inventory capability, user duyệt 2 lượt, ghi file, báo cáo cái chưa tra ra được).
- `$1` = `one-capability` → **mode `one-capability`** cho capability `$2`: chỉ dựng đúng 1 `{cap}-CAPABILITY.md` + 1 dòng index. `$2` rỗng thì hỏi capability nào, không tự đoán.

Ràng buộc của workflow đó, đừng bỏ:

- Không sửa code, không tạo phase, không tạo `REQ-*`. Chỉ đọc code và ghi `.planning/`.
- Không ghi BHV không có bằng chứng dạng `path:line`.
- Không ghi đè giá trị user đã điền trong `PROJECT.md` mà không hỏi.
