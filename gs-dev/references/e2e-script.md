# Playwright test script (kiểm chứng UI qua script, thay MCP step-by-step)

Dùng bởi `@gs-dev/workflows/review-execution.md` Bước 2 (per-PLAN) và `@gs-dev/workflows/verify-phase.md` mục "Kiểm chứng truth [e2e]" (per-phase).

Mục đích: phần luồng UI có thể lập trình hoá được, lặp lại, xác định trước (login, điều hướng N bước cố định, điền form, submit, assert kết quả) chạy 1 lần bằng lệnh, thay vì agent tự lái từng bước qua Playwright MCP (mỗi `browser_navigate`/`browser_click`/`browser_type`/`browser_snapshot` là 1 lượt round-trip LLM riêng — chi phí chính tỉ lệ thuận với số bước UI). Vẫn là kiểm chứng qua UI thật — script drive browser thật, submit form thật, assert DOM/response thật; không né qua gọi API trực tiếp.

## Điều kiện dùng được (bắt buộc kiểm tra trước khi viết script)

Đủ cả 2:

- `.planning/PROJECT.md` mục Stack › Tests đã ghi Playwright, HOẶC project đã có `@playwright/test` (tồn tại `playwright.config.ts`/`.js`, hoặc có trong `devDependencies` của `package.json`).
- Luồng cần kiểm chứng đã biết trước cấu trúc UI (selector/DOM xác định được từ code vừa đọc, không cần dò tìm sống).

Thiếu điều kiện 1 (project chưa có Playwright test runner) → hỏi user đúng 1 lần: cài `@playwright/test` (+ `npx playwright install`) để dùng cơ chế script (lợi ích: script giữ lại làm regression, không phải viết lại mỗi lần) hay không.

- User đồng ý → cài, ghi `tech-stack.added` vào SUMMARY (nếu ở review-execution) hoặc ghi chú vào VERIFICATION.md (nếu ở verify-phase), rồi dùng script.
- User từ chối/không phản hồi → fallback Playwright MCP step-by-step cho lượt kiểm chứng này, không block PLAN/phase; ghi rõ lý do fallback ("chưa có Playwright test runner, user chọn không cài") vào evidence.

Thiếu điều kiện 2 (cần thăm dò UI chưa biết trước, hoặc case cần agent tự quyết định linh hoạt giữa chừng) → fallback Playwright MCP step-by-step; sau khi thăm dò xong và biết chắc selector/luồng, có thể quay lại viết script cho lần chạy sau (không bắt buộc ngay lượt này).

`checkpoint:human-verify` (cảm quan/thẩm mỹ) không thuộc phạm vi file này — giữ nguyên cơ chế ở `@gs-dev/references/checkpoints.md` (agent tự ghi lại, không assert bằng code).

## Path & giữ hay xoá sau khi chạy

`.planning/PROJECT.md` mục App Runtime cần 2 field (xem mục "Cần thêm vào PROJECT.md" dưới): `e2e_test_dir` (thư mục test thật của project, KHÔNG phải dưới `.planning/`) và `e2e_runner_cmd` (lệnh chạy 1 file spec).

| Cấp | Tên file | Nội dung |
|-----|----------|----------|
| Per-PLAN (review-execution) | `<e2e_test_dir>/{phase}-{plan}.smoke.spec.ts` — `{phase}` là slug phase | 1 file / PLAN, smoke-check đúng phần PLAN vừa làm |
| Per-phase (verify-phase) | `<e2e_test_dir>/{phase}.e2e.spec.ts` — `{phase}` là slug phase | 1 file / phase, 1 `test()` / truth `[e2e]` |

Mặc định **giữ lại** làm regression test thật của project (không xoá sau khi chạy):

- Ưu: lần sau (phase khác đụng lại luồng này, hoặc refactor) chạy lại free, không phải viết lại và không phải trả lại chi phí round-trip; nhất quán với cách `unit test thật` của task `auto` được giữ vĩnh viễn (xem `@gs-dev/workflows/execute-plan.md` mục "Unit test cho task auto") — spec Playwright cũng nên được coi là 1 loại test thật của project, không phải file dùng 1 lần.
- Nhược: phải đặt đúng `e2e_test_dir`, đúng tên file theo bảng trên để không đụng nhau giữa smoke per-PLAN và e2e per-phase; nếu phase sau sửa UI khiến script cũ fail, đó là regression thật — sửa lại script/code, không xoá âm thầm để né fail.

Chỉ xoá ngay sau khi dùng khi: luồng chỉ đúng cho đúng PLAN này, chắc chắn không lặp lại (vd smoke-check 1 field tạm bợ sẽ đổi ngay phase sau), và user xác nhận không cần giữ — ghi rõ lý do xoá trong SUMMARY/VERIFICATION.

## Cấu trúc tối thiểu

```ts
import { test, expect } from '@playwright/test';
// Tìm helper login/fixture đã có trong <e2e_test_dir> trước — dùng lại, không viết lại
// (dùng storageState nếu project đã có pattern — xem mục "Login dùng chung, không lặp lại mỗi lần chạy/retry")

test.describe('[phase]-[plan hoặc name] — [tên PLAN hoặc tên truth]', () => {
  test('[tên riêng, khớp đúng 1 task/1 truth [e2e] — dùng làm target cho --grep]', async ({ page }) => {
    // 1. Login nếu cần — dùng test_accounts từ .planning/PROJECT.md, không hard-code secret thật
    // 2. Đi đúng luồng UI — đúng số bước PLAN/truth mô tả, không thêm bước ngoài phạm vi
    // 3. Thao tác chính (điền form / submit / …)
    // 4. Assert — 1 acceptance_criteria hoặc 1 truth [e2e] = ít nhất 1 expect() cụ thể
    await expect(page.getByText('...')).toBeVisible();
  });
});
```

Quy tắc assert:

- Review-execution: mỗi `acceptance_criteria` của task liên quan UI trong PLAN → ít nhất 1 `expect()`, truy được ngược lại đúng dòng acceptance_criteria đó.
- Verify-phase: nội dung câu truth `[e2e]` (bỏ tiền tố `[e2e]`) → ít nhất 1 `expect()`.
- Không assert mơ hồ ("trang không lỗi", "load được") — assert đúng kết quả nghiệp vụ (text hiển thị, trạng thái, dữ liệu tạo ra, response status quan sát qua UI).
- Mỗi task/mỗi truth là 1 `test()` riêng, đặt tên rõ ràng, không gộp nhiều task/truth vào 1 `test()` — cần thiết để `--grep` (mục "Chạy lại sau khi fix") bắt trúng đúng 1 test.

## Lệnh chạy

```
<e2e_runner_cmd> <file> --trace=retain-on-failure
```

`--trace=retain-on-failure` là cờ CLI thật của `playwright test` — ghi trace cho mọi lần chạy, tự xoá trace của test pass, giữ lại trace.zip cho test fail (dùng khi lệnh gốc trong `e2e_runner_cmd` chưa tự cấu hình trace). Nếu `playwright.config.ts` của project đã có `screenshot: 'only-on-failure'`, ảnh PNG lúc fail sẽ nằm trong `test-results/` — đọc được trực tiếp bằng Read tool (ảnh) khi debug; nếu project chưa có dòng config đó, việc thêm nó là 1 sửa đổi config project 1 lần (không phải cờ CLI lặp lại mỗi lần chạy).

## Fail → debug trước khi kết luận fail

1. Đọc trước, theo thứ tự: thông báo lỗi/stack trong output lệnh → `test-results/.../error-context.md` (Playwright tự ghi snapshot cây accessibility lúc fail, tương đương `browser_snapshot` của MCP) → screenshot PNG (nếu config có, đọc bằng Read tool) → `trace.zip` (mở bằng `npx playwright show-trace <path>` nếu cần soi timeline chi tiết).
2. Đủ để xác định nguyên nhân (sai selector, bug code, assert sai) → sửa rồi chạy lại theo mục "Chạy lại sau khi fix" — lặp tới khi pass hoặc xác nhận thật sự fail. Không mở MCP cho trường hợp này.
3. Không đủ (cần thấy UI sống động, hành vi timing/race, cần thử tương tác để hiểu nguyên nhân) → mở Playwright MCP **tạm thời**: dùng dev server đang chạy (không khởi động thêm — xem mục Reuse dev server), tái hiện **đúng đoạn luồng bị fail** (không toàn luồng), quan sát/`browser_snapshot` để tìm nguyên nhân → đóng browser MCP → chạy lại theo mục "Chạy lại sau khi fix" để xác nhận pass. MCP ở bước này chỉ để debug — evidence cuối cùng ghi vào SUMMARY/VERIFICATION vẫn là kết quả chạy script, không phải kết quả thao tác MCP.

## Chạy lại sau khi fix — không lặp lại phần đã pass

Mỗi task (review-execution) / mỗi truth `[e2e]` (verify-phase) là 1 `test()` riêng trong cùng file spec, đặt tên rõ để `--grep` bắt trúng đúng 1 test. Khi Mode `fix` chỉ sửa 1 task/1 truth cụ thể, lệnh chạy lại chỉ target đúng test đó:

```
<e2e_runner_cmd> <file> --grep "<tên task/truth>" --trace=retain-on-failure
```

Không chạy lại toàn bộ file — các test khác trong cùng PLAN/phase đã pass ở lần chạy trước không cần chạy lại. Chỉ chạy lại toàn bộ file (không `--grep`) khi: lần đầu chạy PLAN/phase đó, hoặc fix ảnh hưởng chung (vd đổi shared component/layout, đổi luồng login) khiến các test khác có khả năng bị ảnh hưởng theo — agent tự đánh giá phạm vi ảnh hưởng của fix trước khi chọn chạy 1 test hay cả file, không mặc định chạy hẹp nếu không chắc.

## Login dùng chung, không lặp lại mỗi lần chạy/retry

Nếu project đã có pattern Playwright `storageState`/global setup (login 1 lần, lưu session ra file, các test khác `test.use({ storageState: ... })` tái dùng) — dùng lại pattern đó. Nếu project chưa có, tạo 1 setup project tối thiểu: login 1 lần qua UI thật (đúng `test_accounts`), lưu `storageState` vào file tạm trong `e2e_test_dir` (vd `.auth/<role>.json`, gitignore nếu chứa token nhạy cảm), các `test()` sau tái dùng qua `storageState` thay vì lặp lại thao tác đăng nhập UI mỗi lần — áp dụng cho cả lần chạy đầu (nhiều test() cùng role trong 1 file) lẫn lần chạy lại sau fix (không phải đăng nhập lại từ đầu chỉ để verify 1 chỗ vừa sửa).

## Reuse dev server

Trước khi khởi động dev server (review-execution Bước 2, hoặc verify-phase): kiểm tra `app_url` đã phản hồi chưa (`curl`/HTTP HEAD). Đã chạy sẵn (do PLAN trước trong cùng phase, hoặc lượt trước chưa tắt) → dùng lại, không khởi động thêm bản mới.

Chỉ tắt dev server khi cả 2 đúng: (a) chính lượt hiện tại là bên tự khởi động (không phải dùng lại của lượt trước), và (b) không còn PLAN nào khác trong phase sắp chạy review-execution tiếp theo. Còn PLAN khác sắp chạy → để lại, tắt ở lượt cuối cùng của phase (thường là cuối `verify-phase`, sau khi kiểm chứng toàn bộ truth `[e2e]`).

## Cần thêm vào `.planning/PROJECT.md` mục App Runtime

| Field | Value |
|-------|-------|
| **e2e_test_dir** | `[vd: e2e/, tests/e2e/ — thư mục test thật của project, không phải dưới .planning/]` |
| **e2e_runner_cmd** | `[vd: npx playwright test — lệnh chạy 1 file spec, agent nối thêm <file> và các cờ cần thiết]` |

Để trống nếu project chưa dùng Playwright test runner (khi đó mọi kiểm chứng UI dùng MCP step-by-step, theo mục "Điều kiện dùng được").
