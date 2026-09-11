# Workflow: Init

Tạo `.planning/` từ template gs-dev.

## Input

- Tên project, mô tả 1 dòng, stack (hỏi nếu thiếu)
- `@gs-dev/references/project.md`
- `@gs-dev/references/roadmap.md` (Phase Index — global)
- `@gs-dev/references/state.md` (dashboard — global)
- `@gs-dev/references/capabilities-index.md` (index capability — global)
- `@gs-dev/references/rules-be.md`, `@gs-dev/references/rules-fe.md` (chỉ dùng khi project là app)

## Các bước

1. Tạo `.planning/` và `.planning/phases/` nếu chưa có.
2. Nếu `.planning/PROJECT.md` chưa có, copy từ `references/project.md` và điền placeholder.
3. Hỏi user: "Project này có phải project app (có UI chạy được, cần dev server để verify) không?"
   - **Có** → hỏi `app_url` + cmd chạy app (`fe_dev_server_cmd`, `be_dev_server_cmd`, `be_url` nếu FE/BE khác origin); điền thẳng vào mục App Runtime của `.planning/PROJECT.md` (thay vì để trống). Sau đó copy `references/rules-be.md` → `.planning/RULES-BE.md` và `references/rules-fe.md` → `.planning/RULES-FE.md` — 2 file đã có rule base sẵn, không cần điền placeholder; chỉ bổ sung rule riêng của project (stack cụ thể, convention đặc thù) vào mục "Project-specific" khi cần, về sau cứ update thêm vào đó mỗi khi phát sinh.
   - **Không** → bỏ qua, giữ App Runtime để trống như bình thường, không tạo `RULES-BE.md`/`RULES-FE.md`.
4. Nếu `.planning/ROADMAP.md` chưa có, copy từ `references/roadmap.md` (Phase Index để trống — chưa có phase nào).
5. Nếu `.planning/STATE.md` chưa có, copy từ `references/state.md` (dashboard để trống — chưa có phase nào).
6. Nếu `.planning/CAPABILITIES.md` chưa có, copy từ `references/capabilities-index.md` (Index để trống — chưa có capability nào). Greenfield thì capability sinh dần qua `@gs-dev/workflows/sync-capabilities.md` mỗi khi một phase pass verify.
7. Không ghi đè file đã điền trừ khi user gõ `overwrite`.

## Xong khi

- [ ] `.planning/PROJECT.md`, `ROADMAP.md` (Phase Index rỗng), `STATE.md` (dashboard rỗng), `CAPABILITIES.md` (Index rỗng) đã tồn tại
- [ ] Nếu là project app: App Runtime trong PROJECT.md đã điền; `RULES-BE.md`/`RULES-FE.md` đã tồn tại

## Tiếp theo

Chưa có phase nào — tạo phase đầu tiên (và mọi phase sau) qua `@gs-dev/workflows/explore-requirement.md` (Mode: tạo phase mới).

**Project đã có code sẵn (brownfield)?** `init.md` này chỉ dựng khung rỗng cho greenfield. Repo đã có code thì chạy `@gs-dev/workflows/adopt-codebase.md` ngay sau đây — nó điền PROJECT.md từ code thật (Stack, Architecture Snapshot, App Runtime), derive `RULES-BE.md`/`RULES-FE.md` từ convention thật, và dựng inventory capability ban đầu. Bỏ qua bước đó thì `plan-phase` sẽ phải đoán hiện trạng.
