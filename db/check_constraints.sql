-- Kiểm các ràng buộc CHECK: mỗi lệnh dưới đây PHẢI báo lỗi "violates check constraint".
-- Chạy: docker compose exec -T db psql -U dss -d store_dss < db/check_constraints.sql
-- Mỗi thử nghiệm nằm trong giao dịch riêng và rollback, không để lại dữ liệu.

BEGIN;
INSERT INTO nguoi_dung (ho_ten) VALUES ('check');
INSERT INTO bo_uu_tien (ma_nd, ten_kich_ban, gia_mong_muon, dien_tich_mong_muon)
    VALUES (currval(pg_get_serial_sequence('nguoi_dung', 'ma_nd')), 'check', 0, 50);   -- lỗi: gia_mong_muon > 0
ROLLBACK;

BEGIN;
INSERT INTO nguoi_dung (ho_ten) VALUES ('check');
INSERT INTO bo_uu_tien (ma_nd, ten_kich_ban, gia_mong_muon, dien_tich_mong_muon)
    VALUES (currval(pg_get_serial_sequence('nguoi_dung', 'ma_nd')), 'check', 20, -5);  -- lỗi: dien_tich_mong_muon > 0
ROLLBACK;

BEGIN;
INSERT INTO khu_vuc (ten_phuong, quan_huyen, dan_so, dien_tich_km2) VALUES ('check', 'check', 1000, 1);
INSERT INTO mat_bang (ma_kv, dia_chi, gia_thue_tr, dien_tich_m2)
    VALUES (currval(pg_get_serial_sequence('khu_vuc', 'ma_kv')), 'check', 0, 50);       -- lỗi: gia_thue_tr > 0
ROLLBACK;

BEGIN;
INSERT INTO khu_vuc (ten_phuong, quan_huyen, dan_so, dien_tich_km2) VALUES ('check', 'check', 1000, 1);
INSERT INTO mat_bang (ma_kv, dia_chi, gia_thue_tr, dien_tich_m2)
    VALUES (currval(pg_get_serial_sequence('khu_vuc', 'ma_kv')), 'check', 20, 0);       -- lỗi: dien_tich_m2 > 0
ROLLBACK;

BEGIN;
INSERT INTO nguoi_dung (ho_ten) VALUES ('check');
INSERT INTO bo_uu_tien (ma_nd, ten_kich_ban, gia_mong_muon, dien_tich_mong_muon)
    VALUES (currval(pg_get_serial_sequence('nguoi_dung', 'ma_nd')), 'check', 20, 50);
INSERT INTO trong_so (ma_bo, ma_tc, trong_so_w)
    VALUES (currval(pg_get_serial_sequence('bo_uu_tien', 'ma_bo')), 1, 1.5);            -- lỗi: 0 < trong_so_w < 1
ROLLBACK;
