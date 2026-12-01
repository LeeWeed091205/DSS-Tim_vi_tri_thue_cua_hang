# Phase `decision-engine` — Design

**Tạo lúc:** 2026-11-24 (chuyển từ `store-location-DESIGN.md` khi tách phase cùng ngày; nội dung quyết định không đổi)
**Trigger:** ≥2 phương án có phạm vi ảnh hưởng khác nhau đáng kể (số tiêu chí AHP, dữ liệu, UI, kịch bản độ nhạy) + quyết định khó đảo về sau (cấu trúc mô hình quyết định và data contract).
**REQ liên quan:** `REQ-NEED-01`, `REQ-AHP-01`, `REQ-TOPSIS-01` (phase này); ảnh hưởng tới `REQ-CRITERIA-01` (phase `store-location`) và `REQ-EXPLAIN-01`, `REQ-UI-01`, `REQ-SENSITIVITY-01` (phase `demo-app`)

## Bối cảnh (Context)

Phase greenfield, chưa có code, chưa có `BHV-*`. Đề cương ban đầu (`ke-hoach-he-tro-giup-quyet-dinh.md` mục 7.1) đặt giá thuê là tiêu chí chi phí ("càng rẻ càng tốt") và diện tích là tiêu chí lợi ích ("càng lớn càng tốt") trong TOPSIS.

Giảng viên phản biện: người dùng chọn mặt bằng **theo nhu cầu**, không theo "càng lớn/càng rẻ càng tốt". Hai thuộc tính này nên có **một tham số nhu cầu** do người dùng nhập, và mỗi mặt bằng được so sánh với tham số đó bằng **phép so sánh hai ngôi** (hai toán hạng: giá trị mặt bằng `x` và tham số `p`). Giảng viên **không muốn lọc cứng** (hard filter).

Lý do mô hình đơn điệu (lợi ích/chi phí) không phù hợp: diện tích thừa không làm siêu thị tiện lợi tốt hơn, chỉ làm tăng chi phí; nếu là tiêu chí lợi ích thì mặt bằng 200 m² luôn hơn mặt bằng 70 m² vừa đủ nhu cầu.

## Phương án đã cân nhắc

| Phương án | Cách làm (1 câu) | Phạm vi ảnh hưởng | Rủi ro chính | Chọn? |
|-----------|------------------|--------------|--------------|-------|
| A | Giữ nguyên: giá thuê là tiêu chí chi phí, diện tích là tiêu chí lợi ích trong AHP–TOPSIS. | Không đổi; AHP 8×8 = 28 cặp | Trái với lập luận nhu cầu của giảng viên; diện tích thừa được thưởng điểm | ❌ |
| B | Tham số nhu cầu + phép so sánh để **lọc cứng** (đạt/loại), AHP–TOPSIS chỉ xếp hạng mặt bằng đạt trên 6 tiêu chí. | Thêm 1 REQ; AHP 6×6 = 15 cặp; thêm ca biên 0/1 mặt bằng đạt | Giảng viên không muốn lọc cứng; mặt bằng bị loại mất khỏi kết quả | ❌ |
| C | Mỗi thuộc tính có 1 tham số nhu cầu; phép so sánh hai ngôi **hai phía** cho ra **độ lệch** `d = |x − p| / p`; độ lệch vào TOPSIS như tiêu chí chi phí; AHP vẫn 8 tiêu chí. | Thêm 1 REQ (`REQ-NEED-01`) + hàm độ lệch + 2 ô nhập tham số; AHP giữ 28 cặp; không có ca biên "không còn mặt bằng" | Mặt bằng rẻ hơn mong muốn cũng bị tính là lệch; hai tham số cần người dùng nhập hợp lý | ✅ |
| D | Như C nhưng giá thuê dùng **một phía**: `d = max(0, x − p) / p` (chỉ phạt phần vượt). | Như C | Không còn đúng nghĩa "tham số nhu cầu hai phía" mà người dùng đã chọn | ❌ (giữ làm phương án dự phòng) |

## Quyết định

- **Độ lệch hai phía cho cả giá thuê và diện tích** — chọn **C**, vì giảng viên muốn tìm theo nhu cầu và không dùng lọc cứng; loại **A** (trái nhu cầu), **B** (lọc cứng), **D** (người dùng đã chọn hai phía cho cả hai).
  - Tham số: `P*` giá thuê mong muốn (triệu đồng/tháng), `A*` diện tích mong muốn (m²); đều phải > 0. Lưu ở `BO_UU_TIEN.gia_mong_muon`, `BO_UU_TIEN.dien_tich_mong_muon`.
  - Phép so sánh hai ngôi: `d(x, p) = |x − p| / p`. Độ lệch tương đối nên không có đơn vị, hai cột giá thuê và diện tích cùng thang để chuẩn hóa. Độ lệch là **cột tính toán** từ `MAT_BANG.gia_thue_tr`, `MAT_BANG.dien_tich_m2`, không lưu vào CSDL.
  - Hai phía: thấp hơn hay cao hơn `p` cùng một tỷ lệ cho cùng `d`.
  - `d` là tiêu chí chi phí (càng nhỏ càng tốt) trong AHP–TOPSIS cùng 6 tiêu chí còn lại: mật độ dân cư, lưu lượng người qua lại, số đối thủ trong 500 m, số tiện ích (khu dân cư, trường, văn phòng) trong 500 m (chiều lợi ích), chỗ để xe, tình trạng/pháp lý.
  - Không mặt bằng nào bị loại. Mặt bằng lệch nhiều chỉ bị trừ điểm và vẫn có thể xếp cao nếu mạnh ở tiêu chí khác (TOPSIS là phương pháp bù trừ).
  - Hệ quả cho plan:
    - `store-location-01` (phase `store-location`): data contract giữ giá thuê và diện tích gốc; độ lệch là cột tính toán, không nhập tay.
    - `decision-engine-01`: cài hàm độ lệch và TOPSIS, test ca biên.
    - `decision-engine-02`: ma trận AHP 8×8, RI = 1,41.
    - `decision-engine-03`: chốt tham số mặc định gần trung vị dataset.
    - `demo-app-01` và `demo-app-02`: form 2 tham số, hiển thị độ lệch từng mặt bằng.
    - `demo-app-03`: thêm kịch bản đổi tham số nhu cầu.
  - Đảo được không: **khó** sau khi `decision-engine-02` thu ma trận khảo sát (đổi số tiêu chí thì phải khảo sát lại); **dễ** nếu chỉ đổi công thức độ lệch (một dòng trong `decision-engine-01`).

## Hệ quả cần ghi trong báo cáo

- Với phép hai phía, mặt bằng **rẻ hơn** giá mong muốn cũng bị coi là lệch. Đây là hệ quả trực tiếp của lựa chọn, không phải lỗi; nếu người dùng chỉ muốn đặt trần giá thuê thì chuyển sang phương án D.
- Đổi tham số làm đổi cột độ lệch và cả phép chuẩn hóa, nên thứ hạng có thể đổi mạnh (đã kiểm: với bộ ví dụ 4 mặt bằng, đổi giá thuê mong muốn từ 22 lên 28 triệu đổi mặt bằng đứng đầu).
- Hai mặt bằng có cùng độ lệch giá thì không được thưởng thêm vì rẻ hơn; muốn giá thấp hơn thì hạ `P*`.

## Xử lý ca biên (bắt buộc trong plan)

| Tình huống | Hành vi |
|-----------|---------|
| Tham số `p` ≤ 0 hoặc không phải số | Chặn tính toán và báo lỗi cụ thể |
| Một cột có mọi giá trị bằng nhau (vd mọi độ lệch bằng 0) | Không chia cho 0 khi chuẩn hóa; cột không phân biệt được mặt bằng nào |
| D⁺ + D⁻ = 0 | Không chia cho 0; điểm gần lý tưởng được định nghĩa rõ ràng và có test |
| Chỉ có 1 mặt bằng | Trả về mặt bằng đó, không tính điểm TOPSIS |

## Không làm (Non-goals)

- Lọc cứng theo ngưỡng (phương án B): giảng viên đã loại.
- Khoảng nhu cầu `[min; max]` cho diện tích: người dùng chọn một tham số cho mỗi thuộc tính.
- Hàm độ lệch bất đối xứng (phạt thiếu nặng hơn thừa): chưa có yêu cầu.

## Câu hỏi còn mở

- Giá trị mặc định của `P*` và `A*` cho demo: chốt bằng `checkpoint:decision` trong `decision-engine-03`, lấy gần trung vị của dataset thật.
- Giảng viên có chấp nhận hai phía cho giá thuê không (mặt bằng rẻ hơn mong muốn bị trừ điểm)? Cần hỏi lại giảng viên; nếu không, đổi sang phương án D bằng một dòng công thức ở `decision-engine-01`.
- Chọn `A⁺`/`A⁻` cho hai cột độ lệch: min/max theo dữ liệu (chuẩn, dễ đối chiếu Excel) hay `A⁺ = 0` (biến thể): chốt bằng `checkpoint:decision` trong `decision-engine-01`. [Inference] Mặc định min/max theo dữ liệu.
