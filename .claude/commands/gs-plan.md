---
description: gs-dev — lập PLAN cho một phase (impact + preserved + must_haves)
argument-hint: <phase-slug> [gap_closure]
---

Đọc và làm theo `gs-dev/workflows/plan-phase.md`, kèm `gs-dev/phase-prompt.md` cho định dạng và Agent Checklist của `PLAN.md`.

Đối số: phase = `$1`. Rỗng → hỏi user, không tự chọn phase.

Mode:

- `$2` rỗng → chạy bình thường.
- `$2` = `gap_closure` → **Mode: gap_closure**: đọc `{phase}-VERIFICATION.md` + các SUMMARY, chỉ tạo fix plan cho các gap đã liệt kê, vẫn fire event `planned` để phase quay lại `reviewing` và đi lại đủ 2 gate.

Điều kiện tiên quyết phải kiểm trước khi viết file, đừng bỏ qua:

- Mọi `REQ-*` có `Kind` + `Capability`; thiếu → dừng, bảo user chạy `/gs-explore <phase>`.
- REQ `modify`/`remove` phải có block **Delta chi tiết** với `Current` trỏ `{cap}:BHV-NN` thật và có `path:line`; thiếu → dừng.
- Tra **blast radius** rồi ghi `<impact>`; copy `Regression guard` vào `must_haves.preserved`.
- Không tự bịa `REQ-*`.

Xong thì báo user lệnh tiếp theo: `/gs-review-plan <đường dẫn PLAN vừa ghi>`.
