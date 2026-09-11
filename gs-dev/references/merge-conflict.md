# Xử lý conflict trên file global (team nhiều người)

Dùng khi resolve conflict PR đụng `.planning/ROADMAP.md`, `.planning/STATE.md` hoặc `.planning/CAPABILITIES.md` — 3 file global mà nhiều phase/nhiều người vẫn có thể cùng ghi (dạng index/dashboard, mỗi phase hoặc mỗi capability 1 dòng). Cộng thêm `{cap}-CAPABILITY.md` khi 2 phase cùng chạm một capability.

## Rule

- Cả 2 file chỉ **append** dòng mới ở cuối bảng, không insert giữa, không resort. Conflict lúc merge → giữ **cả 2 dòng** của cả 2 bên, không xoá dòng người khác.
- Cột **Thứ tự** trong `ROADMAP.md` Phase Index là hiển thị thuần — không file nào khác tham chiếu tới giá trị này. Renumber lại cột này tự do sau khi merge, không kéo theo rename/sửa gì khác.
- Trùng slug phase (2 người đặt tên phase giống nhau ở 2 branch khác nhau) → git tự báo conflict rõ ràng ngay ở path `.planning/phases/<slug>/` (2 bên tạo cùng path, nội dung khác nhau). Xử lý bằng đổi tên 1 trong 2 slug (và sửa lại mọi `Phụ thuộc:` ở phase khác từng trỏ tới slug đó) — không phải thao tác ngầm, không renumber vì id giờ không phải số.
- `STATE.md` (dashboard global) là **best-effort / derived** — nguồn thật luôn là `{phase}-STATE.md` của từng phase. Dashboard lệch với per-phase STATE → tin per-phase, ghi lại dòng dashboard theo đó. Không cố merge tay 2 bản text dashboard khác nhau.
- `CAPABILITIES.md` (index capability): append-only, 1 dòng/capability. Trùng slug capability ở 2 branch → git báo conflict ở path `.planning/capabilities/<slug>/`; xử lý bằng đổi tên 1 trong 2 slug **và** sửa mọi chỗ trỏ tới nó (cột `Capability` của REQUIREMENTS, `Current`/`Regression guard`, `must_haves.preserved` của PLAN, frontmatter `capability` của CHANGE). Cột `# BHV` là derived — lệch thì tin file capability.
- `{cap}-CAPABILITY.md` khi 2 phase cùng chạm 1 capability: bảng Behaviors và Lịch sử thay đổi đều append-only. Conflict → giữ cả 2 dòng BHV, rồi đánh số lại dòng bị trùng ID theo rule max+1 (**không** tái dùng số đã xoá — `Regression guard`/`preserved` của phase khác có thể còn trỏ tới ID cũ). Không resort bảng.
- `STATE.md` bảng **Lịch sử phase** và bảng **Changes**: cùng rule append-only như bảng Tiến độ. Giữ cả 2 dòng của 2 bên khi conflict.
- `PROJECT.md` mục "Key decisions"/"External Services": list append-only, mỗi entry 1 block — 2 entry khác nhau thường không đụng dòng nhau nên tự merge được; nếu vẫn báo conflict, giữ cả 2 entry.

## Không làm

- Không xoá dòng/entry của người khác để "dọn cho gọn" khi resolve conflict — mất dữ liệu người khác vừa ghi.
- Không cố gán lại số thứ tự làm identity — slug là identity duy nhất, số (nếu có) chỉ là hiển thị.
