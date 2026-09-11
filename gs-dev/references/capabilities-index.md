# Template CAPABILITIES.md

Copy sang `.planning/CAPABILITIES.md` qua `@gs-dev/workflows/adopt-codebase.md` (brownfield) hoặc `@gs-dev/workflows/init.md` (greenfield — bảng để trống).

File này là **index global** của các capability — song song với `ROADMAP.md` (index của phase). Nội dung chi tiết từng capability nằm ở `.planning/capabilities/{cap}/{cap}-CAPABILITY.md` (xem `@gs-dev/references/capability.md`).

Vì sao cần index riêng: `explore-requirement`/`plan-phase` phải biết capability nào đang tồn tại **trước** khi quyết định một `REQ-*` là `add` hay `modify`. Đọc 1 index rẻ hơn liệt kê thư mục rồi mở từng file.

## Template

```markdown
# Capabilities

## Index

| Capability | Tên hiển thị | Purpose (1 câu) | # BHV | Thư mục |
|-----------|------|------|-------|-----------|
| `[slug]` | `[Tên hiển thị]` | `[…]` | `[N]` | `.planning/capabilities/[slug]/` |

**Capability** (slug): identity duy nhất — không dùng số, khớp đúng tên folder.
**# BHV**: số behavior đang có, thuần hiển thị để biết capability nào còn rỗng/mỏng.
```

## Quy tắc ghi (team nhiều người)

- Capability mới → **luôn append** 1 dòng cuối bảng, không insert giữa, không resort.
- Cột `# BHV` là derived — lệch với file `{cap}-CAPABILITY.md` thì tin file capability, ghi lại cột này theo đó. Không merge tay 2 bản số khác nhau.
- Conflict lúc merge → xem `@gs-dev/references/merge-conflict.md`.
