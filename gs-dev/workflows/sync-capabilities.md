# Workflow: Sync Capabilities

Ghi kết quả đã kiểm chứng của một phase vào tầng capability — cập nhật "hệ thống hiện tại làm gì" (`{cap}-CAPABILITY.md`) sau khi phase pass verify.

Đây là bước làm cho brownfield chạy được: không có nó, hiện trạng chỉ nằm rải rác trong SUMMARY/VERIFICATION của từng phase và phase sau vẫn phải đoán.

## Input

- Phase (slug) (bắt buộc)
- `.planning/phases/{phase}/{phase}-REQUIREMENTS.md` (cột `Kind`, `Capability`, `Current`, `Regression guard` — nguồn của delta)
- `.planning/phases/{phase}/{phase}-VERIFICATION.md` (nguồn bằng chứng)
- `.planning/phases/{phase}/{phase}-*-SUMMARY.md` (`capabilities-touched` — capability cần mở; `key-files` — nguồn Key files)
- `.planning/CAPABILITIES.md` (index global)
- `.planning/capabilities/{cap}/{cap}-CAPABILITY.md` của mọi capability phase này chạm tới (có thể chưa tồn tại)
- `@gs-dev/references/capability.md` (template per-capability)
- `@gs-dev/references/capabilities-index.md` (template index global)

## Khi nào chạy

- Bởi `@gs-dev/workflows/verify-phase.md` ngay sau khi VERIFICATION cho kết quả **pass** và user đã duyệt — trước `update-state.md` event `phase_verified`.
- Bởi `@gs-dev/workflows/quick-change.md` Bước 5 khi một change ở lane nhẹ đã `done` (mode `change`, xem dưới).
- Bởi `@gs-dev/workflows/adopt-codebase.md` khi dựng inventory ban đầu (mode `adopt`, xem dưới).
- Chạy tay khi cần ghi lại sau khi sửa VERIFICATION.

Không chạy khi VERIFICATION còn **gaps** — hành vi chưa chắc thì chưa được ghi vào tầng hiện trạng.

## Điều kiện tiên quyết

1. `{phase}-VERIFICATION.md` tồn tại và **Kết quả: pass**. Nếu `gaps` → dừng, báo phải đóng gap trước (`plan-phase` mode `gap_closure`).
2. Mọi `REQ-*` của phase có cột `Capability` điền. Thiếu → hỏi user qua `AskUserQuestion` gán capability nào (kèm option: capability đã có trong index / tạo capability mới với slug đề xuất). **Không tự đoán rồi ghi.**
3. Mọi `REQ-*` có `Kind` ∈ `add` | `modify` | `remove`. Thiếu → hỏi user, không mặc định `add` (mặc định sai làm mất dấu việc sửa hành vi cũ).

## Các bước

1. Đọc REQUIREMENTS + VERIFICATION + mọi SUMMARY của phase. Tập capability cần mở = hợp của `capabilities-touched` trong các SUMMARY, đối chiếu với cột `Capability` của REQUIREMENTS — lệch nhau thì tin REQUIREMENTS và báo user. Gom thành danh sách delta, mỗi dòng: `REQ-ID | Kind | {cap} | hành vi target | bằng chứng | BHV bị ảnh hưởng`.
   - **Bằng chứng** lấy theo thứ tự ưu tiên: cột "Bằng chứng" của bảng Truths trong VERIFICATION → `coverage[].verification[].ref` trong SUMMARY → `key-files` của SUMMARY. Không tra ra bằng chứng dạng path → dừng REQ đó lại, báo user, không ghi BHV không có bằng chứng.
   - **BHV bị ảnh hưởng** với `Kind = modify|remove` lấy từ cột `Current` của REQ (đã ghi dạng `{cap}:BHV-NN` từ lúc explore).

2. Với mỗi `{cap}` xuất hiện trong danh sách delta, đọc `.planning/capabilities/{cap}/{cap}-CAPABILITY.md` (có thể chưa có) rồi áp delta:

   | Kind | Áp vào `{cap}-CAPABILITY.md` |
   |------|------------------------------|
   | `add` | Append dòng BHV mới ở cuối bảng Behaviors, ID = max hiện có + 1 (kể cả ID đã xoá — không tái dùng số). Nguồn `verified` |
   | `modify` | Sửa **đúng** dòng BHV nêu ở cột `Current`: cập nhật mô tả hành vi + bằng chứng mới + Nguồn `verified`. **Giữ nguyên** mọi BHV khác của capability — kể cả BHV không được REQ nào nhắc tới |
   | `remove` | Xoá dòng BHV nêu ở cột `Current` khỏi bảng Behaviors. Không xoá file, không renumber các BHV còn lại |

   Cập nhật thêm: `Key files` (thêm path mới từ SUMMARY `key-files`, không xoá path cũ vẫn còn tồn tại), `Cập nhật lần cuối` = ngày hôm nay + `{phase}`, và append 1 dòng `Lịch sử thay đổi` dạng `+BHV-05, ~BHV-01, -BHV-03`.

3. Capability chưa tồn tại (chỉ xảy ra khi mọi REQ của nó là `Kind = add`): tạo `.planning/capabilities/{cap}/` + `{cap}-CAPABILITY.md` theo `@gs-dev/references/capability.md`, điền `Purpose` từ Mục tiêu của REQ liên quan, `Key files` từ SUMMARY, các BHV từ delta `add`. Rồi **append 1 dòng** vào Index của `.planning/CAPABILITIES.md`.
   - `Kind = modify|remove` trỏ tới capability chưa tồn tại là **lỗi dữ liệu** — dừng lại, báo user: hoặc REQ đã khai sai `Kind`, hoặc capability chưa được adopt (chạy `@gs-dev/workflows/adopt-codebase.md` trước).

4. Capability sau khi áp delta còn **0 BHV**: không xoá file, không xoá folder. Ghi `# BHV` = 0 ở index và báo user: "capability `{cap}` không còn behavior nào — xác nhận đã retire thật thì xoá tay `.planning/capabilities/{cap}/` và dòng index". Xoá tự động thì mất cả `Purpose` + `Lịch sử thay đổi`, không phục hồi được từ file khác.

5. Đồng bộ cột `# BHV` ở `.planning/CAPABILITIES.md` cho mọi capability vừa sửa. Không đụng dòng capability khác, không resort bảng.

6. Trình bày diff cho user: mỗi capability liệt kê BHV nào thêm/sửa/xoá, kèm bằng chứng. User phát hiện sai → sửa rồi trình bày lại; không tự chốt.

## Mode: change (gọi từ `quick-change.md` Bước 5)

Nguồn delta là 1 file `.planning/changes/{change}/{change}-CHANGE.md` thay cho REQUIREMENTS/VERIFICATION của phase. Khác mode mặc định ở:

1. Điều kiện tiên quyết: file CHANGE phải có `status: done` và bảng **Verification** điền đủ (Acceptance / `preserved` / Test suite). `status` khác `done` → dừng.
2. Delta chỉ có **1 dòng**: `kind` + `capability` + Target + bằng chứng (lấy từ bảng Verification) + BHV bị ảnh hưởng (lấy từ mục **Hiện trạng**). Áp theo cùng bảng `add`/`modify`/`remove` ở Bước 2.
3. Cột `Phase` của Lịch sử thay đổi ghi `change:{change}` thay cho slug phase.
4. Không đọc SUMMARY/`capabilities-touched` — lane change không có SUMMARY. `Key files` lấy từ `files_modified` của file CHANGE.

## Mode: adopt (gọi từ `adopt-codebase.md`)

Khác mode mặc định ở 3 điểm, phần còn lại giống:

1. Nguồn delta là inventory do `adopt-codebase.md` quét từ code, **không** phải REQUIREMENTS/VERIFICATION của phase nào.
2. Nguồn (source) của mọi BHV ghi là `inferred-from-code`, trừ BHV user xác nhận trực tiếp ở bước duyệt inventory → `verified`.
3. Cột `Phase` của Lịch sử thay đổi ghi `adopt-codebase` thay cho slug phase.

## Quy tắc

- **Merge, không ghi đè.** Không bao giờ viết lại toàn bộ bảng Behaviors từ delta — delta chỉ nói về BHV nó nhắc tới; phần còn lại là hiện trạng đã được kiểm chứng trước đó, xoá đi là mất dữ liệu.
- **Idempotent.** Chạy lại cho cùng một phase phải cho kết quả y hệt: `add` mà BHV mô tả cùng hành vi đã tồn tại → coi như `modify` dòng đó, không tạo dòng trùng.
- Không ghi BHV không có bằng chứng dạng path tra được.
- Không ghi chi tiết implementation vào BHV (xem `@gs-dev/references/capability.md` mục Quy tắc BHV).
- Không đụng capability mà phase này không có REQ nào trỏ tới.
- Không chạy `update-state.md` ở workflow này — `verify-phase.md` tự chạy sau đó (event `phase_verified`).

## Xong khi

- [ ] Mọi `{cap}` phase chạm tới đã có `{cap}-CAPABILITY.md` cập nhật (BHV + Key files + Cập nhật lần cuối + Lịch sử thay đổi)
- [ ] `.planning/CAPABILITIES.md` có dòng cho mọi capability mới, cột `# BHV` khớp
- [ ] Mọi BHV vừa ghi có bằng chứng dạng path
- [ ] User đã xem diff capability

## Tiếp theo

Về lại `@gs-dev/workflows/verify-phase.md` — chạy `update-state.md` (event `phase_verified`).
