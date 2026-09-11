# Phase Spec (Tùy chọn)

Không thuộc vòng lặp mặc định của Lean. Dùng khi một phase cần chốt phần WHAT trước khi plan-phase.

Output: `.planning/phases/{phase}/{phase}-SPEC.md`

Bên tiêu thụ (consumer): plan-phase (scope), verify-phase (acceptance).

## Template

```markdown
# Phase [X]: [Tên] — Specification

**Tạo lúc:** [ngày]
**Requirements:** [N] đã chốt

## Mục tiêu (Goal)
[Một câu đo lường được]

## Bối cảnh (Background)
[Hiện tại đã có gì]

## Requirements (Yêu cầu)

1. **[Nhãn]**: [Câu khẳng định kiểm chứng được]
   - Hiện tại (Current): […]
   - Mục tiêu (Target): […]
   - Acceptance: [Cách kiểm tra pass/fail]

## Ranh giới (Boundaries)

**Trong phạm vi (In scope):**
- […]

**Ngoài phạm vi (Out of scope):**
- […] — [vì sao]

## Ràng buộc (Constraints)
[…]

## Tiêu chí nghiệm thu (Acceptance Criteria)

- [ ] [Pass/fail]
- [ ] [Pass/fail]

---
*Tiếp theo: @gs-dev/workflows/plan-phase.md [{phase}]*
```

Mỗi requirement cần có đủ Current / Target / Acceptance. Không cho phép mục tiêu mơ hồ.

Brownfield: requirement `Kind = modify|remove` thì **Current** ở đây phải trỏ cùng `{cap}:BHV-NN` + `path:line` như block Delta chi tiết trong `{phase}-REQUIREMENTS.md` (xem `@gs-dev/references/requirements.md`) — SPEC là bản diễn giải, không phải nguồn thứ hai được phép lệch. Nguồn hiện trạng vẫn là `{cap}-CAPABILITY.md`.
