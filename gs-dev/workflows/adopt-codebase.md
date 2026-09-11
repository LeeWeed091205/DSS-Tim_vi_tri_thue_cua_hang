# Workflow: Adopt Codebase (brownfield)

Đưa một project **đã có code sẵn** vào gs-dev: điền `PROJECT.md` từ code thật, derive `RULES-BE.md`/`RULES-FE.md` từ convention thật, và dựng inventory capability ban đầu (`.planning/capabilities/`).

`init.md` chỉ dựng khung rỗng — đúng cho greenfield. Brownfield mà bỏ qua workflow này thì `explore-requirement` không có hiện trạng để tra, `plan-phase` đoán mò, và mọi `REQ-*` sẽ bị gán `add` dù thật ra là `modify`.

**Workflow này không sửa code, không tạo phase, không tạo plan.** Chỉ đọc code và ghi `.planning/`.

## Input

- `.planning/PROJECT.md`, `.planning/CAPABILITIES.md` (đã tồn tại từ `@gs-dev/workflows/init.md` — chạy init trước)
- Đường dẫn các repo/thư mục code của project (hỏi user — xem Bước 1)
- `@gs-dev/references/project.md` (hợp đồng section PROJECT.md)
- `@gs-dev/references/capability.md` (hợp đồng `BHV-*`)
- `@gs-dev/references/capabilities-index.md` (hợp đồng index)
- `@gs-dev/references/rules-be.md`, `@gs-dev/references/rules-fe.md` (rule base để so với code thật)
- `@gs-dev/workflows/sync-capabilities.md` (mode `adopt` — bước ghi file capability)

## Điều kiện tiên quyết

1. `@gs-dev/workflows/init.md` đã chạy (`.planning/PROJECT.md`, `CAPABILITIES.md` tồn tại). Chưa có → chạy init trước, rồi quay lại.
2. Xác định repo code ở đâu. Trong mô hình workspace của gs-dev, repo code là **subfolder riêng** của workspace (vd `shop-be/`, `shop-fe/`), có `.git` riêng, tên nằm trong `.gitignore` — xem `README.md` mục "Dùng cho team nhiều project". Không tự đoán: hỏi user (Bước 1).

## Mode

| Mode | Khi nào | Phạm vi |
|------|---------|---------|
| `full` (mặc định) | Lần đầu adopt một project có sẵn | Toàn bộ: PROJECT.md + RULES + inventory capability |
| `one-capability` | Gọi từ `explore-requirement.md` Bước 0 hoặc `plan-phase.md` khi gặp 1 capability chưa được adopt | Chỉ dựng đúng 1 `{cap}-CAPABILITY.md` + 1 dòng index |

Mode `one-capability` chạy Bước 1 (rút gọn: chỉ xác nhận repo chứa capability đó), rồi Bước 4 → 5 → 6 cho đúng capability đó. Bỏ Bước 2, 3.

## Các bước

### Bước 1 — Khoanh vùng

1. Liệt kê các thư mục con cấp 1 của workspace, loại `gs-dev/`, `.planning/`, `.git/`.
2. Hỏi user qua `AskUserQuestion` (1 lượt): thư mục nào là repo code, và mỗi cái là BE / FE / fullstack / khác. Kèm đề xuất tự suy ra từ manifest tìm được (`package.json` → FE/Node, `pom.xml`/`build.gradle` → BE Java, v.v.).
3. Không có subfolder nào là repo code (code nằm thẳng ở root workspace) → xác nhận lại với user, rồi coi root là repo duy nhất.

### Bước 2 — Điền `PROJECT.md` từ code (mode `full`)

Đọc, rồi điền **giá trị thật** vào đúng các mục của `.planning/PROJECT.md` (hợp đồng: `@gs-dev/references/project.md`):

| Mục PROJECT.md | Đọc từ đâu |
|----------------|------------|
| **Stack** | manifest (`package.json`, `pom.xml`, `build.gradle`, `requirements.txt`, `go.mod`…), lockfile, config framework, thư mục test + test runner khai trong script |
| **Architecture Snapshot** | cây thư mục thật, độ sâu 2–3 mức của repo code (không dán toàn bộ cây) |
| **External Services** | biến env được đọc trong code + `.env.example`/config, SDK client khởi tạo (DB, cache, queue, payment, mail, storage) — mỗi service ghi env vars thật |
| **App Runtime** | script chạy dev trong manifest (`fe_dev_server_cmd`, `be_dev_server_cmd`), port trong config → `app_url`/`be_url`; thư mục test e2e nếu có (`e2e_test_dir`) + lệnh chạy (`e2e_runner_cmd`) |
| **Quality Bar** | config CI (`.github/workflows`, `.gitlab-ci.yml`, `Jenkinsfile`), git hook, script lint/test |

Rule:

- **Không ghi đè giá trị user đã điền** ở `init.md` mà không hỏi. Lệch giữa code và giá trị user điền → hỏi user chọn, mặc định đề xuất giá trị đọc từ code (kèm path làm bằng chứng).
- Không tra ra được thì **để nguyên placeholder** và ghi vào báo cáo cuối (Bước 7) là chưa tra được — không đoán. `app_url` đoán sai làm `verify-phase` fail ở bước `[e2e]` mà tưởng là gap nghiệp vụ.
- `test_accounts`: không tự lấy từ code/seed data rồi ghi vào PROJECT.md. Hỏi user, và theo rule secret của `@gs-dev/references/user-setup.md`.

### Bước 3 — Derive `RULES-BE.md` / `RULES-FE.md` (mode `full`)

`init.md` copy rule base chung. Bước này bổ sung mục **Project-specific** bằng convention **quan sát được trong code**, mỗi rule kèm ≥1 path làm bằng chứng:

- Layer/thư mục: code nghiệp vụ nằm ở đâu, controller/service/repository chia thế nào
- Naming: file, class, hàm, biến env, endpoint
- Error handling: cách throw/catch, kiểu exception dùng chung
- Response format: shape JSON trả về, wrapper, mã lỗi
- State/data fetching (FE): pattern đang dùng
- Test: đặt ở đâu, đặt tên thế nào, chạy bằng lệnh gì

Rule:

- Chỉ ghi convention **đang được tuân theo đa số**. Code có 2 kiểu lẫn lộn → ghi cả 2, đánh dấu cái nào chiếm đa số, và đưa vào báo cáo cuối để user chốt — không tự chọn 1 kiểu rồi ghi như luật.
- Không phát minh rule không có trong code.
- Không sửa code cho khớp rule ở workflow này.

### Bước 4 — Dựng inventory capability

1. Liệt kê **vòng ngoài** của hệ thống — nơi hành vi quan sát được bắt đầu:
   - BE: route/controller/endpoint, message handler, scheduled job
   - FE: route/màn hình/page, form chính
2. Nhóm chúng thành capability theo **khối hành vi người dùng thấy** (vd `order-list`, `order-export`, `auth-login`), không theo layer kỹ thuật (sai: `controllers`, `services`, `utils`).
3. Với mỗi capability, viết 3–8 `BHV-*`: hành vi quan sát được từ ngoài + bằng chứng `path:line`. Theo `@gs-dev/references/capability.md` mục Quy tắc BHV — không ghi chi tiết implementation.
4. `Key files` = điểm vào chính của capability (2–5 path), không liệt kê hết file.

Giới hạn để không nổ context, và để user còn duyệt được:

- Lần đầu adopt: **tối đa 15 capability**. Nhiều hơn → gom theo vùng nghiệp vụ và nói rõ với user rằng vùng chưa adopt sẽ được adopt dần qua mode `one-capability` khi có phase chạm tới.
- Chỉ mô tả hành vi **chính**. Case biên, validate chi tiết bổ sung dần ở `explore-requirement.md` Bước 0 khi có phase thật chạm tới.
- Không đọc hết mọi file của repo. Đi từ vòng ngoài vào, dừng khi đã đủ mô tả hành vi.

[Tùy chọn] Máy có plugin phân tích codebase (vd `understand-anything` với `/understand`, `/understand-domain`) → dùng output của nó làm nguồn gợi ý cho bước 1–2 để nhanh hơn. Vẫn phải tự xác minh path trước khi ghi BHV, và **không** coi plugin đó là bắt buộc: pack này phải chạy được khi không có nó.

### Bước 5 — User duyệt inventory

`inferred-from-code` là suy luận của agent — chưa phải hiện trạng đã chốt. Duyệt theo 2 lượt, không hỏi từng BHV một:

1. **Lượt 1 — danh sách capability**: trình bày bảng `slug | tên | purpose | #BHV | key files`. Hỏi qua `AskUserQuestion`: đúng/thiếu/thừa/gộp-tách. Capability user nói không tồn tại hoặc không quan tâm → bỏ khỏi inventory.
2. **Lượt 2 — BHV của capability đã chốt**: trình bày từng capability kèm BHV + bằng chứng. User xác nhận → BHV đó đổi Nguồn `inferred-from-code` → `verified`. User không xác nhận (chưa chắc, chưa xem) → **giữ `inferred-from-code`**, không tự nâng lên `verified`; như vậy phase sau vẫn dùng được nó làm `Regression guard`, chỉ là phải ghi rõ là suy luận.
   - Inventory lớn → hỏi theo nhóm capability, mỗi lượt một nhóm; đừng dồn hết vào 1 câu hỏi.

### Bước 6 — Ghi file capability

Chạy `@gs-dev/workflows/sync-capabilities.md` **mode `adopt`** với inventory đã duyệt: tạo `.planning/capabilities/{cap}/{cap}-CAPABILITY.md` cho từng capability + append dòng vào Index của `.planning/CAPABILITIES.md`.

### Bước 7 — Báo cáo cái chưa chắc

Trình bày cho user (và ghi vào `.planning/PROJECT.md` mục Key decisions dạng 1 entry `[YYYY-MM-DD] **Adopt codebase** — …` nếu có quyết định cần lưu):

- Mục PROJECT.md còn placeholder vì không tra ra được
- Convention có 2 kiểu lẫn lộn, chờ user chốt
- Vùng code chưa được adopt thành capability (kèm lý do: quá giới hạn 15, hoặc không rõ hành vi)
- Capability còn BHV `inferred-from-code` chưa được user xác nhận

Đây là output thật của workflow, không phải phần phụ: brownfield thì biết rõ **chỗ nào mình chưa biết** quan trọng bằng biết hiện trạng.

## Quy tắc

- Không sửa code, không chạy migration, không tạo file trong repo code. Chỉ ghi `.planning/`.
- Không ghi BHV không có bằng chứng dạng path.
- Không ghi đè giá trị user đã điền trong `PROJECT.md` mà không hỏi.
- Không tạo phase. Tạo phase vẫn là việc của `@gs-dev/workflows/explore-requirement.md`.
- Không dựng `REQ-*` ở workflow này. Capability là *hiện trạng*, REQ là *việc sắp làm* — trộn 2 thứ làm mất chỗ ghi hiện trạng.
- Repo quá lớn để adopt 1 lần → adopt vùng quan trọng nhất trước, ghi rõ vùng còn lại ở Bước 7. Adopt dở còn dùng được; adopt bịa thì không.

## Xong khi

Mode `full`:

- [ ] `.planning/PROJECT.md`: Stack / Architecture Snapshot / External Services / App Runtime / Quality Bar điền bằng giá trị đọc từ code (hoặc còn placeholder + đã báo cáo)
- [ ] `RULES-BE.md`/`RULES-FE.md` có mục Project-specific với rule kèm path bằng chứng (nếu là project app)
- [ ] `.planning/CAPABILITIES.md` có dòng cho mọi capability đã duyệt
- [ ] Mỗi capability có `{cap}-CAPABILITY.md` với ít nhất 1 BHV có bằng chứng path
- [ ] User đã duyệt danh sách capability (lượt 1)
- [ ] Báo cáo Bước 7 đã trình bày

Mode `one-capability`:

- [ ] `{cap}-CAPABILITY.md` của đúng capability đó tồn tại, BHV có bằng chứng path
- [ ] 1 dòng index đã append

## Tiếp theo

Mode `full` → tạo phase đầu tiên: `@gs-dev/workflows/explore-requirement.md` (Mode: tạo phase mới). Hiện trạng giờ đã có, nên Bước 0 (chốt hiện trạng) của nó tra được `BHV-*` thay vì phải đọc lại code từ đầu.

Mode `one-capability` → về lại workflow đã gọi (`explore-requirement.md` Bước 0, hoặc `plan-phase.md` Điều kiện tiên quyết).
