# Template ROADMAP.md

Copy sang `.planning/ROADMAP.md` qua `@gs-dev/workflows/init.md`.

File này chỉ còn **Phase Index** — mục tiêu tóm tắt, đường dẫn. Nội dung chi tiết từng phase (Requirements, Gợi ý chia plan, Phase must-haves, Phụ thuộc) nằm ở `.planning/phases/{phase}/{phase}-REQUIREMENTS.md` — xem `@gs-dev/references/requirements.md`. Trạng thái sống của phase (đang làm gì, blocker gì) chỉ hiển thị ở dashboard `.planning/STATE.md` — không lặp lại ở đây để tránh 2 nơi hiển thị trạng thái, 1 nơi cập nhật còn nơi kia bị bỏ quên/lệch.

# Roadmap

## Phase Index (Danh mục phase)

| Phase | Tên hiển thị | Mục tiêu | Thứ tự | Thư mục |
|-------|------|------|------|-----------|
| `foundation` | `Foundation` | `[…]` | 1 | `.planning/phases/foundation/` |
| `[slug]` | `[Tên hiển thị]` | `[…]` | 2 | `.planning/phases/[slug]/` |

**Thứ tự**: cột thuần hiển thị/gợi ý execution order cho người đọc — đổi tự do bất kỳ lúc nào, không file nào khác tham chiếu tới giá trị này.

**Phase** (slug): là identity duy nhất của phase — không dùng số. Slug phải khớp đúng tên folder `.planning/phases/<slug>/`.

## Quy tắc ghi (team nhiều người)

- Phase mới → **luôn append** 1 dòng ở cuối bảng, không insert giữa/reorder — tránh conflict khi nhiều PR cùng thêm phase một lúc.
- Không renumber/reorder hàng loạt — chỉ cột **Thứ tự** của 1 dòng cụ thể được sửa tự do.
- Conflict lúc merge (trùng slug, trùng vị trí append...) → xem `@gs-dev/references/merge-conflict.md`.
