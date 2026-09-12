# Workflow: Explore Requirement

Biến một yêu cầu — có thể chỉ là 1 dòng text thô, chưa có phase tương ứng — thành phase có `REQ-*` rõ ràng, kiểm chứng được, qua đối thoại với user. Cũng dùng để làm rõ `REQ-*` còn mơ hồ của một phase đã tồn tại. Cả hai trường hợp đều xong trước khi giao cho `plan-phase`, để nó không phải đoán mò.

## Input

- Yêu cầu thô: 1 dòng text mô tả ý tưởng/tính năng — dùng khi **chưa có phase** tương ứng trong ROADMAP
- Phase (slug) — dùng khi **phase đã tồn tại** (có trong ROADMAP Phase Index) nhưng `REQ-*` trong `{phase}-REQUIREMENTS.md` còn mơ hồ
- `.planning/PROJECT.md`, `ROADMAP.md` (Phase Index), `STATE.md` (dashboard)
- `.planning/phases/{phase}/{phase}-REQUIREMENTS.md`, `{phase}-STATE.md` (nếu phase đã tồn tại)
- `@gs-dev/references/roadmap.md` (template Phase Index — chỉ cần khi tạo phase mới)
- `@gs-dev/references/requirements.md` (template per-phase — chỉ cần khi tạo phase mới)
- `@gs-dev/references/phase-state.md` (template per-phase — chỉ cần khi tạo phase mới)
- `.planning/CAPABILITIES.md` (index capability — để biết capability nào đang tồn tại)
- `.planning/capabilities/{cap}/{cap}-CAPABILITY.md` của capability liên quan (nguồn hiện trạng — `BHV-*`)
- `@gs-dev/references/capability.md` (hợp đồng `BHV-*`)
- `@gs-dev/references/optional/spec.md` (template output — WHAT)
- `@gs-dev/references/optional/design.md` (template output — HOW, chỉ khi gặp trigger ở bước 8b)
- `@gs-dev/references/state.md` (hợp đồng section dashboard — chỉ cần khi tạo phase mới)

## Khi nào chạy

- User gọi kèm 1 dòng mô tả chưa ứng với phase nào trong ROADMAP → chạy **Mode: tạo phase mới**, rồi tiếp luôn **Mode: làm rõ phase**
- Phase đã có trong ROADMAP Phase Index nhưng dòng `REQ-*` của nó (trong `{phase}-REQUIREMENTS.md`) mơ hồ/placeholder (`[…]`), không có **Acceptance** kiểm chứng được, hoặc mâu thuẫn nhau → chạy thẳng **Mode: làm rõ phase**
- Bỏ qua nếu mọi `REQ-*` liên quan đã có Acceptance cụ thể, kiểm chứng được — đi thẳng tới `plan-phase`

## Mode: tạo phase mới

Chỉ chạy khi input là yêu cầu thô, chưa có phase tương ứng.

1. Đọc PROJECT, ROADMAP (Phase Index), STATE (dashboard) hiện có — đọc bản **mới nhất từ nhánh đích** (không dùng bản cache cũ trong branch đang làm) để tránh trùng slug với phase người khác vừa tạo ở branch/PR khác.
2. Từ dòng text, tự đề xuất: **slug** phase (vd `auth` — không dùng số), tên hiển thị, một câu Mục tiêu tóm tắt, và **đúng 1** `REQ-[AREA]-01` placeholder mô tả sát yêu cầu thô nhất có thể (chưa cần Acceptance — việc đó thuộc Mode làm rõ phase).
2b. Đọc `.planning/CAPABILITIES.md`. Đề xuất `Kind` + `Capability` cho REQ placeholder đó: yêu cầu thô nói về hành vi đã có trong index → `modify`/`remove` + slug capability đó; nói về hành vi chưa từng có → `add` + capability đã có phù hợp nhất, hoặc slug capability mới. Chưa chắc → để `Kind` trống và giải quyết ở Mode làm rõ phase Bước 0, **không đoán rồi ghi `add`**.
3. Hỏi user qua `AskUserQuestion` (1 lượt) để chốt trước khi ghi gì vào ROADMAP:
   - Slug + tên hiển thị (giữ đề xuất / sửa) — slug phải **unique**: so khớp với tên các folder hiện có dưới `.planning/phases/`; trùng → đổi slug ngay, không tự ý thêm hậu tố ngầm
   - Thứ tự hiển thị trong Phase Index (mặc định: cuối danh sách / vị trí khác do user chỉ định — cột này thuần hiển thị, không phải identity)
   - Phụ thuộc (mặc định: phase liền trước theo Thứ tự đã chọn / phase khác do user chọn theo slug / không phụ thuộc)
4. Ghi ROADMAP theo `@gs-dev/references/roadmap.md`: chỉ **append** 1 dòng vào Phase Index — không insert giữa, không sửa dòng phase khác.
5. Tạo thư mục `.planning/phases/{phase}/`; ghi `{phase}-REQUIREMENTS.md` theo `@gs-dev/references/requirements.md`: Mục tiêu, Phụ thuộc (bằng slug), bảng Requirements (REQ placeholder từ bước 2, kèm `Kind`/`Capability` từ bước 2b nếu đã chốt được), mục Delta chi tiết để trống, Gợi ý chia plan để trống, Phase must-haves để trống.
6. Ghi `{phase}-STATE.md` theo `@gs-dev/references/phase-state.md`: Trạng thái phase `not_started`, bảng Trạng thái plan để trống, Bao phủ requirement với REQ placeholder (Coverage `unmapped`). Không gọi `update-state.md` ở bước này.
7. Cập nhật trực tiếp `.planning/STATE.md` (dashboard global, không gọi `update-state.md`): append 1 dòng cho phase mới (`not_started`, Next action tóm tắt `—`, Blocker tóm tắt `—`).
8. Chuyển sang **Mode: làm rõ phase** ngay với phase vừa tạo.

## Mode: làm rõ phase

Áp dụng cho cả phase vừa tạo ở Mode trên lẫn phase có sẵn từ trước.

### Điều kiện tiên quyết

1. Đọc PROJECT, ROADMAP (Phase Index), `{phase}-REQUIREMENTS.md`, `{phase}-STATE.md`.
2. Liệt kê mọi `REQ-*` của phase còn thiếu Acceptance cụ thể/kiểm chứng được, hoặc còn placeholder chưa giải quyết, hoặc mâu thuẫn với `REQ-*` khác.
3. Với mỗi cái, kiểm tra trước xem đã có trả lời chưa — ưu tiên tra theo nguồn cấu trúc đã ghi (ROADMAP: tên/mục tiêu phase liên quan; `{phase}-SUMMARY.md` của phase đó: `key-files`/`must_haves.artifacts`) trước khi tự `Explore`/`Grep` mò text tự do trong code. Nếu có rồi thì bỏ khỏi danh sách câu hỏi — trích dẫn nguồn câu trả lời (path cụ thể, không chỉ "đã có trong code").
4. Nếu sau bước 3 không còn gì mơ hồ: vẫn chạy **Bước 0** (chốt hiện trạng) trước khi bàn giao cho `plan-phase` — Acceptance rõ không có nghĩa là `Kind`/`Capability`/block Delta đã điền, mà `plan-phase` từ chối chạy khi thiếu chúng. Bước 0 xong mà không phát sinh gì mơ hồ → bỏ qua mục "Các bước", bàn giao thẳng.

### Bước 0 — chốt hiện trạng (brownfield)

Chạy trước mọi câu hỏi cho user. Mục đích: trong brownfield, câu hỏi đúng là "đổi A thành gì", không phải "bạn muốn gì" — mà A thì code biết, user thường không nhớ chính xác.

1. Với mỗi `REQ-*` của phase, xác định `Kind`:
   - Đọc `.planning/CAPABILITIES.md` + `{cap}-CAPABILITY.md` của capability liên quan. Hành vi REQ nhắc tới đã có `BHV-*` → `modify` (hoặc `remove`). Không có → `add`.
   - Index rỗng/không có capability nào khớp **nhưng repo đã có code** → chưa chắc là `add`. Đọc code trước (route/màn hình/service liên quan). Tìm thấy hành vi đang chạy → capability đó chưa được adopt: chạy `@gs-dev/workflows/adopt-codebase.md` cho riêng nó (mode `one-capability`), rồi quay lại đây.
2. Với mỗi REQ `modify`/`remove`, tra cho ra **Current** — thứ tự nguồn: `{cap}-CAPABILITY.md` (`BHV-*` + cột Bằng chứng) → `{phase}-SUMMARY.md` của phase từng build nó (`key-files`, `must_haves.artifacts`) → đọc code trực tiếp. Kết quả phải là `{cap}:BHV-NN` + mô tả hành vi + `path:line`.
   - Hành vi tra ra từ code nhưng `{cap}-CAPABILITY.md` chưa có dòng BHV tương ứng → thêm dòng BHV đó vào capability ngay, Nguồn `inferred-from-code`, rồi trỏ Current tới nó. Không được để Current trỏ vào hư không.
3. Xác định **Regression guard**: các `BHV-*` khác của capability (và capability liên quan) mà REQ này có thể làm vỡ — đặc biệt BHV dùng chung file/hàm với chỗ sắp sửa. Không rõ → liệt kê dư còn hơn thiếu; `verify-phase` chỉ tốn thêm một check.
4. Trình bày cho user bảng hiện trạng đã tra được (`BHV-NN` | hành vi | path) và hỏi xác nhận **đúng/sai**, trước khi hỏi bất kỳ câu nào về mong muốn. User xác nhận → BHV đó đổi Nguồn sang `verified`. User nói sai → sửa lại theo user rồi tra lại path, không ghi theo trí nhớ user mà không có path.
5. Ghi `Kind`, `Capability` vào bảng Requirements và ghi block **Delta chi tiết** cho mọi REQ `modify`/`remove` theo `@gs-dev/references/requirements.md`.

Phase mà mọi REQ đều `Kind = add` và capability đều mới (greenfield thuần) → bước 0 chỉ còn việc điền `Kind = add` + `Capability`, xong, đi tiếp.

### Các bước

1. Nếu REQ đến từ **Mode: tạo phase mới** (chỉ có 1 dòng text gốc), bước đầu tiên luôn là hỏi mở: yêu cầu user nhập bản mô tả chi tiết hơn cho yêu cầu đó — đừng soạn câu hỏi cụ thể trước khi có bản mô tả này, vì 1 dòng text không đủ để hỏi trúng.
2. Soạn câu hỏi mở cho các `REQ-*` còn mơ hồ: thiếu gì, có thể hiểu theo hai cách nào, phụ thuộc quyết định gì mà chỉ user mới quyết được. Nếu bản mô tả chi tiết lộ ra yêu cầu có nhiều phần độc lập, đề xuất tách thành nhiều `REQ-*` bổ sung vào bảng Requirements của phase, hỏi user xác nhận việc tách trước khi hỏi tiếp phần chi tiết từng REQ.
3. Nếu sau khi tách, các nhóm `REQ-*` độc lập với nhau đủ lớn để mỗi nhóm là một khối việc riêng, phạm vi rõ, kích cỡ vừa phải (không vụn), gợi ý gom mỗi nhóm thành **một phase mới** thay vì giữ chung 1 phase. Hỏi user xác nhận qua `AskUserQuestion` (liệt kê từng nhóm đề xuất tách + gợi ý tên/mục tiêu phase) trước khi tách. Nếu user đồng ý:
   - Với mỗi nhóm tách ra (trừ nhóm giữ lại ở phase hiện tại): áp dụng bước 3–7 của **Mode: tạo phase mới** (chốt slug/tên/thứ tự/phụ thuộc, append dòng ROADMAP Phase Index, tạo `{phase}-REQUIREMENTS.md`, tạo `{phase}-STATE.md`, append dòng dashboard STATE.md, tạo thư mục `.planning/phases/`) — chuyển nguyên `REQ-*` (kể cả phần đã làm rõ, nếu có — gồm `Kind`, `Capability`, và block Delta chi tiết tương ứng) sang `{phase}-REQUIREMENTS.md` của phase mới, xóa khỏi bảng Requirements và mục Delta chi tiết của phase hiện tại.
   - Không tự chốt tên/mục tiêu/phụ thuộc của phase mới — vẫn qua xác nhận user như Mode tạo phase mới yêu cầu.
   - Tiếp tục làm rõ (bước 4 trở đi dưới đây) chỉ cho phần REQ còn lại ở phase hiện tại. Các phase mới tách ra chưa được làm rõ — ghi rõ điều này vào STATE **Context cho lượt agent tiếp theo** (bước 9) để không bị bỏ quên, kèm việc mỗi phase mới cần chạy lại `explore-requirement.md` (Mode: làm rõ phase) riêng.
   - Nếu user không đồng ý tách phase, giữ nguyên nhiều `REQ-*` trong 1 phase, tiếp tục như cũ.
4. Hỏi qua `AskUserQuestion`, mỗi lượt tập trung một chủ đề (tối đa ~4 câu/lượt). Đặt option dựa trên cái có thể tra ra được — đừng đưa một câu đoán mò đội lốt option khi câu trả lời thật là "kiểm tra code."
5. Ghi lại ngay từng câu trả lời vào đúng `REQ-*` tương ứng. Đừng để câu trả lời sớm bị cũ (stale) trong khi các lượt sau vẫn đang chạy.
6. Lặp lại các lượt hỏi tới khi mọi `REQ-*` **của phase hiện tại** đã liệt kê có đủ **Current / Target / Acceptance** cụ thể (xem template `optional/spec.md`). Nếu user nói "đủ rồi, đi plan luôn" trước đó, dừng lại ở đó — không cố ép thêm độ chính xác vượt quá mức được yêu cầu.
7. Ghi `.planning/phases/{phase}/{phase}-SPEC.md` theo `@gs-dev/references/optional/spec.md`, điền bằng các câu trả lời đã chốt — không để lại placeholder ở những requirement mà user đã trả lời.
8. Nếu câu trả lời làm đổi scope, priority, tách/gộp REQ, hoặc loại trừ điều gì đó: cập nhật bảng Requirements + cột Acceptance trong `{phase}-REQUIREMENTS.md` cho phase, và ghi các mục bị loại trừ vào SPEC mục **Boundaries → Out of scope**. Đổi scope có thể đổi cả `Kind`/`Capability`/`Regression guard` — chạy lại Bước 0 cho REQ bị đổi, không để bảng Requirements và block Delta lệch nhau.
8b. **Chốt HOW nếu có ngã ba thật.** Kiểm 3 trigger ở `@gs-dev/references/optional/design.md` mục "Khi nào tạo": ≥2 phương án mà blast radius khác nhau đáng kể / quyết định khó đảo (schema, contract API, thư viện nền, chiến lược migration) / phương án chạm ≥2 capability.
   - Không trigger nào đúng → **bỏ qua bước này**, đi tiếp. Phase chỉ có một cách làm hiển nhiên mà vẫn viết DESIGN là thủ tục rỗng.
   - Có trigger → tra blast radius của **từng** phương án (cùng cách tra như `@gs-dev/phase-prompt.md` mục Blast radius: caller trực tiếp của path ở `Current`, `BHV-*` của capability liệt kê file đó trong `Key files`). Trình bày bảng so sánh cho user qua `AskUserQuestion` — mỗi option là một phương án kèm blast radius và rủi ro, **không** đưa một phương án đoán mò đội lốt option.
   - User chốt → ghi `.planning/phases/{phase}/{phase}-DESIGN.md` theo `@gs-dev/references/optional/design.md`: Bối cảnh, bảng Phương án đã cân nhắc (giữ cả phương án bị loại kèm lý do), Quyết định, Non-goals, Câu hỏi còn mở.
   - Quyết định user chưa chốt được → đưa vào mục **Câu hỏi còn mở** và ghi rõ sẽ chốt bằng task `checkpoint:decision` ở plan nào. Không tự quyết hộ.
9. Chạy `@gs-dev/workflows/update-state.md` (event `explored`):
   - Next action (trong `{phase}-STATE.md`) → `@gs-dev/workflows/plan-phase.md {phase}`
   - Context cho lượt agent tiếp theo (trong `{phase}-STATE.md`) → ghi chú "`{phase}-SPEC.md` đã chốt, đọc nó trước khi plan"; nếu có `{phase}-DESIGN.md` thì ghi thêm "`{phase}-DESIGN.md` đã chốt phương án, task phải theo". Nếu có phase mới tách ra ở bước 3 chưa làm rõ, ghi thêm danh sách các phase đó và nhắc chạy `explore-requirement.md` (Mode: làm rõ phase) cho từng cái.

## Quy tắc

- Không bao giờ trình bày một câu trả lời đoán mò như thể là quyết định của user — phải hỏi, không được giả định. Suy luận chưa xác thực nếu có ghi vào SPEC.md thì phải gắn nhãn rõ (tốt hơn: không ghi cho tới khi được xác nhận).
- Slug/tên phase, phụ thuộc, Thứ tự hiển thị trong Phase Index: phải qua xác nhận của user (bước 3, Mode tạo phase mới) — không tự chốt rồi ghi thẳng.
- Không hỏi lại điều mà codebase hoặc tài liệu sẵn có đã trả lời.
- Không hỏi user về **mong muốn** trước khi chốt xong **hiện trạng** (Bước 0). Hỏi ngược thứ tự sinh ra REQ mô tả một hành vi "mới" mà thật ra hệ thống đã làm theo cách khác.
- Không ghi `Kind = add` khi chưa đọc code để loại trừ khả năng hành vi đó đã tồn tại.
- Mỗi lần chỉ hỏi một lượt; chờ phản hồi trước khi soạn lượt tiếp theo.
- REQ mới chỉ được thêm trong phạm vi phase đang explore (kể cả phase vừa tạo ở Mode trên) — không đụng REQ của phase khác. Requirement mà user nêu ra nhưng rõ ràng thuộc phase khác thì đưa về `{phase}-REQUIREMENTS.md` của phase đó (sửa phase tương ứng), không nhét vào SPEC.md ngoài phạm vi.
- Ngoại lệ duy nhất để tạo phase mới từ trong Mode làm rõ phase: bước 3 (tách phase vì nhóm REQ độc lập, đủ lớn) — và chỉ sau khi user xác nhận qua `AskUserQuestion`, không tự chốt.

## Xong khi

- [ ] (Nếu tạo phase mới) Phase đã có 1 dòng trong ROADMAP Phase Index, có `{phase}-REQUIREMENTS.md`, có `{phase}-STATE.md`, và có 1 dòng trong dashboard STATE.md
- [ ] (Nếu tách thêm phase ở bước 3) Mỗi phase mới đã có đủ 4 điểm trên, và `{phase}-STATE.md` (Context cho lượt agent tiếp theo) đã ghi rõ các phase đó còn cần làm rõ riêng
- [ ] Mọi `REQ-*` có `Kind` + `Capability` điền, không có ô trống
- [ ] Mọi REQ `modify`/`remove` có block Delta chi tiết: Current trỏ `{cap}:BHV-NN` thật + có `path:line`, Target cụ thể, Regression guard chốt (hoặc `—` có chủ đích)
- [ ] BHV mới phát hiện lúc tra hiện trạng đã được ghi vào `{cap}-CAPABILITY.md`
- [ ] Mọi `REQ-*` của phase hiện tại có Current / Target / Acceptance không còn placeholder (hoặc user đã chủ động chốt giữ nguyên)
- [ ] `{phase}-SPEC.md` đã ghi
- [ ] (Nếu gặp trigger ở bước 8b) `{phase}-DESIGN.md` đã ghi: bảng phương án có blast radius tra được, phương án bị loại có lý do, quyết định có ghi hệ quả cho plan
- [ ] Bảng Requirements / cột Acceptance trong `{phase}-REQUIREMENTS.md` đã cập nhật ở chỗ đã làm rõ
- [ ] `{phase}-STATE.md` next action trỏ tới `plan-phase`

## Tiếp theo

`@gs-dev/workflows/plan-phase.md {phase}` — `plan-phase` đọc `{phase}-SPEC.md` trước nếu có, và coi nó là nguồn chân lý cho **scope/acceptance**, ưu tiên hơn văn bản `{phase}-REQUIREMENTS.md`. Có `{phase}-DESIGN.md` thì đó là nguồn chân lý cho **cách làm** — task không được tự chọn hướng khác.
