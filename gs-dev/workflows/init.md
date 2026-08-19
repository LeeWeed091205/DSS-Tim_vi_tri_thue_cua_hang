# Workflow: Init

Tạo `.planning/` từ template gs-dev.

## Input

- Tên project, mô tả 1 dòng, stack (hỏi nếu thiếu)
- `@gs-dev/references/project.md`
- `@gs-dev/references/roadmap.md` (Phase Index — global)
- `@gs-dev/references/state.md` (dashboard — global)
- `@gs-dev/references/requirements.md` (per-phase, cho phase đầu tiên)
- `@gs-dev/references/phase-state.md` (per-phase, cho phase đầu tiên)
- `@gs-dev/references/rules-be.md`, `@gs-dev/references/rules-fe.md` (chỉ dùng khi project là app)

## Các bước

1. Tạo `.planning/` và `.planning/phases/` nếu chưa có.
2. Nếu `.planning/PROJECT.md` chưa có, copy từ `references/project.md` và điền placeholder.
3. Hỏi user: "Project này có phải project app (có UI chạy được, cần dev server để verify) không?"
   - **Có** → hỏi `app_url` + cmd chạy app (`fe_dev_server_cmd`, `be_dev_server_cmd`, `be_url` nếu FE/BE khác origin); điền thẳng vào mục App Runtime của `.planning/PROJECT.md` (thay vì để trống). Sau đó copy `references/rules-be.md` → `.planning/RULES-BE.md` và `references/rules-fe.md` → `.planning/RULES-FE.md` — 2 file đã có rule base sẵn, không cần điền placeholder; chỉ bổ sung rule riêng của project (stack cụ thể, convention đặc thù) vào mục "Project-specific" khi cần, về sau cứ update thêm vào đó mỗi khi phát sinh.
   - **Không** → bỏ qua, giữ App Runtime để trống như bình thường, không tạo `RULES-BE.md`/`RULES-FE.md`.
4. Nếu `.planning/ROADMAP.md` chưa có, copy từ `references/roadmap.md`; định nghĩa slug + tên hiển thị + mục tiêu cho phase đầu tiên (append vào Phase Index, cột Thứ tự = 1).
5. Nếu `.planning/STATE.md` chưa có, copy từ `references/state.md` (dashboard); thêm dòng cho phase đầu tiên (`not_started`).
6. Tạo `.planning/phases/{phase}/` cho phase đầu tiên; copy `references/requirements.md` → `{phase}-REQUIREMENTS.md` (điền `REQ-*` ID), copy `references/phase-state.md` → `{phase}-STATE.md`.
7. Không ghi đè file đã điền trừ khi user gõ `overwrite`.
8. Set `{phase}-STATE.md` mục **Bước tiếp theo** trỏ tới chạy plan-phase cho phase đầu tiên; đồng bộ cột "Next action tóm tắt" tương ứng ở dashboard `STATE.md` global.

## Xong khi

- [ ] `.planning/PROJECT.md`, `ROADMAP.md` (Phase Index), `STATE.md` (dashboard) đã tồn tại
- [ ] Phase đầu tiên có `{phase}-REQUIREMENTS.md` với ≥1 `REQ-*` ID, và `{phase}-STATE.md`
- [ ] `{phase}-STATE.md` bàn giao (handoff) trỏ tới plan-phase
- [ ] Nếu là project app: App Runtime trong PROJECT.md đã điền; `RULES-BE.md`/`RULES-FE.md` đã tồn tại
