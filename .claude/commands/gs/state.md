---
description: gs-dev — ép cập nhật STATE theo event (bình thường các workflow tự chạy)
argument-hint: <event> <phase-slug> [plan-id]
---

Đọc và làm theo `gs-dev/workflows/update-state.md`.

Đối số: event = `$1`, phase = `$2`, plan (nếu event thuộc cấp plan) = `$3`.

Event hợp lệ: `explored` | `planned` | `plan_reviewed` | `plan_started` | `plan_done` | `plan_failed` | `checkpoint` | `phase_verified` | `blocked`. Sai hoặc thiếu event/phase → hỏi user, không tự suy.

Thứ tự ghi không được đảo:

1. Ghi `{phase}-STATE.md` (nguồn thật): Hiện tại, bảng liên quan tới event, Decisions/Blocker, **Context cho lượt agent tiếp theo**.
2. Rồi mới đồng bộ **đúng 1 dòng** của phase đó ở `.planning/STATE.md`. Không đụng dòng phase khác, không resort bảng.
3. Phase vừa sang `done` → chuyển dòng đó từ bảng Tiến độ sang bảng **Lịch sử phase**.

Lưu ý: lệnh này hiếm khi cần gõ tay — `plan-phase`, `review-plan`, `execute-plan`, `review-execution`, `verify-phase` đều tự chạy nó. Dùng khi STATE bị cũ hoặc lệch thực tế.
