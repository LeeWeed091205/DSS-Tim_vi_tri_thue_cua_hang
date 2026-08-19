# Template RULES-FE.md

Copy sang `.planning/RULES-FE.md` qua `@gs-dev/workflows/init.md` — chỉ khi project là app. File đã có rule base sẵn (áp dụng chung, không phân biệt stack). Khi project cần rule riêng (stack cụ thể, convention đặc thù), bổ sung thêm vào mục "Project-specific" cuối file — không xóa rule base trừ khi rule base đó thật sự không áp dụng cho project. Dùng bởi `execute-plan.md` (viết code), `review-plan.md`/`review-execution.md` (đối chiếu code/plan).

# Rule code Frontend

## Cấu trúc thư mục/component

- Tổ chức theo feature/domain (mỗi feature 1 thư mục gồm component/hook/logic riêng) hơn là theo loại file (`components/`, `hooks/`, `utils/` dùng chung toàn app).
- Component dùng lại nhiều nơi (shared/design-system) tách riêng khỏi component đặc thù 1 feature.
- Trước khi viết component/hook/logic mới, tìm component/hook đã có làm việc tương tự — dùng lại (composition, mở rộng props) thay vì viết bản mới.
- Logic/UI giống nhau xuất hiện ≥2 nơi (cùng task, khác task/phase — kể cả các task/phase có `depends_on` với nhau) → tách hook/component chung, không copy-paste rồi sửa nhỏ. Các task/phase phụ thuộc dùng chung logic phải trỏ về đúng 1 hook/component đó.

## Naming convention

- Component đặt tên PascalCase, mô tả đúng vai trò — không đặt tên chung mơ hồ (`Component1`, `Temp`).
- Hook custom bắt đầu bằng `use`.
- File cùng loại đối tượng dùng nhất quán 1 quy tắc đặt tên trong toàn FE.

## State management / data fetching

- State cục bộ (chỉ 1 component dùng) giữ local state; state dùng chung nhiều nơi mới đưa lên state toàn cục.
- Data fetching qua 1 lớp thống nhất (không rải fetch/axios trực tiếp khắp component) để dễ thêm cache/retry/error handling.
- Giá trị suy ra được (derived) từ state/props khác nên tính trực tiếp lúc render (hoặc cache theo cơ chế memoization của framework) — không tạo thêm state riêng rồi đồng bộ bằng side-effect, tránh render thừa 1 nhịp và bug thiếu dependency.
- Gọi API liên tiếp (search/filter đổi nhanh) phải xử lý race condition — dùng cờ đánh dấu request mới nhất hoặc hủy request cũ (`AbortController` hoặc tương đương) trước khi gán kết quả vào state, tránh response cũ ghi đè response mới.

## Tối ưu re-render (áp dụng khi stack là React)

- Giá trị derived tốn kém, hoặc bị tính lại dư thừa vì component re-render do lý do không liên quan (đổi 1 state UI khác, không ảnh hưởng giá trị đó) — bọc `useMemo`; callback truyền xuống con có `React.memo` — bọc `useCallback`. Không lạm dụng cho phép tính rẻ.
- Dependency array của `useMemo`/`useCallback`/`useEffect` phải đủ — bật eslint rule `react-hooks/exhaustive-deps`, không tự ý bỏ bớt dependency để hết warning (thiếu dependency là bug âm thầm, giữ giá trị cũ sai lúc lẽ ra phải cập nhật).
- Hàm thuần (không đọc props/state/hook riêng của component) được dùng làm callback bên trong `useMemo`/`useCallback` khác — định nghĩa ở phạm vi module (ngoài function component), không định nghĩa lại trong thân component mỗi lần render, tránh reference đổi liên tục làm mất tác dụng memo hóa đang dùng hàm đó làm dependency.
- Bảng/danh sách có nhiều bộ `columns`/`dataSource` thay thế nhau theo 1 cờ hiển thị (VD toggle 2 layout) — memo hóa riêng từng bộ theo đúng dependency của nó, không rebuild toàn bộ khi chỉ đổi cờ hiển thị không liên quan tới data nguồn.

## UI/component convention

- Props có kiểu rõ ràng — không dùng kiểu mơ hồ (`any`) cho props quan trọng.
- Styling theo 1 phương pháp thống nhất trong toàn app — không trộn nhiều cách style khác nhau cho cùng 1 loại component.

## Error handling / loading state

- Mọi màn hình gọi data đều xử lý đủ 3 trạng thái: loading, error, success — không để trắng màn hình hoặc crash khi lỗi.
- Lỗi hiển thị cho user là message thân thiện — không hiện lỗi kỹ thuật thô (stack trace, mã lỗi BE thô).

## Testing convention

- Component có logic quan trọng (không phải UI tĩnh thuần) nên có test hành vi, không chỉ snapshot test.

## Không làm (Anti-pattern)

- Không gọi API trực tiếp trong component UI thuần — tách qua hook/service riêng.
- Không để side-effect (gọi API, thay đổi state ngoài) chạy không kiểm soát trong lúc render.
- Không giữ logic nghiệp vụ quan trọng chỉ ở FE mà không validate lại ở BE.
- Không dùng side-effect (effect hook) để tính lại 1 giá trị suy ra được từ state/props khác — side-effect chỉ dùng cho việc thật sự nằm ngoài render (gọi API, subscribe, đồng bộ hệ thống ngoài UI).
- Không `forEach` (hoặc vòng lặp tương đương) khi cần đợi tuần tự các tác vụ async bên trong — vòng lặp kiểu này không đợi callback async trả về, dùng vòng lặp tuần tự thật (`for...of` + `await`) hoặc `Promise.all` nếu chạy song song.
- Không định nghĩa lại hàm thuần (không cần đọc gì từ closure của component) bên trong thân component mỗi lần render nếu không bắt buộc — định nghĩa ở phạm vi module để giữ reference ổn định.

## Project-specific (bổ sung theo project)

- `[Thêm rule riêng của project này khi cần — ví dụ: framework cụ thể (React/Vue/Angular), state library, design system…]`
