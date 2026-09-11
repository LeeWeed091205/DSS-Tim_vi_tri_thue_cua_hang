# Template {phase}-REQUIREMENTS.md

Copy sang `.planning/phases/{phase}/{phase}-REQUIREMENTS.md` qua `@gs-dev/workflows/explore-requirement.md` (Mode tạo phase mới) — dùng cho mọi phase, kể cả phase đầu tiên (init.md không tạo phase).

File này chứa toàn bộ nội dung chi tiết của 1 phase — tách ra khỏi `ROADMAP.md` (giờ chỉ còn Phase Index) để nhiều người làm phase khác nhau không đụng cùng file.

Mỗi `REQ-*` phải xuất hiện trong ≥1 plan `requirements:`.

# Requirements — Phase `{phase}`

**Mục tiêu:** `[…]`
**Phụ thuộc:** `[— hoặc slug phase khác, vd: foundation]`

## Requirements (Yêu cầu)

| ID | Kind | Capability | Requirement | Acceptance (tiêu chí đạt) | Priority |
|----|------|-----------|-------------|------------|----------|
| `REQ-[AREA]-01` | `add` | `[slug capability]` | `[…]` | `[Kiểm tra quan sát được]` | P0 |

**Kind** — requirement này làm gì với hành vi đang có:

| Kind | Nghĩa | Bắt buộc kèm |
|------|-------|--------------|
| `add` | thêm hành vi chưa từng có | — |
| `modify` | đổi hành vi đang chạy | block Delta chi tiết bên dưới |
| `remove` | bỏ hành vi đang chạy | block Delta chi tiết bên dưới |

**Capability** — slug capability trong `.planning/CAPABILITIES.md` mà REQ này chạm tới. `add` có thể trỏ tới capability mới (chưa có trong index); `modify`/`remove` **phải** trỏ tới capability đã tồn tại. Xem `@gs-dev/references/capability.md`.

Không để `Kind` trống và không mặc định `add` cho tiện: `add` sai chỗ đáng ra là `modify` là nguyên nhân số một của plan brownfield sai — agent viết code mới song song với code cũ thay vì sửa code cũ.

## Delta chi tiết

Bắt buộc có 1 block cho **mỗi** REQ `Kind = modify | remove`. REQ `add` không cần.

### `REQ-[AREA]-01` — `modify` `[slug capability]`

- **Current:** `[{cap}:BHV-NN]` — `[hành vi đang chạy, mô tả như người dùng thấy]` — `[path/file.ts:88]`
- **Target:** `[hành vi sau khi đổi]`
- **Regression guard:** `[{cap}:BHV-01, {cap}:BHV-02 — hành vi đang có phải KHÔNG vỡ]`

Rule cứng:

- **Current phải có bằng chứng dạng path tra được** (`path:line`, hoặc path file test). Không chấp nhận "hiện tại chưa rõ", "theo thiết kế", "đã có trong code". Chưa tra ra → chưa được viết REQ này, quay lại `@gs-dev/workflows/explore-requirement.md` (Mode brownfield) tra cho ra.
- **Current phải trỏ tới `BHV-NN` thật** trong `{cap}-CAPABILITY.md`. Capability chưa được adopt (chưa có file) → chạy `@gs-dev/workflows/adopt-codebase.md` cho capability đó trước.
- **Regression guard** liệt kê BHV của capability đó (và capability khác nếu có liên quan) phải còn nguyên sau phase. Mọi BHV ở đây được `plan-phase` copy vào `must_haves.preserved` của plan sở hữu REQ, và `verify-phase` kiểm chứng lại. Không có gì phải giữ → ghi `—`, nhưng phải là quyết định có ý thức, không phải bỏ trống.
- `remove` thì **Target** ghi rõ hệ thống hành xử thế nào sau khi bỏ (báo lỗi? ẩn? fallback?) — "không còn nữa" là chưa đủ để plan.

## Gợi ý chia plan (Suggested plan slices)

| Gợi ý plan | Bao phủ | Wave | Ghi chú |
|-----------|--------|------|-------|
| `{phase}-01` | `[REQ-…]` | 1 | |
| `{phase}-02` | `[REQ-…]` | 2 | `depends_on: ["{phase}-01"]` |

## Phase must-haves (khởi tạo)

    truths: []
    preserved: []
    artifacts: []
    key_links: []

`preserved` = hợp của mọi `Regression guard` ở trên. Xem `@gs-dev/phase-prompt.md` mục Must-haves.

## Quy tắc bao phủ (Coverage rule)

Trước khi kết thúc plan-phase:

- [ ] Mọi `REQ-*` của phase đều nằm trên ≥1 PLAN
- [ ] Không PLAN nào dùng `REQ-*` chưa biết
- [ ] Mọi REQ `modify`/`remove` đã có block Delta chi tiết, Current có path
- [ ] Mục P0 không bị hoãn mà không sửa file này

## Quy tắc ghi (team nhiều người)

`Phụ thuộc` khai bằng **slug** phase khác (không phải số) — ổn định tuyệt đối, không đổi khi thêm/xoá phase khác. File này do đúng 1 người/1 phase sở hữu — phase khác chạy song song không đụng file này.
