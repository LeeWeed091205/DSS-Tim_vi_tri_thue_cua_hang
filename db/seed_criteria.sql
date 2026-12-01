-- 8 tiêu chí C1..C8 (C1, C2, C5 chi phí; C3, C4, C6, C7, C8 lợi ích).
-- C1, C2 là độ lệch so với P*, A*: tính khi truy vấn, không có cột lưu.
INSERT INTO tieu_chi (ma_ky_hieu, ten_tc, nhom_bien, kieu_tc, don_vi) VALUES
    ('C1', 'Độ lệch giá thuê so với mong muốn',          'THAM_SO_SO_SANH', 'Chi_phi', '%'),
    ('C2', 'Độ lệch diện tích so với mong muốn',         'THAM_SO_SO_SANH', 'Chi_phi', '%'),
    ('C3', 'Mật độ dân số phường',                       'BIEN_MOI_TRUONG', 'Loi_ich', 'điểm 1-5 (người/km²)'),
    ('C4', 'Lưu lượng người qua lại',                    'BIEN_MOI_TRUONG', 'Loi_ich', 'điểm 1-5 (lượt/giờ)'),
    ('C5', 'Số đối thủ trong 500 m',                     'BIEN_MOI_TRUONG', 'Chi_phi', 'cửa hàng'),
    ('C6', 'Số tiện ích trong 500 m',                    'BIEN_MOI_TRUONG', 'Loi_ich', 'nơi'),
    ('C7', 'Chỗ để xe',                                  'BIEN_MOI_TRUONG', 'Loi_ich', 'điểm 1-5 (m²)'),
    ('C8', 'Tình trạng và pháp lý',                      'BIEN_MOI_TRUONG', 'Loi_ich', 'điểm 1-5');
