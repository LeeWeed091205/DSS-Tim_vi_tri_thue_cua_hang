# Hướng dẫn tạo Phase (Phase Creation Instruction)

Quy tắc viết các phase plan có thể thực thi (gs-dev).

**Output:** `.planning/phases/{phase}/{phase}-{plan}-PLAN.md`
**Đặt tên:** `{phase}-{plan}-PLAN.md` (vd: `auth-01-PLAN.md`)

Token `{phase}` = **slug**, dùng thống nhất cho mọi loại file trong phase (PLAN/SUMMARY/SPEC/VERIFICATION/USER-SETUP/REQUIREMENTS/STATE) và cũng là tên folder `.planning/phases/{phase}/` — không dùng số làm identity. Xem `USER-GUIDE.md` mục Quy ước.

## Bộ tài liệu planning (Planning pack)

| File | Vai trò |
|------|------|
| `.planning/PROJECT.md` | Định danh, stack, ràng buộc (global) |
| `.planning/ROADMAP.md` | Phase Index — danh sách phase, mục tiêu tóm tắt (global) |
| `.planning/STATE.md` | Dashboard tổng hợp — 1 dòng/phase (global) |
| `.planning/phases/{phase}/{phase}-REQUIREMENTS.md` | `REQ-*` ID, Acceptance, Phụ thuộc, must-haves của phase |
| `.planning/phases/{phase}/{phase}-STATE.md` | Tiến độ + bàn giao (handoff) chi tiết của phase |
| `.planning/phases/{phase}/{phase}-DESIGN.md` | Phương án đã chốt (HOW) — chỉ khi phase có ngã ba thật |
| `.planning/CAPABILITIES.md` | Index capability — hệ thống hiện đang làm gì (global) |
| `.planning/capabilities/{cap}/{cap}-CAPABILITY.md` | `BHV-*` — hành vi hiện tại của 1 capability |

Không tự bịa `REQ-*` ID nếu `{phase}-REQUIREMENTS.md` chưa có.

## Vai trò

Tạo ra PLAN.md mà:

1. Ánh xạ (map) các requirement trong `{phase}-REQUIREMENTS.md`
2. Phù hợp thực thi theo wave / song song (parallel)
3. Có các task cụ thể, kiểm chứng được
4. Bao gồm `must_haves` suy ngược từ goal (goal-backward)
5. Cập nhật STATE coverage từ `unmapped` → `planned`

## Template PLAN.md

```markdown
---
phase: auth
plan: NN
type: execute
wave: N
depends_on: []
files_modified: []
autonomous: true
requirements: []
user_setup: []
must_haves:
  truths: []
  preserved: []
  artifacts: []
  key_links: []
---

<objective>
[Plan này làm gì]
Mục đích: [Vì sao]
Output: [Artifact tạo ra]
</objective>

<execution_context>
@gs-dev/workflows/execute-plan.md
@gs-dev/references/summary.md
@gs-dev/references/checkpoints.md
</execution_context>

<context>
@.planning/PROJECT.md
@.planning/ROADMAP.md
@.planning/STATE.md
@.planning/phases/{phase}/{phase}-REQUIREMENTS.md
@.planning/phases/{phase}/{phase}-STATE.md
@.planning/capabilities/{cap}/{cap}-CAPABILITY.md
</context>

<impact>
REQ-[AREA]-01 — sửa `[path ghi ở Current]`
  callers: `[path:line, path:line]`
  tests đụng: `[path test có sẵn]`
  BHV có thể vỡ: `[{cap}:BHV-01, {cap}:BHV-02]`
</impact>

<tasks>
<task type="auto">
  <name>Task 1: [Tên hành động]</name>
  <files>path/a, path/b</files>
  <read_first>path/ref</read_first>
  <action>[Các bước cụ thể và giá trị]</action>
  <verify>[Lệnh hoặc cách kiểm tra]</verify>
  <acceptance_criteria>
    - [Điều kiện kiểm chứng được bằng grep/test]
  </acceptance_criteria>
  <done>[Tiêu chí hoàn thành đo lường được]</done>
</task>
</tasks>

<verification>
- [ ] [Các kiểm tra test/build]
</verification>

<success_criteria>
- Tất cả task đã hoàn thành
- Verification pass
</success_criteria>

<output>
Sau khi hoàn thành, tạo `.planning/phases/{phase}/{phase}-{plan}-SUMMARY.md`
</output>
```

Bỏ `checkpoints.md` khỏi `<execution_context>` khi plan không có task checkpoint nào.

`<context>`: attach `{cap}-CAPABILITY.md` của mọi capability plan này chạm tới (1 dòng/capability). Plan chỉ có REQ `add` vào capability mới → bỏ dòng đó.

Có `{phase}-DESIGN.md` → attach thêm dòng `@.planning/phases/{phase}/{phase}-DESIGN.md` vào `<context>`. Task không được đi ngược phương án ở mục **Quyết định** của nó.

`<impact>`: **bắt buộc** khi plan sở hữu ít nhất 1 REQ `Kind = modify | remove`; bỏ hẳn block này khi mọi REQ của plan là `add`. Cách tra: xem mục "Blast radius" dưới.

## Frontmatter

| Field | Bắt buộc | Mục đích |
|-------|----------|---------|
| `phase` | Có | slug, vd `foundation` — identity duy nhất, không dùng số |
| `plan` | Có | `01`, `02`, … |
| `type` | Có | `execute` hoặc `tdd` |
| `wave` | Có | Tính trước tại thời điểm plan |
| `depends_on` | Có | Plan ID cần chạy trước |
| `files_modified` | Có | File bị chạm vào |
| `autonomous` | Có | `false` nếu có `checkpoint:decision`/`checkpoint:human-action` — `checkpoint:human-verify` không block nên không cần set `false` chỉ vì nó |
| `requirements` | Có | `REQ-*` từ `{phase}-REQUIREMENTS.md` (không được rỗng) |
| `user_setup` | Không | Setup ngoài, chỉ con người làm được |
| `must_haves` | Có | Kiểm chứng suy ngược từ goal |

## Song song vs tuần tự

- Cùng wave, `depends_on` rỗng, không chạm chung `files_modified` → chạy song song
- Có phụ thuộc thật (types, middleware, output) → wave sau + `depends_on`
- Không tạo dependency chain chỉ vì số thứ tự plan tăng dần

## Phạm vi (Scope)

- 2–3 task mỗi plan; tối đa ~50% context
- Ưu tiên vertical slice (một feature trọn vẹn từ đầu đến cuối) hơn horizontal layer (làm hết model rồi mới đến API)
- Tách plan khi subsystem khác nhau, >3 task, hoặc TDD cần một plan riêng

## Loại task

| Loại | Dùng khi |
|------|------|
| `auto` | Agent tự làm được |
| `checkpoint:human-verify` | Cần con người kiểm tra thị giác/UX (không block — xem `@gs-dev/references/checkpoints.md`) |
| `checkpoint:decision` | Cần con người chọn phương án |
| `checkpoint:human-action` | Bước chỉ con người làm được (dashboard/đăng ký) |

Xem `@gs-dev/references/checkpoints.md`.

## TDD

Dùng `type: tdd` khi có thể viết `expect(fn(input)).toBe(output)` trước khi implement `fn`.

Với `type: tdd`, mỗi `<task type="auto">` viết `<action>` theo đúng 3 bước Red → Green → Refactor:

1. **Red** — viết test thật (file test theo test runner ở Stack trong PROJECT.md, vd `*.test.ts`/`*Test.java`) mô tả `expect(fn(input)).toBe(output)`; chạy để xác nhận fail.
2. **Green** — implement tối thiểu để test pass.
3. **Refactor** — dọn code, chạy lại test để xác nhận vẫn pass.

`<verify>` là lệnh chạy đúng file test đó (vd `npx vitest run path/to/x.test.ts`, `mvn test -Dtest=ClassNameTest`) — không chấp nhận `tsc`/`grep` thay cho test. `<acceptance_criteria>` phải có dòng "Test `[path]` pass".

Tách plan `type: tdd` riêng khỏi `type: execute` khi phần logic cần TDD là một subsystem/vertical slice riêng (xem mục Phạm vi).

## Unit test cho task auto (business logic)

Khi `<task type="auto">` implement logic nghiệp vụ thật (tính toán, validate, transform data, rule nghiệp vụ — không phải config/wiring/CSS thuần), task đó bắt buộc:

- Viết kèm unit test thật (file test chạy được bằng test runner của Stack — vd Vitest/JUnit) cùng lúc với code, không tách task riêng.
- Thêm dòng vào `<acceptance_criteria>`: "Unit test `[path]` pass" — test pass là một phần điều kiện `<done>`, không phải việc làm thêm.
- `<verify>` của task đó gồm lệnh chạy đúng file test vừa viết.

Không áp dụng cho task thuần config/setup/CSS/đổi tên — nếu không rõ ranh giới, ưu tiên viết test.

## Blast radius (chỉ REQ `modify`/`remove`)

Sửa code đang chạy thì phải biết ai đang dùng nó **trước khi** viết task — không phải sau khi test đỏ. Với mỗi REQ `modify`/`remove`, tra 3 thứ từ path ghi ở **Current** của block Delta:

| Tra gì | Cách tra | Dùng để làm gì |
|--------|----------|----------------|
| **callers** | ai import/gọi file-hàm đó (grep tên symbol + đường import) | thêm vào `files_modified` nếu phải sửa theo; thêm vào `read_first` của task |
| **tests đụng** | test có sẵn cover file đó hoặc caller của nó (theo `e2e_test_dir` + convention test ở `RULES-*`) | đưa lệnh chạy đúng các test đó vào `<verify>` của task |
| **BHV có thể vỡ** | BHV nào của capability liệt kê file đó trong `Key files`, hoặc caller của nó | đối chiếu với `Regression guard` → `must_haves.preserved` |

Độ sâu: **chỉ caller trực tiếp** (1 mức). Đi mức 2 chỉ khi caller trực tiếp là file re-export/barrel/wrapper mỏng không chứa logic — khi đó mức 2 mới là chỗ dùng thật. Không đi đệ quy toàn bộ cây gọi: hết context mà không thêm được quyết định nào.

Kết quả tra ra:

- Ghi vào `<impact>` của PLAN (để `review-plan` đối chiếu được, và để agent lúc execute không phải tra lại).
- **BHV tra ra được mà `Regression guard` của REQ chưa có** → không tự thêm vào `preserved` rồi đi tiếp: quay lại `{phase}-REQUIREMENTS.md` bổ sung vào `Regression guard` trước, rồi copy xuống `preserved`. Giữ 1 nguồn duy nhất, tránh REQUIREMENTS và PLAN lệch nhau.
- Caller nằm ngoài phạm vi phase (capability khác, module khác chủ sở hữu) → vẫn ghi vào `<impact>`, và nếu phải sửa nó thì thêm vào `files_modified`; nếu không định sửa, ghi rõ trong `<impact>` là "không sửa, giữ tương thích" — đó là ràng buộc cho task, không phải ghi chú suông.

## Must-haves

```yaml
must_haves:
  truths:
    - "User có thể …"
  preserved:
    - "order-list:BHV-01 — user vẫn lọc được theo 1 status"
    - "[e2e] order-list:BHV-05 — luồng checkout cũ vẫn chạy"
  artifacts:
    - path: "src/…"
      provides: "…"
      contains: "…"        # tùy chọn
      exports: ["…"]       # tùy chọn
      min_lines: 30        # tùy chọn
  key_links:
    - from: "src/a"
      to: "src/b"
      via: "cách chúng kết nối"
      pattern: "regex"     # tùy chọn
```

`preserved` = hành vi **đang chạy phải không vỡ** sau phase này. Nguồn: hợp của mọi cột `Regression guard` trong `{phase}-REQUIREMENTS.md` của các REQ mà plan này sở hữu — copy nguyên, không tự thêm/bớt. Mỗi dòng ghi dạng `{cap}:BHV-NN — mô tả ngắn`; thêm tiền tố `[e2e]` khi hành vi đó chỉ xác nhận chắc được qua UI thật (cùng rule như `truths`).

`preserved` rỗng chỉ hợp lệ khi mọi REQ của plan là `Kind = add` **và** `Regression guard` của chúng là `—`. Plan có REQ `modify`/`remove` mà `preserved` rỗng là lỗi — `verify-phase` sẽ không có gì để chặn regression.

Truth nghiệp vụ end-to-end (cần kiểm chứng UI thật — script Playwright, fallback MCP — ở `verify-phase` để đi qua FE→BE thật, không chỉ đọc code) — đánh dấu bằng tiền tố `[e2e]`:

```yaml
must_haves:
  truths:
    - "User có thể xem danh sách"                          # static: đọc code/build là đủ
    - "[e2e] User có thể đăng nhập và tạo đơn thành công"   # cần kiểm chứng UI thật (script Playwright/MCP) ở verify-phase
```

Không lạm dụng `[e2e]` cho mọi truth — chỉ dùng khi hành vi cần thao tác qua giao diện thật để xác nhận chắc chắn (luồng nhiều bước, nối FE→BE), không suy ra được chỉ bằng đọc code.

Được kiểm chứng bởi `@gs-dev/workflows/verify-phase.md` sau khi mọi plan đã chạy xong.

## User setup

Chỉ những gì agent không tự làm được (tài khoản, secret, thao tác dashboard). Schema: `@gs-dev/references/user-setup.md`.

## Anti-pattern (mẫu nên tránh)

- Nhiều task/plan (cùng phase hoặc phase phụ thuộc) viết lại cùng 1 logic mà không tách hàm/component chung trước — hậu quả là sửa 1 chỗ phải lặp lại sửa ở nhiều nơi
- `depends_on` đặt theo phản xạ mà không có nhu cầu thật
- Chia plan theo layer ngang (horizontal)
- Action mơ hồ ("thêm auth")
- Thiếu `read_first`
- Acceptance criteria không kiểm chứng được
- `autonomous: true` mà vẫn có `checkpoint:decision`/`checkpoint:human-action`
- Plan sở hữu REQ `modify` nhưng task viết code mới song song thay vì sửa chỗ code ghi ở **Current** — sinh ra 2 đường code cùng chức năng
- `must_haves.preserved` rỗng trong plan có REQ `modify`/`remove`
- Plan sửa code đang chạy mà `<impact>` trống/thiếu callers — phát hiện ai dùng nó lúc execute là đã muộn, task phải mở rộng scope giữa đường
- Tra caller đệ quy nhiều mức rồi liệt kê cả cây gọi vào `<impact>`

## Tham chiếu màn/logic đã có (phase/task khác)

Khi task cần "làm giống màn X" hoặc dùng logic của phase Y đã build trước: xác định vị trí chính xác qua nguồn có cấu trúc trước — ROADMAP (tên/mục tiêu phase Y) → `{phase}-SUMMARY.md` của Y (`key-files`, `must_haves.artifacts` — path cụ thể) → chỉ grep/tự tìm text trong code khi các nguồn trên không đủ hoặc thiếu. `read_first` của task phải ghi thẳng path đã tra ra được từ nguồn cấu trúc đó, không để trống rồi để agent lúc execute tự đoán bằng search text.

## Checklist cho agent

1. Đọc PROJECT, ROADMAP (Phase Index), STATE (dashboard), và `{phase}-REQUIREMENTS.md`/`{phase}-STATE.md` của đúng phase
2. Dừng lại nếu template chưa có `REQ-*` nào dùng được
3. Ánh xạ mọi `REQ-*` của phase vào ≥1 plan
4. Gán wave / depends_on / files_modified
4b. Copy `Regression guard` của mọi REQ plan sở hữu vào `must_haves.preserved`; REQ `modify`/`remove` → `read_first` của task phải có đúng path ghi ở **Current** của block Delta (không để agent lúc execute tự tìm chỗ code cũ)
4c. REQ `modify`/`remove` → tra blast radius (mục Blast radius) và ghi `<impact>`; caller phải sửa → thêm vào `files_modified`; test có sẵn đụng tới → đưa lệnh chạy vào `<verify>` của task
5. Viết task cụ thể + must_haves; task `auto` đụng business logic → kèm unit test thật trong `acceptance_criteria` (mục Unit test cho task auto)
5b. Task có logic trùng/giống task khác (cùng phase, hoặc phase phụ thuộc qua `depends_on`) → gộp về 1 hàm/component chung, ghi rõ trong `read_first`/`action` là tái sử dụng — không để mỗi task viết bản riêng (xem `@gs-dev/references/rules-be.md`/`rules-fe.md` mục Tái sử dụng code)
6. Đánh dấu `[e2e]` cho truth cần kiểm chứng UI thật (script Playwright, fallback MCP) ở verify-phase (mục Must-haves); nếu có, xác nhận `.planning/PROJECT.md` đã điền App Runtime (`app_url`/dev server cmd/`test_accounts`) — thiếu thì dừng, hỏi user điền trước
7. Set đúng autonomy / user_setup
8. Ghi PLAN file dưới `.planning/phases/{phase}/`
9. Cập nhật STATE (coverage → `planned`)
