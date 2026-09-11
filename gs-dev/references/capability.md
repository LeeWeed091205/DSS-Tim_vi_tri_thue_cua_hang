# Template {cap}-CAPABILITY.md

Copy sang `.planning/capabilities/{cap}/{cap}-CAPABILITY.md` qua `@gs-dev/workflows/adopt-codebase.md` (brownfield — inventory ban đầu) hoặc `@gs-dev/workflows/sync-capabilities.md` (capability mới phát sinh từ một phase).

File này là **nguồn thật cho "hệ thống hiện tại làm gì"** — khác với `{phase}-REQUIREMENTS.md` (việc sắp làm) và `{phase}-SUMMARY.md` (việc một plan đã làm). Nó sống lâu hơn phase: phase xong thì đóng lại, capability thì còn mãi và được cập nhật dần.

Vì sao cần: brownfield = "đổi hành vi A thành B". Không có chỗ ghi A thì `plan-phase` phải đoán hiện trạng, `verify-phase` không biết cái gì đang chạy mà không được vỡ.

Token `{cap}` = **slug** capability (vd `order-list`), đúng tên folder `.planning/capabilities/{cap}/`, và là identity duy nhất — không dùng số. Cùng kiểu key với `{phase}`.

## Template

```markdown
# Capability `{cap}`

| Field | Giá trị |
|-------|-------|
| **Tên hiển thị** | `[vd: Danh sách đơn hàng]` |
| **Purpose** | `[1 câu — capability này tồn tại để làm gì, theo góc nhìn người dùng]` |
| **Key files** | `[path/a.ts, path/b.java — điểm vào chính, không liệt kê hết]` |
| **Cập nhật lần cuối** | `[YYYY-MM-DD — phase {phase} hoặc adopt-codebase]` |

## Behaviors (hành vi hiện tại)

| ID | Hành vi | Bằng chứng | Nguồn |
|----|---------|-----------|-------|
| `BHV-01` | `[Hệ thống làm gì, khi điều kiện nào — câu khẳng định quan sát được]` | `[path/file.ts:42 hoặc path/x.test.ts hoặc {phase}-VERIFICATION.md]` | `verified` |

Nguồn: `verified` | `inferred-from-code` | `declared-by-user`

## Lịch sử thay đổi

| Ngày | Phase | Thay đổi |
|------|-------|----------|
| `[YYYY-MM-DD]` | `[{phase} hoặc adopt-codebase]` | `[+BHV-03, ~BHV-01, -BHV-02]` |
```

## Quy tắc BHV

- **Một BHV = một hành vi quan sát được từ ngoài.** Không ghi chi tiết implementation ("dùng useMemo để cache"), không ghi ý định ("sẽ hỗ trợ multi-select"). Sai: "OrderFilter dùng state local". Đúng: "Người dùng lọc đơn theo đúng 1 status mỗi lần".
- **Bằng chứng bắt buộc, dạng tra được:** `path:line`, path file test, hoặc path `{phase}-VERIFICATION.md`. Không chấp nhận "đã có trong code", "theo thiết kế".
- **ID append-only.** BHV bị xoá → gạch khỏi bảng nhưng **không tái sử dụng số**; số tiếp theo luôn là max+1. Lý do: `Regression guard` của phase khác và `must_haves.preserved` của plan cũ có thể còn trỏ tới ID đó — tái dùng số làm chúng trỏ sai hành vi.
- **Nguồn quyết định mức tin:**
  | Nguồn | Nghĩa | Được dùng làm `must_haves.preserved`? |
  |-------|-------|----------------------------------------|
  | `verified` | đã qua test/verify thật, hoặc user xác nhận trực tiếp | có |
  | `inferred-from-code` | agent đọc code suy ra, user chưa xác nhận | có, nhưng phải ghi rõ là suy luận trong VERIFICATION |
  | `declared-by-user` | user khai, chưa tra ra bằng chứng code | không — phải tra ra bằng chứng trước |

## Cross-file reference

Ngoài file này, tham chiếu một behavior bằng dạng đủ **`{cap}:BHV-NN`** (vd `order-list:BHV-03`) — dùng ở cột `Regression guard` của `{phase}-REQUIREMENTS.md`, ở `must_haves.preserved` của PLAN, và ở bảng Truths của `{phase}-VERIFICATION.md`. Trong chính file này thì `BHV-NN` là đủ.

## Quy tắc ghi (team nhiều người)

- 1 capability = 1 file, do phase đang chạm tới nó ghi. Hai phase chạm 2 capability khác nhau → không đụng file nhau.
- Hai phase cùng chạm **một** capability: cả 2 chỉ được append dòng BHV mới ở cuối bảng và append dòng Lịch sử ở cuối — conflict thì giữ cả 2 dòng của 2 bên, rồi dồn lại số BHV trùng theo rule max+1 (xem `@gs-dev/references/merge-conflict.md`).
- Không resort bảng Behaviors, không renumber hàng loạt.
- Index global `.planning/CAPABILITIES.md` (xem `@gs-dev/references/capabilities-index.md`) chỉ append 1 dòng/capability.
