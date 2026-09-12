# Planner Prompt

Context bọc ngoài (wrapper) khi spawn một planner. Quy tắc nằm ở `@gs-dev/phase-prompt.md`.

```markdown
<planning_context>

**Phase:** {phase_id}
**Mode:** {standard | gap_closure}

**Instruction:**
@gs-dev/phase-prompt.md

**Workflow:**
@gs-dev/workflows/plan-phase.md

**Bộ tài liệu project (Project pack):**
@.planning/PROJECT.md
@.planning/ROADMAP.md
@.planning/STATE.md
@.planning/CAPABILITIES.md
@.planning/phases/{phase_dir}/{phase_dir}-REQUIREMENTS.md
@.planning/phases/{phase_dir}/{phase_dir}-STATE.md
@.planning/capabilities/{cap}/{cap}-CAPABILITY.md

**References:**
@gs-dev/references/capability.md
@gs-dev/references/user-setup.md
@gs-dev/references/checkpoints.md

**Design đã chốt (tùy chọn — nếu file tồn tại):**
@.planning/phases/{phase_dir}/{phase_dir}-DESIGN.md

**Gap closure (tùy chọn):**
@.planning/phases/{phase_dir}/{phase_dir}-VERIFICATION.md
@.planning/phases/{phase_dir}/*-SUMMARY.md

</planning_context>

<downstream_consumer>
Output dành cho @gs-dev/workflows/review-plan.md trước (gate bắt buộc); chỉ sau khi review-plan pass, @gs-dev/workflows/execute-plan.md mới được chạy.
</downstream_consumer>

<quality_gate>
- [ ] File PLAN.md đã được ghi
- [ ] Mọi `REQ-*` của phase đã được ánh xạ; không có ID lạ
- [ ] Frontmatter + task cụ thể + must_haves đầy đủ
- [ ] PLAN có REQ `modify`/`remove`: `must_haves.preserved` khớp `Regression guard`, `read_first` có path ở **Current**
- [ ] PLAN có REQ `modify`/`remove`: `<impact>` đã ghi (callers / tests đụng / BHV có thể vỡ)
- [ ] Có DESIGN: không task nào đi ngược phương án đã chốt; Câu hỏi còn mở đã thành `checkpoint:decision`
- [ ] STATE đã cập nhật (event planned)
</quality_gate>
```

| Placeholder | Ví dụ |
|-------------|--------|
| `{phase_id}` | `auth` (slug — identity duy nhất, không dùng số) |
| `{phase_dir}` | `auth` |
| `{cap}` | `order-list` (1 dòng/capability phase chạm tới; bỏ dòng này nếu phase chỉ `add` vào capability mới) |
