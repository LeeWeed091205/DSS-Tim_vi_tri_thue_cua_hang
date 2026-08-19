# Template PROJECT.md

Copy sang `.planning/PROJECT.md` qua `@gs-dev/workflows/init.md`.

# Project

## Identity (Định danh)

| Field | Value |
|-------|-------|
| **Tên** | `[TÊN_PROJECT]` |
| **Mô tả 1 dòng** | `[Làm gì]` |
| **Người dùng chính** | `[Ai]` |
| **Repo / root** | `[path hoặc URL]` |

## Goal (Mục tiêu)

**Outcome (trạng thái hoàn thành):** `[Trạng thái v1 hoàn thành, đo lường được]`

**Non-goals (không làm):**

- `[Việc loại trừ]`

## Stack

| Layer | Lựa chọn | Ghi chú |
|-------|--------|-------|
| Runtime / ngôn ngữ | | |
| App framework | | |
| UI | | |
| Data | | |
| Auth | | |
| Tests | | |
| Deploy | | |

**Constraints (ràng buộc):**

- `[Giới hạn cứng agent phải tuân thủ]`

## Architecture Snapshot (Sơ đồ kiến trúc)

    app/
      api/
      features/
    lib/

**Key decisions (quyết định quan trọng):**

Mỗi quyết định là 1 entry riêng, luôn thêm cuối mục này (không sửa/xoá entry cũ) — append-only để nhiều người thêm không conflict.

- `[YYYY-MM-DD]` **[Quyết định]** — chọn `[lựa chọn]`, vì `[lý do]`

## External Services (Dịch vụ ngoài)

Mỗi service là 1 entry riêng, luôn thêm cuối mục này (append-only).

- **[Service]** — mục đích: `[…]`; env vars: `[…]`; cần setup thủ công: `có`/`không`

## App Runtime (Chạy app để verify)

Dùng bởi `@gs-dev/workflows/verify-phase.md` khi cần kiểm chứng truth `[e2e]` (toàn bộ must_haves, cuối phase), và bởi `@gs-dev/workflows/review-execution.md` Bước 2 khi PLAN đụng UI/FE (smoke-check phần PLAN đó vừa làm) — ưu tiên script Playwright chạy qua Bash (`@gs-dev/references/e2e-script.md`), MCP chỉ dùng khi fallback.

| Field | Value |
|-------|-------|
| **app_url** | `[vd: http://localhost:5173]` |
| **fe_dev_server_cmd** | `[vd: npm run dev --prefix pakn-frontend]` |
| **be_dev_server_cmd** | `[vd: mvn spring-boot:run -f gspb-backend]` |
| **be_url** | `[vd: http://localhost:8080 — nếu FE gọi BE qua origin khác app_url]` |
| **e2e_test_dir** | `[vd: e2e/, tests/e2e/ — thư mục test thật của project, không phải dưới .planning/. Để trống nếu project chưa dùng Playwright test runner]` |
| **e2e_runner_cmd** | `[vd: npx playwright test — lệnh chạy 1 file spec, xem @gs-dev/references/e2e-script.md]` |

**Test accounts (tài khoản test):**

| Role | Username/Email | Password | Ghi chú |
|------|----------------|----------|-------|
| | | | `[nguồn: env/secret — không hard-code secret thật nếu nhạy cảm, ghi cách lấy]` |

Để trống nếu phase chưa có truth `[e2e]` nào (chưa cần Playwright MCP).

## Quality Bar (Tiêu chuẩn chất lượng)

- `[vd: build + test pass]`
- `[vd: không có secret trong git]`

## Planning Links (Liên kết tài liệu planning)

| Tài liệu | Vai trò |
|-----|------|
| `ROADMAP.md` | Phase Index (tóm tắt) — chi tiết ở `phases/{phase}/{phase}-REQUIREMENTS.md` |
| `STATE.md` | Dashboard tổng hợp (tóm tắt) — chi tiết ở `phases/{phase}/{phase}-STATE.md` |
| `phases/{phase}/{phase}-REQUIREMENTS.md` | Requirements + must-haves của phase |
| `phases/{phase}/{phase}-STATE.md` | Trạng thái + bàn giao chi tiết của phase |
| `phases/{phase}/{phase}-{plan}-PLAN.md` | Plan có thể thực thi |
| `phases/{phase}/{phase}-{plan}-SUMMARY.md` | Kết quả plan |
