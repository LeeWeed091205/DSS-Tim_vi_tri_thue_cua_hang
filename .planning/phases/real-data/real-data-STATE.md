# State — Phase `real-data`

## Hiện tại (Current)

| Field | Giá trị |
|-------|-------|
| **Trạng thái phase** | `executing` |
| **Bước tiếp theo** | `/gs:execute .planning/phases/real-data/real-data-01-PLAN.md` (sau khi store-location-02 xong; chạy cuối cùng, sau demo-app) |
| **Cập nhật lần cuối** | `2026-11-26` |

## Trạng thái plan

| Plan ID | File | Wave | Autonomous | Trạng thái | SUMMARY |
|---------|------|------|------------|--------|---------|
| `real-data-01` | `.planning/phases/real-data/real-data-01-PLAN.md` | 1 | false | `reviewed` | — |
| `real-data-02` | `.planning/phases/real-data/real-data-02-PLAN.md` | 2 | false | `reviewed` | — |
| `real-data-03` | `.planning/phases/real-data/real-data-03-PLAN.md` | 3 | false | `reviewed` | — |

## Bao phủ requirement (Requirement coverage)

| Requirement | Plan sở hữu | Trạng thái |
|-------------|-----------------|--------|
| `REQ-DATA-02` | `real-data-01`, `real-data-02` | `planned` |
| `REQ-REAL-01` | `real-data-03` | `planned` |

## Nhật ký quyết định (Decisions log)

| Ngày | Plan | Quyết định | Lựa chọn | Ghi chú |
|------|------|----------|--------|-------|
| `2026-11-25` | — | Tách phase từ `store-location` | `real-data`, thứ tự 4, phụ thuộc `demo-app` | User chọn "Phase mới real-data (Recommended)" sau khi nói: "dữ liệu thật chỉ được nạp vào lúc cuối cùng, code logic và giao diện sẽ được chạy trước với dữ liệu giả lập trên các bảng" |
| `2026-11-25` | — | Chuyển plan | `store-location-03` thành `real-data-01`, `store-location-04` thành `real-data-02`, thêm `real-data-03` | REQ-REAL-01 và REQ-DATA-02 do mình đề xuất khi tách; cần user xem lại tên và nội dung |

## Blocker & setup cần user

| ID | Loại | Mô tả | Đang chờ gì | Tín hiệu để gỡ chặn |
|----|------|-------------|------------|----------------|
| `BLK-01` | `data-source` | `2026-12-01: phạm vi tạm chốt Cầu Giấy; nhóm đưa file Drive du_lieu_mat_bang_sieu_thi_mini_ha_noi.csv (80 bản ghi, 8 thuộc Cầu Giấy: MB04, 05, 31, 32, 33, 34, 35, 78), user tạm chấp nhận 8 bản ghi (ít hơn mức 10–20). PENDING: file chỉ có số đếm so_doi_thu_500m, so_poi_500m, thiếu chi tiết đối thủ/tiện ích (cách A thêm cột đếm vào mat_bang, đổi ERD; hoặc cách C thu thập 29 hàng đối thủ + 155 hàng tiện ích). Không nạp khi để trống hai bảng này vì C5, C6 sẽ thành 0 cho mọi mặt bằng. Còn: MB05 (Dịch Vọng) có dân số/diện tích phường trùng Quan Hoa, nguon_url là trang danh mục chung, C8 đơn giản hóa theo thời hạn hợp đồng (tinh_trang_nha, la_chinh_chu để trống), A* mặc định 120 lệch dữ liệu 68–85 m² (chốt ở real-data-03).` | `Nhóm chọn cách A hoặc C cho đối thủ/tiện ích; plan_fix real-data-01/02 nếu đổi ERD` | `Quyết định A/C được ghi vào Decisions log; đối chiếu lại MB05` |

## Verification (Kiểm chứng)

| must_haves pass? | Verify lần cuối | Gap / fix plan |
|------------------|-------------|------------------|
| — | — | — |

## Context cho lượt agent tiếp theo

```text
Active: real-data
Read: .planning/PROJECT.md, .planning/phases/real-data/real-data-REQUIREMENTS.md, real-data-SPEC.md, real-data-STATE.md này; đọc thêm store-location-DESIGN.md (ERD, SYNTHETIC) và docs/data-dictionary.md
Do: Chạy /gs:review-plan trên real-data-01-PLAN.md (rồi 02, 03). Phase này chỉ execute sau khi demo-app xong (dữ liệu thật nạp lúc cuối cùng, theo quyết định của user).
Avoid: Không trộn dữ liệu giả lập vào dữ liệu thật hay báo cáo kết quả; không trộn khu vực chỉ để đủ số lượng; không sửa schema hay thuật toán trong phase này (sửa qua plan mới ở phase gốc nếu phát hiện lỗi).
```
