# Workflow: Verify Phase

Kiểm chứng `must_haves` của phase so với codebase. Task hoàn thành ≠ đạt được goal.

## Input

- Phase (slug) (bắt buộc)
- Mọi `*-PLAN.md` và `*-SUMMARY.md` dưới `.planning/phases/{phase}/`
- `.planning/phases/{phase}/{phase}-REQUIREMENTS.md`, `{phase}-STATE.md` (nguồn chính)
- `.planning/PROJECT.md` (mục App Runtime — `app_url`/dev server cmd/`test_accounts`; cần khi phase có truth `[e2e]`)
- `.planning/ROADMAP.md`, `STATE.md` (global — chỉ cập nhật cuối, xem `update-state.md`)
- `.planning/phases/{phase}/{phase}-DESIGN.md` (nếu có — mục Quyết định được copy sang PROJECT.md ở bước 11)
- `.planning/CAPABILITIES.md` và `.planning/capabilities/{cap}/{cap}-CAPABILITY.md` của capability phase này chạm tới (đọc để đối chiếu hiện trạng; ghi ở bước 11 qua `sync-capabilities.md`)

## Các bước

1. Hợp nhất `must_haves` từ mọi plan (và phần seed của phase trong `{phase}-REQUIREMENTS.md`).
1b. **Kiểm chứng `preserved` trước `truths`.** Với mỗi dòng `preserved` (`{cap}:BHV-NN`): đọc bằng chứng của BHV đó trong `{cap}-CAPABILITY.md`, chạy lại đúng bằng chứng đó (test path → chạy test; `path:line` → đọc code còn làm đúng hành vi; `[e2e]` → chạy như truth `[e2e]` ở mục Playwright dưới). Vỡ 1 dòng `preserved` = **gap**, không phải cảnh báo: phase không được `done` dù mọi `truths` mới đều pass. Lý do đặt trước: regression làm sai cả việc đánh giá `truths` mới.
2. Kiểm chứng từng **truth** không có tiền tố `[e2e]` bằng cách tĩnh (test, HTTP check, hoặc manual check có ghi lại).
3. Kiểm chứng từng **truth** có tiền tố `[e2e]` bằng Playwright — xem mục "Kiểm chứng truth [e2e] qua Playwright (script trước, MCP khi cần)" bên dưới.
4. Kiểm chứng từng **artifact** (tồn tại; tuân theo `contains` / `exports` / `min_lines`).
5. Kiểm chứng từng **key_link** (`pattern` qua search, hoặc đọc `from`/`to` để biết `via`).
6. Xác nhận mọi `REQ-*` của phase xuất hiện trong `requirements-completed` của một SUMMARY nào đó.
7. Ghi `.planning/phases/{phase}/{phase}-VERIFICATION.md`:

```markdown
# Verification Phase {phase}

**Ngày:** YYYY-MM-DD
**Kết quả:** pass | gaps

## Preserved (hành vi cũ không được vỡ)
| BHV | Hành vi | Kết quả | Bằng chứng đã chạy lại |
|-----|---------|--------|------------------------|

## Truths
| Truth | Kết quả | Bằng chứng |
|-------|--------|----------|

## Artifacts
| Path | Kết quả | Ghi chú |
|------|--------|-------|

## Key links
| From → To | Kết quả | Ghi chú |
|-----------|--------|-------|

## Bao phủ requirement
| REQ-ID | Kết quả | SUMMARY sở hữu |
|--------|--------|---------------|

## Gaps
- [ ] …
```

## Kiểm chứng truth [e2e] qua Playwright (script trước, MCP khi cần)

Chỉ chạy khi phase có ≥1 truth mang tiền tố `[e2e]`. Đây là lần kiểm chứng **toàn bộ must_haves `[e2e]` của phase**, chạy đúng một lần cuối phase ở `verify-phase` — không chạy per-task. Khác với script/Playwright per-PLAN ở `@gs-dev/workflows/review-execution.md` Bước 2 (chỉ smoke-check phần vừa PLAN đó làm khi đụng UI/FE, không phải toàn bộ must_haves). Hai cấp này dùng chung 1 dev server khi có thể — xem bước 2.

1. Đọc `.planning/PROJECT.md` mục App Runtime. Thiếu `app_url`/dev server cmd → dừng lại, yêu cầu user điền trước khi tiếp tục — không đoán URL/lệnh.
2. Khởi động dev server (reuse nếu đã chạy sẵn từ `review-execution.md`) — theo `@gs-dev/references/e2e-script.md` mục "Reuse dev server".
3. Kiểm tra điều kiện dùng script — theo `@gs-dev/references/e2e-script.md` mục "Điều kiện dùng được". Đủ điều kiện → bước 4. Không đủ (fallback) → bước 5.
4. **Cách chính — script Playwright chạy qua Bash:** với mỗi truth `[e2e]`, viết + chạy `test()` theo cấu trúc và path ở `@gs-dev/references/e2e-script.md` (đăng nhập bằng `test_accounts` nếu cần, đi đúng luồng màn hình — không gọi thẳng API để né qua FE); nội dung câu truth (bỏ tiền tố `[e2e]`) ánh xạ trực tiếp thành `expect()` cụ thể. Fail → sang bước 6 (debug) trước khi ghi Gaps.
5. **Fallback — Playwright MCP step-by-step** (chỉ khi rơi vào điều kiện fallback ở bước 3): dùng `browser_navigate`/`browser_click`/`browser_type`/`browser_snapshot` thao tác đúng như user thật qua UI (đăng nhập bằng `test_accounts` nếu cần, đi đúng luồng màn hình); chụp snapshot/screenshot ở mỗi bước quan trọng; quan sát kết quả UI và response/lỗi từ BE (`browser_console_messages`/`browser_network_requests` khi cần).
6. Script fail → debug theo `@gs-dev/references/e2e-script.md` mục "Fail → debug trước khi kết luận fail"; sửa, chạy lại đúng `test()` của truth đó (mục "Chạy lại sau khi fix", trừ khi fix ảnh hưởng chung). Không tự sửa code nghiệp vụ ở bước này nếu nguyên nhân là gap thật (sửa thuộc `plan-phase` mode `gap_closure` sau khi update-state chạy) — chỉ tự sửa nếu nguyên nhân là script/selector sai. Sau `gap_closure` sửa xong quay lại verify-phase: chỉ chạy lại `test()` của truth vừa fix, không chạy lại toàn bộ file `[e2e]` của phase trừ khi fix ảnh hưởng chung.
7. Ghi evidence vào cột "Bằng chứng" của bảng Truths trong VERIFICATION.md, dạng `kind: e2e` (vocabulary xem `@gs-dev/references/summary.md`): cách đã kiểm chứng (script hay MCP), path file `*.spec.ts` nếu là script, kết quả quan sát, pass/fail (kèm đường dẫn screenshot/trace nếu có).
8. Fail (không hội tụ sau debug, hoặc là gap thật) → ghi vào mục Gaps của VERIFICATION.md.
9. Xong kiểm chứng (pass hoặc fail đã ghi) → đóng browser MCP (nếu có mở) và tắt dev server — điểm dọn dẹp cuối cùng của phase, tắt bất kể server do chính bước 2 này khởi động hay kế thừa từ `review-execution.md` Bước 2, theo `@gs-dev/references/e2e-script.md` mục "Reuse dev server".

10. **Duyệt cùng user**: trình bày toàn bộ `VERIFICATION.md` (bảng Truths — đặc biệt kết quả kiểm chứng UI cho các truth `[e2e]` — Artifacts, Key links, Coverage, Gaps) cho user xem trước khi chốt.
   - User đồng ý → sang bước 11.
   - User phát hiện thêm gap → bổ sung vào mục Gaps của `VERIFICATION.md`, cập nhật lại trước khi sang bước 11.
11. **Kết quả pass** và phase có `{phase}-DESIGN.md` → copy mục **Quyết định** của nó sang `.planning/PROJECT.md` mục **Key decisions**, mỗi quyết định 1 entry append-only dạng `[YYYY-MM-DD] **[Quyết định]** — chọn [X], vì [lý do]` (kèm phase slug). Chỉ copy quyết định đã thật sự ship — quyết định bị đổi giữa chừng thì copy bản cuối, không copy bản bị bỏ. DESIGN giữ nguyên tại chỗ làm dấu vết (gồm cả phương án bị loại); `PROJECT.md` mới là nơi tra quyết định cấp project.
12. **Kết quả pass** → chạy `@gs-dev/workflows/sync-capabilities.md {phase}`: ghi hành vi vừa kiểm chứng vào tầng capability (`.planning/capabilities/{cap}/{cap}-CAPABILITY.md` + index `.planning/CAPABILITIES.md`). Kết quả `gaps` → bỏ qua bước này, hành vi chưa chắc thì chưa được ghi vào tầng hiện trạng.
13. Chạy `@gs-dev/workflows/update-state.md` (event `phase_verified`) — dù kết quả pass hay gaps; event này tự xử lý cả 2 case (pass → `done`, gaps → `planning`).
14. Khi có **gaps**: sau khi update-state chạy xong, tạo fix plan (`plan-phase` mode `gap_closure`); không đánh dấu phase done.

## Xong khi

VERIFICATION.md đã ghi (gồm bằng chứng kiểm chứng UI cho mọi truth `[e2e]`); user đã xem/duyệt VERIFICATION.md; nếu pass thì quyết định trong DESIGN (nếu có) đã copy sang PROJECT.md và tầng capability đã đồng bộ qua `sync-capabilities.md`; STATE phản ánh `done` hoặc các gap còn lại.
