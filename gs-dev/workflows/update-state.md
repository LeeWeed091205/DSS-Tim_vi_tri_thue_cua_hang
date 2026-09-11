# Workflow: Update State

Duy trì trạng thái phase — nguồn thật là `.planning/phases/{phase}/{phase}-STATE.md` (per-phase, chi tiết), đồng bộ tóm tắt sang `.planning/STATE.md` (dashboard global, 1 dòng/phase). Tách 2 tầng để nhiều người làm phase khác nhau không cùng ghi 1 file — xem `@gs-dev/references/merge-conflict.md`.

## Input

- Phase (slug) liên quan tới event (bắt buộc — mọi event đều thuộc đúng 1 phase)
- Event: `explored` | `planned` | `plan_reviewed` | `plan_started` | `plan_done` | `plan_failed` | `checkpoint` | `phase_verified` | `blocked`
- Đường dẫn PLAN / SUMMARY / VERIFICATION liên quan
- `@gs-dev/references/phase-state.md` (hợp đồng section per-phase — section contract)
- `@gs-dev/references/state.md` (hợp đồng section dashboard global)

## Luôn cập nhật (ghi tầng per-phase trước, dashboard sau)

**Tầng 1 — `{phase}-STATE.md` (nguồn thật):**
1. **Hiện tại (Current)**: Trạng thái phase, Bước tiếp theo, Cập nhật lần cuối
2. **Trạng thái plan** / **Bao phủ requirement** / **Decisions log** / **Blocker** — đúng phần liên quan tới event
3. **Context cho lượt agent tiếp theo** (ngắn gọn, hành động được ngay, scope đúng phase này)

**Tầng 2 — `.planning/STATE.md` (dashboard global, đồng bộ lại — không tự suy diễn thêm):**
4. Đúng **1 dòng** của phase này: Trạng thái, Next action tóm tắt, Blocker tóm tắt — copy nguyên từ tầng 1
4b. Phase vừa chuyển sang `done`: xoá dòng đó khỏi bảng **Tiến độ theo phase**, append 1 dòng vào bảng **Lịch sử phase (đã done)** (Phase | Ngày done | Verification | Thư mục). Thư mục phase giữ nguyên chỗ cũ — các phase sau còn đọc `{phase}-SUMMARY.md` của nó
5. Không đổi dòng của phase khác, không resort bảng — chỉ sửa đúng dòng của phase đang xử lý

## Theo từng event (ghi vào `{phase}-STATE.md`, rồi đồng bộ dòng tương ứng ở dashboard)

| Event | Cập nhật |
|-------|---------|
| `explored` | `{phase}-SPEC.md` đã ghi; cột Acceptance + `Kind`/`Capability` + block Delta chi tiết trong `{phase}-REQUIREMENTS.md` cập nhật ở REQ đã làm rõ; Trạng thái phase không đổi (explore-requirement không set `planning` — việc đó thuộc `plan-phase`); next = plan-phase |
| `planned` | Dòng plan → `todo`; REQ coverage → `planned`; Trạng thái phase → `reviewing`; next = review-plan |
| `plan_reviewed` | Event này chỉ fire sau khi mọi PLAN của phase đã pass review (xem `review-plan.md`). Cấp plan: dòng plan (bảng Trạng thái plan) → `reviewed`. Cấp phase: Trạng thái phase `reviewing` → `executing`, Bước tiếp theo → execute plan/wave đầu tiên |
| `plan_started` | Fire khi `execute-plan.md` bắt đầu chạy task đầu tiên của PLAN. Plan → `in_progress`. Trạng thái phase giữ nguyên (`executing`) |
| `plan_done` | Plan → `done` + link SUMMARY; REQ → `done` khi các plan sở hữu đã done; nếu đây là plan cuối cùng của phase → `done` → Trạng thái phase `executing` → `verifying`, next = verify-phase; nếu còn plan khác chưa `done` → Trạng thái phase giữ `executing`, next = plan tiếp theo |
| `plan_failed` | Fire khi `review-execution.md` không thể đóng được vấn đề sau fix lặp lại, hoặc user chủ động dừng plan. Plan → `failed`; ghi lý do + blocker; Trạng thái phase → `blocked`; next = chờ user quyết định (sửa tay / plan lại / bỏ qua) |
| `checkpoint` | Plan → `checkpoint`; blocker + resume-signal; Trạng thái phase giữ `executing`; next = chờ user |
| `phase_verified` | Kết quả pass → Trạng thái phase `verifying` → `done`; bảng Verification. Pass thì dòng dashboard chuyển từ bảng Tiến độ sang bảng **Lịch sử phase** (rule "Luôn cập nhật" 4b), và `verify-phase.md` đã chạy `sync-capabilities.md` **trước** event này — nếu tầng capability chưa được ghi thì dừng, chạy sync trước, không set `done` (phase `done` mà hiện trạng chưa ghi làm phase sau đoán lại từ code). Kết quả gaps → Trạng thái phase `verifying` → `planning` (fix plan mới qua `plan-phase` mode `gap_closure`), bảng Verification; next = phase tiếp theo hoặc fix plan |
| `blocked` | Phase `blocked`; bảng blocker |

## Checklist

```
[ ] {phase}-STATE.md: Bảng Current còn mới (fresh)
[ ] {phase}-STATE.md: Trạng thái plan + link SUMMARY chính xác
[ ] {phase}-STATE.md: REQ coverage khớp thực tế
[ ] {phase}-STATE.md: Decisions / blocker cập nhật
[ ] {phase}-STATE.md: Bàn giao cho agent tiếp theo hành động được ngay
[ ] Dashboard STATE.md: đúng 1 dòng của phase này đã đồng bộ khớp {phase}-STATE.md — không đụng dòng phase khác
[ ] Phase vừa `done`: dòng đã chuyển sang bảng Lịch sử phase, không còn ở bảng Tiến độ
```

Giữ cả 2 tầng ngắn gọn. Chi tiết thuộc về SUMMARY / VERIFICATION.
