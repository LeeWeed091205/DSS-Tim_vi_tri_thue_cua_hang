# Workflow: Quick Change (lane nhẹ)

Làm một việc **nhỏ** từ đầu đến cuối trong 1 file: `.planning/changes/{change}/{change}-CHANGE.md`. Thay cho vòng `explore → plan → review-plan → execute → review-execution → verify` khi việc nhỏ tới mức bộ 4 file của lane phase là thủ tục rỗng.

Lane này **không** nới lỏng phần brownfield: `kind = modify|remove` vẫn phải tra ra hiện trạng có `path:line`, vẫn có `preserved`, vẫn sync capability khi xong. Cái được cắt là số file và số gate, không phải độ chắc.

## Input

- Mô tả việc cần làm (1–2 dòng)
- `.planning/PROJECT.md`, `.planning/CAPABILITIES.md`
- `.planning/capabilities/{cap}/{cap}-CAPABILITY.md` của capability bị chạm (nếu `modify`/`remove`)
- `.planning/RULES-BE.md`, `.planning/RULES-FE.md` (nếu tồn tại)
- `@gs-dev/references/change.md` (template output)
- `@gs-dev/references/state.md` (hợp đồng mục Changes của dashboard)

## Điều kiện dùng lane này

Dùng `quick-change` khi **tất cả** đúng:

- [ ] Ước lượng ≤ 3 task, làm xong trong 1 lượt làm việc
- [ ] Chạm ≤ 5 file, trong **1 subsystem** (chỉ BE hoặc chỉ FE — không xuyên tầng)
- [ ] Chạm ≤ 1 capability
- [ ] Không cần truth `[e2e]` (không cần kiểm chứng qua UI thật)
- [ ] Không cần `user_setup` (secret, tài khoản, thao tác dashboard)
- [ ] Không phụ thuộc phase đang làm dở, và không bị phase đang làm dở chạm cùng file

Sai **bất kỳ** một dòng → đi lane phase: `@gs-dev/workflows/explore-requirement.md`. Không cố nhét: lane này không có gate review-plan, nên việc lớn đi qua đây là việc lớn không ai duyệt kế hoạch.

Đúng hết nhưng vẫn thấy rủi ro (code lạ, không rõ ảnh hưởng) → đi lane phase. Lane nhẹ là để tiết kiệm thủ tục cho việc đã rõ, không phải để làm nhanh việc chưa rõ.

## Các bước

### Bước 1 — Chốt hiện trạng + scope

1. Đặt slug `{change}` (kebab-case, mô tả việc: `fix-order-filter-reset`). Trùng folder đã có dưới `.planning/changes/` → đổi slug.
2. Xác định `kind` + `capability`: đọc `.planning/CAPABILITIES.md` + `{cap}-CAPABILITY.md`. Hành vi đã có `BHV-*` → `modify`/`remove`. Chưa có → đọc code để loại trừ khả năng nó đã tồn tại trước khi kết luận `add` (cùng rule như `explore-requirement.md` Bước 0).
   - Capability chưa được adopt → `@gs-dev/workflows/adopt-codebase.md` mode `one-capability` trước, rồi quay lại.
3. `kind = modify|remove` → tra **Hiện trạng**: `{cap}:BHV-NN` + mô tả + `path:line`. Không tra ra → dừng, không đoán.
4. Tra **Impact**: caller trực tiếp, test có sẵn đụng tới, BHV có thể vỡ — theo `@gs-dev/phase-prompt.md` mục **Blast radius** (cùng rule, cùng giới hạn 1 mức caller).
5. Kiểm lại **Điều kiện dùng lane này** bằng con số thật vừa tra ra (số file, số caller, số capability). Vượt → dừng, sang mục **Graduate**.
6. Ghi `.planning/changes/{change}/{change}-CHANGE.md` theo `@gs-dev/references/change.md`, `status: draft`: Mục tiêu, Hiện trạng, Target, Acceptance, Impact, Tasks (≤3), `must_haves.preserved` = BHV có thể vỡ.

### Bước 2 — Gate: user xác nhận (gate duy nhất trước khi code)

Trình bày **1 lượt**, không review từng task như lane phase:

- Hiện trạng đã tra (`BHV-NN` | hành vi | path) — user xác nhận đúng/sai
- Target + Acceptance
- Impact (callers, tests, BHV có thể vỡ)
- Danh sách task + file sẽ sửa

User approve → `status: confirmed`, sang Bước 3. User sửa → cập nhật file rồi trình bày lại. User thấy việc lớn hơn tưởng → sang mục **Graduate**.

`kind = add` không chạm code đang chạy, ≤2 task: gate này được gộp vào cùng lượt trả lời — vẫn phải trình bày task + file trước khi sửa, chỉ là không cần chờ thêm một lượt xác nhận hiện trạng (không có hiện trạng để xác nhận).

### Bước 3 — Thực thi

1. `status: in_progress`.
2. Chạy task theo thứ tự. Code tuân `RULES-BE.md`/`RULES-FE.md` nếu tồn tại.
3. `kind = modify|remove` → **sửa đúng chỗ code ở mục Hiện trạng**, không viết đường code thứ hai làm cùng việc song song.
4. Task đụng business logic → viết kèm unit test thật, cùng rule như `@gs-dev/phase-prompt.md` mục "Unit test cho task auto".
5. Phát hiện caller chưa liệt kê ở Impact mà bắt buộc phải sửa → ghi vào Ghi chú/Deviations, và **kiểm lại điều kiện lane**: vượt ngưỡng thì dừng giữa đường, sang mục **Graduate**; chưa vượt thì thêm vào `files_modified` + Impact rồi tiếp tục.
6. Gặp việc chỉ người làm được (secret, dashboard) → điều kiện lane đã sai từ đầu: sang **Graduate**.

### Bước 4 — Verify + review (gate sau)

1. Chạy: test vừa viết + test có sẵn liệt kê ở Impact + test suite liên quan `files_modified`.
2. Kiểm `must_haves.preserved`: với mỗi `{cap}:BHV-NN`, chạy lại bằng chứng của BHV đó trong `{cap}-CAPABILITY.md` (test path → chạy; `path:line` → đọc code còn làm đúng hành vi). Vỡ → quay lại Bước 3 sửa; không ghi `done` khi còn vỡ.
3. Kiểm từng dòng Acceptance.
4. Điền bảng **Verification** trong file (Acceptance / `preserved` / Test suite + bằng chứng).
5. Trình bày cho user: diff, kết quả 3 mục trên, Deviations nếu có. User reject → sửa rồi trình bày lại điểm đó. Không hội tụ → `status: failed`, ghi lý do, dừng (quyết định tiếp theo là của user: sửa tay / graduate thành phase / bỏ).
6. User approve → `status: done`, `completed` = ngày hôm nay.

### Bước 5 — Ghi hiện trạng + state

1. Chạy `@gs-dev/workflows/sync-capabilities.md` **mode `change`** với file `{change}-CHANGE.md`: `add` → thêm BHV mới; `modify` → sửa đúng dòng BHV ở mục Hiện trạng; `remove` → xoá dòng đó. Bằng chứng lấy từ bảng Verification.
2. Cập nhật trực tiếp mục **Changes** của `.planning/STATE.md` (append 1 dòng, hoặc sửa đúng dòng của change này) — **không** gọi `update-state.md`: workflow đó là hợp đồng của lane phase, mọi event của nó thuộc đúng 1 phase.

## Graduate (chuyển sang lane phase)

Khi nào: vượt điều kiện lane ở Bước 1.5, Bước 3.5, Bước 3.6, hoặc user thấy việc lớn hơn tưởng ở Bước 2.

1. `status: graduated` trong file CHANGE; **không xoá file** — nó là dấu vết của việc đã tra được (hiện trạng, impact), và lane phase dùng lại ngay.
2. Chạy `@gs-dev/workflows/explore-requirement.md` (Mode: tạo phase mới) với nội dung đã có: Mục tiêu → mục tiêu phase; Hiện trạng/Target/Impact → chuyển thẳng vào block **Delta chi tiết** + `Regression guard` của `REQ-*` mới, khỏi tra lại.
3. Ghi slug phase mới vào mục Ghi chú của file CHANGE, và ghi `graduated → {phase}` vào dòng Changes của dashboard.
4. Code đã viết dở (nếu graduate giữa Bước 3): không revert âm thầm. Ghi rõ đã làm tới đâu vào Ghi chú, và để `plan-phase` của phase mới coi đó là hiện trạng mới (task đầu của plan phải tính tới phần đã sửa).

## Quy tắc

- Không dùng lane này để né gate `review-plan` của việc lớn. Điều kiện lane là điều kiện, không phải gợi ý.
- Không tạo `REQ-*` ở lane này, không đụng `ROADMAP.md`, không tạo phase.
- Không bỏ bước sync capability: change sửa hành vi mà không ghi lại thì lần sau tra hiện trạng ra kết quả cũ, sai.
- Không có truth `[e2e]` ở lane này (kiểm chứng UI thật thuộc `verify-phase`).
- `modify`/`remove` mà `preserved` rỗng là lỗi, không phải "không có gì cần giữ" — tra lại Impact.

## Xong khi

- [ ] `{change}-CHANGE.md` `status: done`, bảng Verification điền đủ 3 mục kèm bằng chứng
- [ ] Test suite liên quan pass (hoặc known-fail đã ghi ở Deviations kèm lý do)
- [ ] Mọi dòng `preserved` đã chạy lại và pass
- [ ] User đã approve (Bước 4.5)
- [ ] `{cap}-CAPABILITY.md` đã đồng bộ qua `sync-capabilities.md` mode `change`
- [ ] `.planning/STATE.md` mục Changes có dòng của change này

## Tiếp theo

Xong → không có bước bắt buộc nào tiếp. Việc nhỏ khác → chạy lại workflow này với slug mới.
`status: graduated` → `@gs-dev/workflows/explore-requirement.md` (Mode: tạo phase mới).
`status: failed` → chờ user quyết định.
