# Template RULES-BE.md

Copy sang `.planning/RULES-BE.md` qua `@gs-dev/workflows/init.md` — chỉ khi project là app. File đã có rule base sẵn (áp dụng chung, không phân biệt stack). Khi project cần rule riêng (stack cụ thể, convention đặc thù), bổ sung thêm vào mục "Project-specific" cuối file — không xóa rule base trừ khi rule base đó thật sự không áp dụng cho project. Dùng bởi `execute-plan.md` (viết code), `review-plan.md`/`review-execution.md` (đối chiếu code/plan).

# Rule code Backend

## Cấu trúc layer/thư mục

- Tách rõ layer: entrypoint (controller/handler) → business logic (service) → data access (repository/DAO). Không viết business logic trong controller, không query trực tiếp trong service nếu đã có layer DAO.
- Mỗi module/feature là 1 thư mục riêng — không rải file thuộc nhiều chức năng khác nhau vào 1 thư mục "utils" chung.

## Tái sử dụng code

- Trước khi viết hàm/service mới, tìm hàm/service đã có làm việc tương tự (cùng module hoặc layer chung) — dùng lại, không viết bản mới.
- Logic giống nhau xuất hiện ≥2 nơi (cùng task, khác task, khác phase — kể cả các phase/task có `depends_on` với nhau) → tách thành hàm/service chung, không copy-paste rồi sửa nhỏ. Các task/phase phụ thuộc dùng chung logic phải trỏ về đúng 1 hàm chung đó.
- Hàm chung đủ lớn (nhiều tham số, nhiều nhánh, hoặc dùng ở ≥3 nơi) → tách file/module riêng ở layer phù hợp (service/util chung của domain), không nhồi vào file gọi nó.
- Mục tiêu: sửa logic 1 lần ở hàm chung — không phải lần lại từng nơi đã copy khi có bug/thay đổi yêu cầu.

## Naming convention

- Tên file/class/function mô tả đúng chức năng, không viết tắt tối nghĩa.
- Nhất quán 1 case convention trong toàn BE cho cùng 1 loại đối tượng (không trộn camelCase và snake_case cho cùng loại).
- Tên hàm là động từ (`getUser`, `createOrder`); tên biến/class là danh từ.

## API / Response format

- Mọi response cùng 1 shape nhất quán (success/error đều theo cấu trúc cố định, ví dụ `{ data, error }` hoặc tương đương).
- Status code đúng ngữ nghĩa HTTP (2xx thành công, 4xx lỗi input/permission, 5xx lỗi hệ thống) — không trả 200 kèm `success: false` trong body khi lỗi rõ là 4xx/5xx.
- Không leak stack trace / chi tiết nội bộ ra response lỗi cho client.

## Error handling

- Bắt lỗi ở boundary (controller/handler) — không để lỗi rơi tự do ra ngoài mà không qua xử lý.
- Phân biệt lỗi nghiệp vụ (expected — trả message rõ cho client) và lỗi hệ thống (unexpected — log đầy đủ, trả message chung).
- Không catch rồi nuốt lỗi im lặng (catch rỗng, không log không throw lại).

## Data access

- Mọi thay đổi dữ liệu nhiều bước phải nằm trong transaction.
- Không nối string để tạo query (rủi ro SQL injection) — dùng parameterized query/ORM.
- Migration chạy lại được an toàn (idempotent) hoặc có rollback rõ ràng.

## Testing convention

- Business logic quan trọng phải có unit test thật (không chấp nhận chỉ build/`tsc --noEmit` pass).
- Test không phụ thuộc thứ tự chạy, không phụ thuộc state để lại từ test khác.

## Security checklist

- Validate input ở boundary trước khi vào business logic.
- Check auth/permission trước khi thực thi hành động — không chỉ chặn ở FE.
- Không hard-code secret/credential trong code — dùng env/secret manager.

## Không làm (Anti-pattern)

- Không viết logic nghiệp vụ trong migration.
- Không để 1 function làm quá nhiều việc không liên quan (vi phạm single responsibility).
- Không bắt exception, log rồi chạy tiếp như chưa có gì xảy ra khi state thực tế đã không nhất quán.

## Project-specific (bổ sung theo project)

- `[Thêm rule riêng của project này khi cần — ví dụ: framework cụ thể, convention đặt tên riêng, layer đặc thù…]`
