# Checkpoints

Các mẫu (pattern) cho task `checkpoint:*`. Dùng bởi `@gs-dev/workflows/execute-plan.md`.

Set `autonomous: false` khi có bất kỳ checkpoint nào.

## Các loại

| Loại | Khi nào dùng | Có block không? |
|------|------|------|
| `checkpoint:decision` | Con người phải chọn một phương án | Có — dừng, chờ resume-signal |
| `checkpoint:human-verify` | Cần đánh giá thị giác/UX | **Không** — agent tự ghi lại, chạy tiếp; user xem 1 lần duy nhất ở `review-execution.md` Bước 3 |
| `checkpoint:human-action` | Dashboard/đăng ký mà agent không tự làm được | Có — dừng, chờ resume-signal |

Không đặt checkpoint cho việc agent tự động hóa được (cài đặt, sửa code, chạy CLI, test).

`checkpoint:human-verify` không dừng plan giữa đường: từng gây hỏi user 2 lần cho cùng 1 mảng UI (1 lần lúc checkpoint, 1 lần nữa ở Bước 3 khi duyệt). Vì Bước 3 của `review-execution.md` đằng nào cũng duyệt lại toàn bộ diff/kết quả của PLAN, `checkpoint:human-verify` chỉ cần **ghi lại** (`what-built`/`how-to-verify`) vào mục "Cần xem kỹ" của SUMMARY rồi agent tự chạy tiếp — không chờ resume-signal. User xem đúng 1 lần, tại Bước 3, cùng lúc với mọi thứ khác của PLAN.

`checkpoint:decision` và `checkpoint:human-action` vẫn phải block: agent không thể tự chọn phương án hoặc tự làm hành động ngoài (đăng ký dashboard…), nên không thể dời lại chờ Bước 3.

Playwright chạy ở 2 cấp: per-PLAN ở `review-execution.md` Bước 2 (smoke-check phần vừa PLAN đó làm, chỉ khi đụng UI/FE), và per-phase ở `verify-phase` (kiểm chứng toàn bộ must_haves truth `[e2e]`, đúng một lần cuối phase) — ưu tiên script Playwright chạy qua Bash, MCP step-by-step chỉ dùng khi fallback hoặc debug (xem `@gs-dev/references/e2e-script.md`). Có Playwright (script hoặc MCP) không có nghĩa bỏ hết `checkpoint:human-verify` — hai cơ chế phục vụ mục đích khác nhau: Playwright xác nhận hành vi nghiệp vụ đúng (đi được luồng, BE trả đúng), `checkpoint:human-verify` xác nhận cảm quan/thẩm mỹ mà máy không tự chấm được.

## decision

```xml
<task type="checkpoint:decision" gate="blocking">
  <decision>[Cái gì]</decision>
  <context>[Vì sao]</context>
  <options>
    <option id="option-a"><name>[…]</name><pros>[…]</pros><cons>[…]</cons></option>
    <option id="option-b"><name>[…]</name><pros>[…]</pros><cons>[…]</cons></option>
  </options>
  <resume-signal>Chọn: option-a hoặc option-b</resume-signal>
</task>
```

## human-verify

```xml
<task type="checkpoint:human-verify" gate="deferred">
  <what-built>[Cái gì] — [URL]</what-built>
  <how-to-verify>Vào [URL]; kiểm tra: [chỉ phần thị giác]</how-to-verify>
  <note>Không block — ghi vào mục "Cần xem kỹ" của SUMMARY, agent chạy tiếp. User xem tại review-execution.md Bước 3.</note>
</task>
```

Không dùng cho hành vi nghiệp vụ kiểm chứng tự động được — hành vi đó thuộc Playwright ở `review-execution.md` (per-PLAN) hoặc truth `[e2e]` ở `verify-phase` (per-phase) (xem đoạn phía trên).

## human-action

```xml
<task type="checkpoint:human-action" gate="blocking">
  <what-needed>[Các bước chính xác]</what-needed>
  <where>[URL]</where>
  <resume-signal>Gõ "done" khi xong</resume-signal>
</task>
```

Ưu tiên dùng `user_setup` + `{phase}-USER-SETUP.md` cho checklist secret/config.

## Orchestrator

1. Gặp `checkpoint:decision`/`checkpoint:human-action` → tạm dừng, chờ user trả lời bằng resume-signal, rồi chạy tiếp.
2. Gặp `checkpoint:human-verify` → không dừng: ghi `what-built`/`how-to-verify` vào mục "Cần xem kỹ" của SUMMARY, chạy tiếp task kế tiếp ngay.
3. Không khởi động lại plan trừ khi được yêu cầu.
