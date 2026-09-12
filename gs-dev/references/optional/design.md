# Phase Design (Tùy chọn)

Không thuộc vòng lặp mặc định. Dùng khi một phase có **ngã ba thật về cách làm** — chốt HOW trước khi `plan-phase` viết task.

Output: `.planning/phases/{phase}/{phase}-DESIGN.md`

Bên tiêu thụ (consumer): `plan-phase` (cách làm — ràng buộc task), `review-plan` (đối chiếu task có theo đúng phương án đã chốt không).

Phân vai với 2 file cạnh nó:

| File | Trả lời | Bắt buộc |
|------|---------|----------|
| `{phase}-REQUIREMENTS.md` | **WHAT** — REQ, Kind, Current, Acceptance | Có |
| `{phase}-SPEC.md` | **WHAT** đã làm rõ qua Q&A — Current/Target/Acceptance, Boundaries | Không |
| `{phase}-DESIGN.md` | **HOW** — chọn phương án nào, vì sao, loại cái gì | Không |

Không nhét HOW vào SPEC: SPEC là WHAT-lock, trộn vào là mất tác dụng khoá scope.

## Khi nào tạo

Chỉ tạo khi **ít nhất một** điều đúng:

- Có ≥2 phương án khả thi mà `files_modified` / `must_haves.preserved` / số caller bị chạm **khác nhau đáng kể**
- Quyết định **khó đảo** về sau: schema DB, contract API đã publish, chọn thư viện nền, chiến lược migration
- Phương án chạm ≥2 capability

Không đúng cái nào → **bỏ qua**, đi thẳng `plan-phase`. Phase chỉ có một cách làm hiển nhiên mà vẫn viết DESIGN là thủ tục rỗng.

Brownfield hay rơi vào đây hơn greenfield: một `REQ` `Kind = modify` thường có ≥2 cách thật sự khác nhau — sửa tại chỗ / thêm lớp adapter giữ tương thích / refactor rồi mới sửa — và blast radius của chúng khác hẳn nhau.

## Template

```markdown
# Phase `{phase}` — Design

**Tạo lúc:** [YYYY-MM-DD]
**Trigger:** [điều kiện nào ở mục "Khi nào tạo" đã kích hoạt file này]
**REQ liên quan:** [REQ-…, REQ-…]

## Bối cảnh (Context)

[Ràng buộc thật từ code hiện tại — trỏ `{cap}:BHV-NN` và `path:line`, không mô tả chung chung]

## Phương án đã cân nhắc

| Phương án | Cách làm (1 câu) | Blast radius | Rủi ro chính | Chọn? |
|-----------|------------------|--------------|--------------|-------|
| A | `[…]` | `[N file, M caller, BHV bị chạm]` | `[…]` | ✅ |
| B | `[…]` | `[…]` | `[…]` | ❌ |

## Quyết định

- **[Tên quyết định]** — chọn **[A]**, vì `[lý do]`; loại **[B]** vì `[lý do]`
  - Hệ quả cho plan: `[task/file nào bị ràng buộc bởi quyết định này]`
  - Đảo được không: `[dễ / khó — nếu khó, ghi rõ cái gì khoá lại]`

## Không làm (Non-goals)

- `[…]` — `[vì sao]`

## Câu hỏi còn mở

- `[…]` — `[sẽ chốt ở đâu: checkpoint:decision trong plan nào, hay chờ user]`
```

## Quy tắc

- **Blast radius phải là số tra được**, không phải cảm tính: đếm caller trực tiếp của path ở `Current`, đếm `BHV-*` của capability liệt kê file đó trong `Key files`. Cùng cách tra như `@gs-dev/phase-prompt.md` mục **Blast radius**.
- Phương án bị loại vẫn phải ghi lý do. Xoá đi thì lần sau có người đề xuất lại đúng cách đã bị loại, không ai nhớ vì sao.
- Quyết định nào chưa chốt được vì cần user quyết → **không đoán**: đưa vào mục "Câu hỏi còn mở" và gắn với một task `checkpoint:decision` trong plan.
- Không viết chi tiết implementation cấp dòng lệnh — đó là việc của `<action>` trong PLAN. DESIGN chỉ ràng buộc **hướng**.
- Phương án đã chốt đổi sau khi plan đã viết → sửa DESIGN trước, rồi mới sửa PLAN; không để 2 file lệch nhau.

## Vòng đời

1. `@gs-dev/workflows/explore-requirement.md` tạo (sau khi WHAT chốt, gặp trigger ở trên).
2. `@gs-dev/workflows/plan-phase.md` đọc — DESIGN là **nguồn chân lý cho cách làm**; task không được tự chọn hướng khác.
3. `@gs-dev/workflows/review-plan.md` đối chiếu task với phương án đã chốt.
4. Phase pass verify → mục **Quyết định** được copy sang `.planning/PROJECT.md` mục **Key decisions** (append-only). DESIGN không phải nơi lưu lâu dài — nó là nơi *ra* quyết định; nơi *tra* quyết định cấp project vẫn là `PROJECT.md`.
