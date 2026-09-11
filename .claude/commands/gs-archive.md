---
description: gs-dev — dọn thư mục phase/change đã xong sang _archive (tùy chọn, quét ref trước khi move)
argument-hint: <slug> [slug...]
---

Đọc và làm theo `gs-dev/workflows/archive-phase.md` cho: `$ARGUMENTS`

Đối số rỗng → liệt kê phase `done` và change `done`/`graduated` đang có, hỏi user chọn. **Không tự chọn hộ** — đây là bước tùy chọn, do user quyết.

Bắt buộc theo đúng thứ tự:

1. Từ chối phase mà phase đang sống còn khai ở `Phụ thuộc:`, và change đang `in_progress` chạm cùng capability.
2. **Quét và sửa mọi reference tới path cũ trước khi move** — trong `capabilities/`, các phase khác, `changes/`, và 4 file global. Reference nằm trong file của phase đang sống → dừng, báo user, archive sau.
3. Move thư mục, sửa cột **Thư mục** của dòng ROADMAP (giữ nguyên dòng), cập nhật bảng Lịch sử phase / Changes.
4. Quét lại lần nữa xác nhận không còn path cũ.

Không xoá gì. Để lại vài phase gần nhất ở chỗ cũ — đó là các phase hay bị tra lại nhất.
