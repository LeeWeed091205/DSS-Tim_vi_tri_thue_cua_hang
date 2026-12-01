# Roadmap

## Phase Index (Danh mục phase)

| Phase | Tên hiển thị | Mục tiêu | Thứ tự | Thư mục |
|-------|------|------|------|-----------|
| `store-location` | `Lựa chọn địa điểm cửa hàng` | `Dựng CSDL PostgreSQL (Docker) theo ERD 10 bảng, định nghĩa 8 tiêu chí, bộ nạp CSV có validate và dữ liệu giả lập đúng ERD.` | 1 | `.planning/phases/store-location/` |
| `decision-engine` | `Bộ máy quyết định AHP–TOPSIS` | `Cài độ lệch so với nhu cầu (P*, A*), trọng số AHP 8 tiêu chí và xếp hạng TOPSIS, kiểm chứng bằng bộ đối chiếu và dữ liệu thật.` | 2 | `.planning/phases/decision-engine/` |
| `demo-app` | `Demo Streamlit DSS` | `Dựng demo Streamlit trên PostgreSQL (Docker): nhập nhu cầu, xếp hạng, giải thích, độ nhạy, test, README và demo dự phòng.` | 3 | `.planning/phases/demo-app/` |
| `real-data` | `Dữ liệu thật và chốt demo` | `Thu thập, nạp và khóa 10–20 mặt bằng thật; chạy lại xếp hạng, chốt lại P*/A*, cập nhật dump và demo dự phòng trên dữ liệu thật.` | 4 | `.planning/phases/real-data/` |

**Thứ tự**: cột thuần hiển thị/gợi ý execution order cho người đọc — đổi tự do bất kỳ lúc nào, không file nào khác tham chiếu tới giá trị này.

**Phase** (slug): là identity duy nhất của phase — không dùng số. Slug phải khớp đúng tên folder `.planning/phases/<slug>/`.

## Quy tắc ghi (team nhiều người)

- Phase mới → **luôn append** 1 dòng ở cuối bảng, không insert giữa/reorder — tránh conflict khi nhiều người cùng thêm phase.
- Không renumber/reorder hàng loạt — chỉ cột **Thứ tự** của 1 dòng cụ thể được sửa tự do.
- Cột **Thư mục** của một dòng chỉ đổi khi phase đó được archive.
