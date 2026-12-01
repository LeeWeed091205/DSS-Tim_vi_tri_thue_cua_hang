"""Unit test validate dữ liệu CSV (không cần CSDL)."""
from pathlib import Path

import pandas as pd
import pytest

from src.data_loader import (
    DOI_THU_COLS, MAT_BANG_COLS, TIEN_ICH_COLS, LoaderError, load_frames, read_csv,
    validate_all, validate_doi_thu, validate_mat_bang, validate_tien_ich,
)


def mat_bang_row(**over):
    row = {c: "" for c in MAT_BANG_COLS}
    row.update(ten_mat_bang="A", dia_chi="1 Phố X", ten_phuong="P1", quan_huyen="Q1", dan_so="30000",
               dien_tich_km2="1.2", gia_thue_tr="25.5", dien_tich_m2="60", luot_qua_lai_gio="1500",
               nguon_url="https://example.test/a",
               ngay_thu_thap="2026-11-26")
    row.update(over)
    return row


def df(*rows, cols=MAT_BANG_COLS):
    return pd.DataFrame(list(rows), columns=cols, dtype=str)


def find(errors, truong, dong=None):
    return [e for e in errors if e["truong"] == truong and (dong is None or e["dong"] == dong)]


def test_valid_row_has_no_errors():
    assert validate_mat_bang(df(mat_bang_row())) == []


def test_missing_traffic_is_required():
    errors = validate_mat_bang(df(mat_bang_row(luot_qua_lai_gio="")))
    assert find(errors, "luot_qua_lai_gio", dong=2)


def test_empty_file_is_valid():
    assert validate_mat_bang(df()) == []
    assert validate_all(df(), df(cols=DOI_THU_COLS), df(cols=TIEN_ICH_COLS)) == []


def test_rent_zero_reports_file_line_and_field():
    errors = validate_mat_bang(df(mat_bang_row(), mat_bang_row(dia_chi="2 Phố Y", gia_thue_tr="0")))
    e = find(errors, "gia_thue_tr")
    assert len(e) == 1
    assert e[0]["file"] == "mat_bang.csv" and e[0]["dong"] == 3


def test_negative_area_reports_error():
    errors = validate_mat_bang(df(mat_bang_row(dien_tich_m2="-5")))
    assert find(errors, "dien_tich_m2", dong=2)


def test_missing_source_reports_error():
    errors = validate_mat_bang(df(mat_bang_row(nguon_url="")))
    assert find(errors, "nguon_url", dong=2)


def test_missing_date_and_bad_date_format():
    assert find(validate_mat_bang(df(mat_bang_row(ngay_thu_thap=""))), "ngay_thu_thap", dong=2)
    assert find(validate_mat_bang(df(mat_bang_row(ngay_thu_thap="26/11/2026"))), "ngay_thu_thap", dong=2)
    assert find(validate_mat_bang(df(mat_bang_row(ngay_thu_thap="2026-13-40"))), "ngay_thu_thap", dong=2)


def test_non_numeric_and_invalid_enum():
    errors = validate_mat_bang(df(mat_bang_row(gia_thue_tr="abc", tinh_trang_nha="TOT")))
    assert find(errors, "gia_thue_tr", dong=2)
    assert find(errors, "tinh_trang_nha", dong=2)


def test_nan_and_infinite_are_rejected():
    assert find(validate_mat_bang(df(mat_bang_row(gia_thue_tr="nan"))), "gia_thue_tr")
    assert find(validate_mat_bang(df(mat_bang_row(dien_tich_m2="inf"))), "dien_tich_m2")


def test_missing_required_column():
    frame = df(mat_bang_row()).drop(columns=["nguon_url"])
    errors = validate_mat_bang(frame)
    assert errors and errors[0]["truong"] == "nguon_url" and errors[0]["dong"] == 1


def test_duplicate_address_is_reported():
    errors = validate_mat_bang(df(mat_bang_row(), mat_bang_row()))
    assert find(errors, "dia_chi", dong=3)


def test_doi_thu_negative_distance_and_unknown_address():
    mb = df(mat_bang_row())
    rows = df({"dia_chi": "1 Phố X", "ten_chuoi": "C", "loai_hinh": "", "vi_do": "", "kinh_do": "", "khoang_cach_m": "-1"},
              {"dia_chi": "Không tồn tại", "ten_chuoi": "D", "loai_hinh": "", "vi_do": "", "kinh_do": "", "khoang_cach_m": "100"},
              cols=DOI_THU_COLS)
    errors = validate_doi_thu(rows, mb)
    assert find(errors, "khoang_cach_m", dong=2)
    assert find(errors, "dia_chi", dong=3)
    assert errors[0]["file"] == "mat_bang_doi_thu.csv"


def test_tien_ich_invalid_enum_and_missing_distance():
    mb = df(mat_bang_row())
    rows = df({"dia_chi": "1 Phố X", "ten_ti": "T", "loai_ti": "SIEU_THI", "quy_mo": "", "vi_do": "", "kinh_do": "",
               "khoang_cach_di_bo_m": ""}, cols=TIEN_ICH_COLS)
    errors = validate_tien_ich(rows, mb)
    assert find(errors, "loai_ti", dong=2)
    assert find(errors, "khoang_cach_di_bo_m", dong=2)


def test_load_frames_rejects_invalid_data_before_touching_db():
    class Boom:
        def transaction(self):
            raise AssertionError("không được mở giao dịch khi dữ liệu lỗi")

    with pytest.raises(LoaderError) as exc:
        load_frames(Boom(), df(mat_bang_row(gia_thue_tr="0")), df(cols=DOI_THU_COLS), df(cols=TIEN_ICH_COLS))
    assert exc.value.errors[0]["truong"] == "gia_thue_tr"


def test_load_frames_empty_does_nothing():
    class Boom:
        def transaction(self):
            raise AssertionError("không được mở giao dịch khi không có dữ liệu")

    counts = load_frames(Boom(), df(), df(cols=DOI_THU_COLS), df(cols=TIEN_ICH_COLS))
    assert counts == {"mat_bang": 0, "doi_thu": 0, "tien_ich": 0}


def test_template_csv_files_are_header_only_and_valid():
    for name, cols in (("mat_bang.csv", MAT_BANG_COLS), ("mat_bang_doi_thu.csv", DOI_THU_COLS),
                       ("mat_bang_tien_ich.csv", TIEN_ICH_COLS)):
        frame = read_csv(Path("data/collected") / name)
        assert list(frame.columns) == cols
        assert frame.empty
