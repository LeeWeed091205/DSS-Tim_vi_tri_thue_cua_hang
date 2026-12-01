-- Schema PostgreSQL cho DSS chọn địa điểm cửa hàng (ERD 10 bảng + so_sanh_cap).
-- Quyết định xem .planning/phases/store-location/store-location-STATE.md (Q1–Q8, 2026-11-26).
-- Độ lệch giá thuê / diện tích KHÔNG có cột lưu: tính khi truy vấn (decision-engine).

CREATE TYPE nhom_bien_enum AS ENUM ('THAM_SO_SO_SANH', 'BIEN_MOI_TRUONG');
CREATE TYPE kieu_tc_enum AS ENUM ('Loi_ich', 'Chi_phi');
CREATE TYPE tinh_trang_nha_enum AS ENUM (
    'XUONG_CAP_NANG', 'SUA_CHUA_LON', 'SON_SUA_CO_BAN', 'SAN_DUNG', 'BAN_GIAO_NGAY'
);
CREATE TYPE loai_ti_enum AS ENUM ('CHUNG_CU', 'TRUONG_HOC', 'VAN_PHONG', 'KHU_DAN_CU');

CREATE TABLE nguoi_dung (
    ma_nd   INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ho_ten  VARCHAR(100) NOT NULL
);

CREATE TABLE bo_uu_tien (
    ma_bo               INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ma_nd               INTEGER NOT NULL REFERENCES nguoi_dung (ma_nd),
    ten_kich_ban        VARCHAR(150) NOT NULL,
    gia_mong_muon       NUMERIC(10, 2) NOT NULL CHECK (gia_mong_muon > 0),       -- P*, triệu đồng/tháng
    dien_tich_mong_muon NUMERIC(10, 2) NOT NULL CHECK (dien_tich_mong_muon > 0), -- A*, m²
    ty_so_cr            NUMERIC(8, 6),                                           -- Q2: NULL đến khi tính AHP
    ngay_tao            TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE tieu_chi (
    ma_tc       INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ma_ky_hieu  VARCHAR(10) NOT NULL UNIQUE,   -- C1..C8
    ten_tc      VARCHAR(150) NOT NULL,
    nhom_bien   nhom_bien_enum NOT NULL,
    kieu_tc     kieu_tc_enum NOT NULL,
    don_vi      VARCHAR(50)
);

CREATE TABLE trong_so (
    ma_bo       INTEGER NOT NULL REFERENCES bo_uu_tien (ma_bo) ON DELETE CASCADE,
    ma_tc       INTEGER NOT NULL REFERENCES tieu_chi (ma_tc),
    trong_so_w  NUMERIC(10, 8) NOT NULL CHECK (trong_so_w > 0 AND trong_so_w < 1),
    PRIMARY KEY (ma_bo, ma_tc)
);

-- Q5: ma trận so sánh cặp AHP (bảng thứ 11, ngoài ERD 10 bảng). Chỉ lưu nửa trên đường chéo (i < j).
CREATE TABLE so_sanh_cap (
    ma_bo          INTEGER NOT NULL REFERENCES bo_uu_tien (ma_bo) ON DELETE CASCADE,
    ma_tc_i        INTEGER NOT NULL REFERENCES tieu_chi (ma_tc),
    ma_tc_j        INTEGER NOT NULL REFERENCES tieu_chi (ma_tc),
    gia_tri_saaty  NUMERIC(10, 6) NOT NULL CHECK (gia_tri_saaty > 0),  -- a_ij, thang Saaty 1/9..9
    PRIMARY KEY (ma_bo, ma_tc_i, ma_tc_j),
    CHECK (ma_tc_i < ma_tc_j)
);

CREATE TABLE khu_vuc (
    ma_kv          INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ten_phuong     VARCHAR(100) NOT NULL,
    quan_huyen     VARCHAR(100) NOT NULL,
    dan_so         INTEGER NOT NULL CHECK (dan_so > 0),
    dien_tich_km2  NUMERIC(10, 4) NOT NULL CHECK (dien_tich_km2 > 0)
);

CREATE TABLE mat_bang (
    ma_mb               INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ma_kv               INTEGER NOT NULL REFERENCES khu_vuc (ma_kv),
    ten_mat_bang        VARCHAR(150),                                        -- Q4: tên dễ đọc
    dia_chi             VARCHAR(255) NOT NULL,
    vi_do               NUMERIC(9, 6),
    kinh_do             NUMERIC(9, 6),
    gia_thue_tr         NUMERIC(10, 2) NOT NULL CHECK (gia_thue_tr > 0),     -- triệu đồng/tháng, giá gốc
    dien_tich_m2        NUMERIC(10, 2) NOT NULL CHECK (dien_tich_m2 > 0),    -- m², giá trị gốc
    dien_tich_de_xe_m2  NUMERIC(10, 2) CHECK (dien_tich_de_xe_m2 >= 0),
    luot_qua_lai_gio    INTEGER NOT NULL CHECK (luot_qua_lai_gio >= 0),      -- C4: bắt buộc, lượt/giờ
    tinh_trang_nha      tinh_trang_nha_enum,
    thoi_han_hd_nam     NUMERIC(4, 1) CHECK (thoi_han_hd_nam >= 0),
    la_chinh_chu        BOOLEAN,
    nguon_url           TEXT,                                                -- Q1: NULL được; bộ nạp bắt buộc
    ngay_thu_thap       DATE                                                 -- Q1: NULL được; bộ nạp bắt buộc
);

CREATE TABLE doi_thu (
    ma_dt     INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ten_chuoi  VARCHAR(150) NOT NULL,
    loai_hinh  VARCHAR(50),                 -- kiểu chưa có trong báo cáo, tạm VARCHAR
    vi_do     NUMERIC(9, 6),
    kinh_do   NUMERIC(9, 6)
);

CREATE TABLE mat_bang_doi_thu (
    ma_mb           INTEGER NOT NULL REFERENCES mat_bang (ma_mb) ON DELETE CASCADE,
    ma_dt           INTEGER NOT NULL REFERENCES doi_thu (ma_dt),
    khoang_cach_m   NUMERIC(8, 1) NOT NULL CHECK (khoang_cach_m >= 0),
    PRIMARY KEY (ma_mb, ma_dt)
);

CREATE TABLE tien_ich (
    ma_ti     INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ten_ti    VARCHAR(150) NOT NULL,
    loai_ti   loai_ti_enum NOT NULL,
    quy_mo    VARCHAR(50),                  -- kiểu chưa có trong báo cáo, tạm VARCHAR
    vi_do     NUMERIC(9, 6),
    kinh_do   NUMERIC(9, 6)
);

CREATE TABLE mat_bang_tien_ich (
    ma_mb                 INTEGER NOT NULL REFERENCES mat_bang (ma_mb) ON DELETE CASCADE,
    ma_ti                 INTEGER NOT NULL REFERENCES tien_ich (ma_ti),
    khoang_cach_di_bo_m   NUMERIC(8, 1) NOT NULL CHECK (khoang_cach_di_bo_m >= 0),
    PRIMARY KEY (ma_mb, ma_ti)
);
