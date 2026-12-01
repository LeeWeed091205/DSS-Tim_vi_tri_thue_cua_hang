# State (Dashboard)

## Tiến độ theo phase

| Phase | Trạng thái | Next action tóm tắt | Blocker tóm tắt |
|-------|--------|------------|----------|
| `store-location` | `done` | — | `BLK-03 Docker (chạy được trên máy dev, chưa kiểm máy demo)` |
| `real-data` | `executing` | `/gs:execute .planning/phases/real-data/real-data-01-PLAN.md` (chạy cuối, sau demo-app) | `BLK-01 dữ liệu pilot` |

Trạng thái phase: `not_started` | `planning` | `reviewing` | `executing` | `verifying` | `done` | `blocked`

## Lịch sử phase (đã done)

| Phase | Ngày done | Verification | Thư mục |
|-------|-----------|--------------|---------|
| `store-location` | `2026-11-26` | `.planning/phases/store-location/store-location-VERIFICATION.md` (pass) | `.planning/phases/store-location/` |
| `decision-engine` | `2026-11-30` | `.planning/phases/decision-engine/decision-engine-VERIFICATION.md` (pass) | `.planning/phases/decision-engine/` |
| `demo-app` | `2026-12-01` | `.planning/phases/demo-app/demo-app-VERIFICATION.md` (pass; BLK-03 chạy thử offline thật trên máy demo còn mở) | `.planning/phases/demo-app/` |

## Changes (lane nhẹ)

| Change | Kind | Capability | Trạng thái | Ghi chú |
|--------|------|-----------|--------|-------|

Trạng thái change: `draft` | `confirmed` | `in_progress` | `done` | `failed` | `graduated`
