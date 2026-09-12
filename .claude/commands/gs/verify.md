---
description: gs-dev — kiểm chứng phase (preserved trước, truths sau) rồi ghi tầng hiện trạng
argument-hint: <phase-slug>
---

Đọc và làm theo `gs-dev/workflows/verify-phase.md` cho phase: `$ARGUMENTS`

Đối số rỗng → hỏi phase nào, không tự chọn.

Thứ tự bắt buộc:

1. **Kiểm `must_haves.preserved` trước `truths`.** Vỡ 1 dòng `preserved` = **gap**, phase không được `done` dù mọi truth mới đều pass.
2. Truth có tiền tố `[e2e]` → kiểm qua UI thật (script Playwright trước, MCP khi fallback). Thiếu App Runtime trong `PROJECT.md` → dừng, hỏi user điền, **không đoán URL/lệnh**.
3. Ghi `{phase}-VERIFICATION.md`, trình bày cho user duyệt.
4. Pass → copy mục **Quyết định** của `{phase}-DESIGN.md` (nếu có) sang `PROJECT.md` → Key decisions, rồi chạy `sync-capabilities` (ghi BHV), **rồi mới** `update-state` event `phase_verified`. Gaps → bỏ qua sync, tầng hiện trạng giữ nguyên.

Có gaps thì báo user: `/gs:plan <phase> gap_closure`.
