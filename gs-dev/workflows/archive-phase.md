# Workflow: Archive Phase (cold storage — tùy chọn)

Chuyển thư mục của phase/change đã xong sang `_archive/`, cho project đã tích nhiều phase và `.planning/phases/` khó nhìn.

**Không phải bước bắt buộc của vòng lặp.** Dọn dashboard đã tự xảy ra: `@gs-dev/workflows/update-state.md` (event `phase_verified`, kết quả pass) tự chuyển dòng phase từ bảng "Tiến độ theo phase" sang "Lịch sử phase" của `.planning/STATE.md`. Workflow này chỉ giải quyết phần còn lại — số lượng thư mục — và nó **có rủi ro** nên chạy có chủ đích, không chạy tự động.

## Rủi ro phải biết trước

gs-dev đọc lại phase cũ ở nhiều chỗ: `@gs-dev/workflows/plan-phase.md` và `execute-plan.md` (rule 2c) tra `{phase}-SUMMARY.md` của phase trước để lấy `key-files`/`must_haves.artifacts`; `explore-requirement.md` Bước 0 tra hiện trạng theo cùng nguồn; `{cap}-CAPABILITY.md` ghi bằng chứng có thể trỏ tới `{phase}-VERIFICATION.md`.

Di chuyển thư mục làm **mọi đường dẫn đã ghi trong các file đó sai**. Vì vậy: archive chỉ sau khi đã quét và xử lý hết reference (Bước 2), không archive phase mà phase đang sống còn phụ thuộc.

## Input

- Danh sách phase (slug) hoặc change (slug) muốn archive (bắt buộc — không tự chọn hộ)
- `.planning/STATE.md`, `.planning/ROADMAP.md`, `.planning/CAPABILITIES.md`
- `.planning/phases/*/`, `.planning/changes/*/`
- `@gs-dev/references/state.md`, `@gs-dev/references/roadmap.md` (hợp đồng 2 file global)

## Điều kiện tiên quyết

1. Phase phải ở trạng thái `done` (có dòng trong bảng **Lịch sử phase** của `.planning/STATE.md`). Change phải `status: done` hoặc `graduated`. Trạng thái khác → không archive.
2. Không phase nào **đang sống** (`planning`/`reviewing`/`executing`/`verifying`/`blocked`) khai phase này ở `Phụ thuộc:` của `{phase}-REQUIREMENTS.md`. Có → dừng, archive sau khi phase đó xong.
3. Không có change nào `in_progress` chạm cùng capability với phase định archive.

## Các bước

1. Xác nhận danh sách với user: liệt kê phase/change sẽ archive + ngày done. User chốt rồi mới đi tiếp.

2. **Quét reference** tới thư mục sắp di chuyển. Tìm chuỗi `.planning/phases/{phase}/` và `{phase}-` trong:
   - `.planning/capabilities/*/`*-CAPABILITY.md` (cột Bằng chứng, Key files)
   - `.planning/phases/*/` của **các phase khác** (REQUIREMENTS, STATE, PLAN, SUMMARY, VERIFICATION)
   - `.planning/changes/*/`
   - `.planning/PROJECT.md`, `ROADMAP.md`, `STATE.md`, `CAPABILITIES.md`

   Mỗi reference tìm được → cập nhật sang path mới `.planning/phases/_archive/{phase}/…` **trong cùng lần chạy này**. Không để lại reference chết: `{cap}-CAPABILITY.md` mất bằng chứng là mất luôn mức tin `verified`, và lần tra hiện trạng sau sẽ coi hành vi đó là chưa biết.

   Reference nằm trong file của phase **đang sống** → không sửa file người khác đang làm: dừng lại, báo user, archive phase này sau.

3. Di chuyển thư mục:
   - `.planning/phases/{phase}/` → `.planning/phases/_archive/{phase}/`
   - `.planning/changes/{change}/` → `.planning/changes/_archive/{change}/`

   Giữ nguyên tên file bên trong (vẫn `{phase}-SUMMARY.md`…) — chỉ đổi thư mục cha, để đường dẫn mới suy ra được từ đường dẫn cũ.

4. Cập nhật `.planning/ROADMAP.md` Phase Index: sửa cột **Thư mục** của đúng dòng phase đó sang `.planning/phases/_archive/{phase}/`. **Không xoá dòng** — Phase Index là danh mục lịch sử, xoá đi là mất dấu phase từng tồn tại và làm slug đó có thể bị tái dùng.

5. Cập nhật `.planning/STATE.md`: bảng **Lịch sử phase**, cột Thư mục của dòng đó → path mới. Bảng **Changes**: cột Ghi chú của change đã archive thêm `archived`.

6. Báo cáo: phase/change đã archive, số reference đã cập nhật, và phase nào bị bỏ lại vì Điều kiện tiên quyết/Bước 2 chặn.

## Quy tắc

- Không archive phase `done` nhưng vừa mới xong. Để lại vài phase gần nhất ở chỗ cũ: đó là các phase hay bị tra lại nhất (phase sau thường dùng lại `key-files` của phase liền trước).
- Không xoá gì. Archive là di chuyển; `.planning/` là nguồn duy nhất ghi lại vì sao code thành ra như hiện tại.
- Không archive khi đang có phase/change chạy dở chạm tới nó.
- Không tự chạy workflow này ở cuối `verify-phase`/`update-state`. Nó phải do user gọi.
- Không sửa file của phase đang sống để dọn reference (xem Bước 2).

## Xong khi

- [ ] Mọi phase/change trong danh sách đã ở `_archive/` (hoặc đã báo rõ vì sao bị bỏ lại)
- [ ] Không còn reference nào trỏ tới path cũ (đã quét lại sau khi di chuyển)
- [ ] ROADMAP Phase Index: cột Thư mục đã trỏ path mới, dòng vẫn còn
- [ ] STATE: Lịch sử phase / Changes đã trỏ path mới

## Tiếp theo

Không có bước bắt buộc nào tiếp. Vòng lặp phase/change chạy như cũ.
