"""Bộ nạp CSV vào PostgreSQL có validate theo dòng.

CSV chỉ là định dạng nhập tạm; nguồn chính là PostgreSQL. Ba file trong một thư mục:
mat_bang.csv, mat_bang_doi_thu.csv, mat_bang_tien_ich.csv (khóa nối: dia_chi của mặt bằng).

Mỗi lỗi validate là dict {file, dong, truong, ly_do}; `dong` là số dòng trong file CSV
(dòng 1 là tiêu đề, dòng dữ liệu đầu tiên là 2). Chỉ nạp khi không có lỗi, trong một giao dịch.
`nguon_url` và `ngay_thu_thap` luôn bắt buộc ở đây (CSDL cho phép NULL, bộ nạp là chốt chặn).
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pandas as pd

MAT_BANG_FILE = "mat_bang.csv"
DOI_THU_FILE = "mat_bang_doi_thu.csv"
TIEN_ICH_FILE = "mat_bang_tien_ich.csv"

MAT_BANG_COLS = [
    "ten_mat_bang", "dia_chi", "ten_phuong", "quan_huyen", "dan_so", "dien_tich_km2",
    "vi_do", "kinh_do", "gia_thue_tr", "dien_tich_m2", "dien_tich_de_xe_m2",
    "luot_qua_lai_gio", "tinh_trang_nha", "thoi_han_hd_nam", "la_chinh_chu",
    "nguon_url", "ngay_thu_thap",
]
DOI_THU_COLS = ["dia_chi", "ten_chuoi", "loai_hinh", "vi_do", "kinh_do", "khoang_cach_m"]
TIEN_ICH_COLS = ["dia_chi", "ten_ti", "loai_ti", "quy_mo", "vi_do", "kinh_do", "khoang_cach_di_bo_m"]

TINH_TRANG_NHA = {"XUONG_CAP_NANG", "SUA_CHUA_LON", "SON_SUA_CO_BAN", "SAN_DUNG", "BAN_GIAO_NGAY"}
LOAI_TI = {"CHUNG_CU", "TRUONG_HOC", "VAN_PHONG", "KHU_DAN_CU"}
_TRUE = {"true", "1", "yes", "co", "có"}
_FALSE = {"false", "0", "no", "khong", "không"}


class LoaderError(Exception):
    """Dữ liệu không qua validate hoặc không nạp được; `errors` là danh sách dict."""

    def __init__(self, errors: list[dict]):
        self.errors = errors
        super().__init__(format_errors(errors))


def format_errors(errors: list[dict]) -> str:
    return "\n".join(
        f"{e['file']} dòng {e['dong']}, trường {e['truong']}: {e['ly_do']}" for e in errors
    )


# ---------------------------------------------------------------- validate (hàm thuần)

def _blank(v) -> bool:
    return v is None or (not isinstance(v, str) and pd.isna(v)) or str(v).strip() == ""


def _dec(v) -> Decimal | None:
    try:
        d = Decimal(str(v).strip())
    except (InvalidOperation, ValueError):
        return None
    return d if d.is_finite() else None


def _err(file, idx, truong, ly_do) -> dict:
    return {"file": file, "dong": int(idx) + 2, "truong": truong, "ly_do": ly_do}


def _check_columns(df: pd.DataFrame, file: str, required: list[str]) -> list[dict]:
    return [
        {"file": file, "dong": 1, "truong": c, "ly_do": "thiếu cột trong dòng tiêu đề"}
        for c in required if c not in df.columns
    ]


def _need(df, file, col, errors):
    for i, v in df[col].items():
        if _blank(v):
            errors.append(_err(file, i, col, "thiếu giá trị bắt buộc"))


def _number(df, file, col, errors, *, minimum=None, strict=False, integer=False, required=False):
    """Kiểm số: sai kiểu, nhỏ hơn (hoặc bằng nếu strict) minimum, không nguyên nếu integer."""
    if col not in df.columns:
        return
    for i, v in df[col].items():
        if _blank(v):
            if required:
                errors.append(_err(file, i, col, "thiếu giá trị bắt buộc"))
            continue
        d = _dec(v)
        if d is None:
            errors.append(_err(file, i, col, f"không phải số: {v!r}"))
        elif integer and d != d.to_integral_value():
            errors.append(_err(file, i, col, f"phải là số nguyên: {v!r}"))
        elif minimum is not None and (d <= minimum if strict else d < minimum):
            op = "> " if strict else ">= "
            errors.append(_err(file, i, col, f"phải {op}{minimum}, nhận {v}"))


def _enum(df, file, col, allowed, errors, *, required=False):
    if col not in df.columns:
        return
    for i, v in df[col].items():
        if _blank(v):
            if required:
                errors.append(_err(file, i, col, "thiếu giá trị bắt buộc"))
        elif str(v).strip() not in allowed:
            errors.append(_err(file, i, col, f"giá trị không hợp lệ {v!r}, cho phép {sorted(allowed)}"))


def validate_mat_bang(df: pd.DataFrame, file: str = MAT_BANG_FILE) -> list[dict]:
    errors = _check_columns(df, file, ["dia_chi", "ten_phuong", "quan_huyen", "gia_thue_tr",
                                       "dien_tich_m2", "luot_qua_lai_gio", "nguon_url", "ngay_thu_thap"])
    if errors:
        return errors
    for col in ("dia_chi", "ten_phuong", "quan_huyen", "nguon_url", "ngay_thu_thap"):
        _need(df, file, col, errors)
    _number(df, file, "gia_thue_tr", errors, minimum=0, strict=True, required=True)
    _number(df, file, "dien_tich_m2", errors, minimum=0, strict=True, required=True)
    _number(df, file, "dien_tich_de_xe_m2", errors, minimum=0)
    _number(df, file, "luot_qua_lai_gio", errors, minimum=0, integer=True, required=True)
    _number(df, file, "thoi_han_hd_nam", errors, minimum=0)
    _number(df, file, "dan_so", errors, minimum=0, strict=True, integer=True)
    _number(df, file, "dien_tich_km2", errors, minimum=0, strict=True)
    _number(df, file, "vi_do", errors)
    _number(df, file, "kinh_do", errors)
    _enum(df, file, "tinh_trang_nha", TINH_TRANG_NHA, errors)
    if "la_chinh_chu" in df.columns:
        for i, v in df["la_chinh_chu"].items():
            if not _blank(v) and str(v).strip().lower() not in _TRUE | _FALSE:
                errors.append(_err(file, i, "la_chinh_chu", f"không phải true/false: {v!r}"))
    for i, v in df["ngay_thu_thap"].items():
        if _blank(v):
            continue
        try:
            datetime.strptime(str(v).strip(), "%Y-%m-%d")
        except ValueError:
            errors.append(_err(file, i, "ngay_thu_thap", f"không đúng YYYY-MM-DD: {v!r}"))
    seen: dict[str, int] = {}
    for i, v in df["dia_chi"].items():
        if _blank(v):
            continue
        key = str(v).strip()
        if key in seen:
            errors.append(_err(file, i, "dia_chi", f"trùng với dòng {seen[key] + 2}"))
        seen[key] = i
    return errors


def _validate_link(df, file, mat_bang_df, errors):
    """dia_chi phải có trong mat_bang.csv (nếu truyền vào)."""
    if mat_bang_df is None or "dia_chi" not in mat_bang_df.columns:
        return
    known = {str(v).strip() for v in mat_bang_df["dia_chi"] if not _blank(v)}
    for i, v in df["dia_chi"].items():
        if not _blank(v) and str(v).strip() not in known:
            errors.append(_err(file, i, "dia_chi", f"không có trong {MAT_BANG_FILE}: {v!r}"))


def _validate_dup(df, file, key_cols, errors):
    seen: dict[tuple, int] = {}
    for i, row in df.iterrows():
        key = tuple("" if _blank(row[c]) else str(row[c]).strip() for c in key_cols)
        if key in seen:
            errors.append(_err(file, i, key_cols[0], f"trùng với dòng {seen[key] + 2}"))
        seen[key] = i


def validate_doi_thu(df: pd.DataFrame, mat_bang_df: pd.DataFrame | None = None,
                     file: str = DOI_THU_FILE) -> list[dict]:
    errors = _check_columns(df, file, ["dia_chi", "ten_chuoi", "khoang_cach_m"])
    if errors:
        return errors
    for col in ("dia_chi", "ten_chuoi"):
        _need(df, file, col, errors)
    _number(df, file, "khoang_cach_m", errors, minimum=0, required=True)
    _number(df, file, "vi_do", errors)
    _number(df, file, "kinh_do", errors)
    _validate_link(df, file, mat_bang_df, errors)
    _validate_dup(df, file, [c for c in ("dia_chi", "ten_chuoi", "vi_do", "kinh_do") if c in df.columns], errors)
    return errors


def validate_tien_ich(df: pd.DataFrame, mat_bang_df: pd.DataFrame | None = None,
                      file: str = TIEN_ICH_FILE) -> list[dict]:
    errors = _check_columns(df, file, ["dia_chi", "ten_ti", "loai_ti", "khoang_cach_di_bo_m"])
    if errors:
        return errors
    for col in ("dia_chi", "ten_ti"):
        _need(df, file, col, errors)
    _enum(df, file, "loai_ti", LOAI_TI, errors, required=True)
    _number(df, file, "khoang_cach_di_bo_m", errors, minimum=0, required=True)
    _number(df, file, "vi_do", errors)
    _number(df, file, "kinh_do", errors)
    _validate_link(df, file, mat_bang_df, errors)
    _validate_dup(df, file, [c for c in ("dia_chi", "ten_ti", "vi_do", "kinh_do") if c in df.columns], errors)
    return errors


def validate_all(mat_bang: pd.DataFrame, doi_thu: pd.DataFrame, tien_ich: pd.DataFrame) -> list[dict]:
    return (validate_mat_bang(mat_bang)
            + validate_doi_thu(doi_thu, mat_bang)
            + validate_tien_ich(tien_ich, mat_bang))


# ---------------------------------------------------------------- đọc file và nạp CSDL

def read_csv(path: Path) -> pd.DataFrame:
    """Đọc CSV giữ nguyên chuỗi gốc (không tự đổi kiểu, ô trống là chuỗi rỗng)."""
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def _val(v):
    return None if _blank(v) else str(v).strip()


def _num(v):
    return None if _blank(v) else Decimal(str(v).strip())


def _bool(v):
    return None if _blank(v) else str(v).strip().lower() in _TRUE


def commit_if_needed(conn) -> None:
    """Nếu người gọi đã mở giao dịch ngầm (vd vừa SELECT), `conn.transaction()` chỉ là savepoint:
    commit tường minh để dữ liệu không bị mất khi đóng kết nối."""
    if not conn.autocommit:
        conn.commit()


def load_frames(conn, mat_bang: pd.DataFrame, doi_thu: pd.DataFrame, tien_ich: pd.DataFrame) -> dict:
    """Validate rồi nạp ba bảng dữ liệu vào PostgreSQL trong một giao dịch. Trả số dòng đã nạp."""
    errors = validate_all(mat_bang, doi_thu, tien_ich)
    if errors:
        raise LoaderError(errors)
    counts = {"mat_bang": 0, "doi_thu": 0, "tien_ich": 0}
    if mat_bang.empty:
        return counts
    with conn.transaction():
        with conn.cursor() as cur:
            kv_cache: dict[tuple, int] = {}
            mb_ids: dict[str, int] = {}
            for i, r in mat_bang.iterrows():
                kv_key = (str(r["ten_phuong"]).strip(), str(r["quan_huyen"]).strip())
                if kv_key not in kv_cache:
                    cur.execute("select ma_kv from khu_vuc where ten_phuong=%s and quan_huyen=%s", kv_key)
                    row = cur.fetchone()
                    if row is None:
                        if _blank(r.get("dan_so")) or _blank(r.get("dien_tich_km2")):
                            raise LoaderError([_err(MAT_BANG_FILE, i, "dan_so",
                                                    f"khu vực {kv_key} chưa có trong CSDL: cần dan_so và dien_tich_km2")])
                        cur.execute(
                            "insert into khu_vuc (ten_phuong, quan_huyen, dan_so, dien_tich_km2) "
                            "values (%s,%s,%s,%s) returning ma_kv",
                            (*kv_key, _num(r["dan_so"]), _num(r["dien_tich_km2"])))
                        row = cur.fetchone()
                    kv_cache[kv_key] = row[0]
                cur.execute(
                    "insert into mat_bang (ma_kv, ten_mat_bang, dia_chi, vi_do, kinh_do, gia_thue_tr, dien_tich_m2, "
                    "dien_tich_de_xe_m2, luot_qua_lai_gio, tinh_trang_nha, thoi_han_hd_nam, la_chinh_chu, "
                    "nguon_url, ngay_thu_thap) values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) returning ma_mb",
                    (kv_cache[kv_key], _val(r.get("ten_mat_bang")),
                     str(r["dia_chi"]).strip(), _num(r.get("vi_do")), _num(r.get("kinh_do")),
                     _num(r["gia_thue_tr"]), _num(r["dien_tich_m2"]), _num(r.get("dien_tich_de_xe_m2")),
                     _num(r.get("luot_qua_lai_gio")), _val(r.get("tinh_trang_nha")),
                     _num(r.get("thoi_han_hd_nam")), _bool(r.get("la_chinh_chu")),
                     str(r["nguon_url"]).strip(), str(r["ngay_thu_thap"]).strip()))
                mb_ids[str(r["dia_chi"]).strip()] = cur.fetchone()[0]
                counts["mat_bang"] += 1
            for _, r in doi_thu.iterrows():
                key = (str(r["ten_chuoi"]).strip(), _val(r.get("loai_hinh")), _num(r.get("vi_do")), _num(r.get("kinh_do")))
                cur.execute(
                    "select ma_dt from doi_thu where ten_chuoi=%s and loai_hinh is not distinct from %s "
                    "and vi_do is not distinct from %s and kinh_do is not distinct from %s", key)
                row = cur.fetchone()
                if row is None:
                    cur.execute("insert into doi_thu (ten_chuoi, loai_hinh, vi_do, kinh_do) values (%s,%s,%s,%s) "
                                "returning ma_dt", key)
                    row = cur.fetchone()
                    counts["doi_thu"] += 1
                cur.execute("insert into mat_bang_doi_thu (ma_mb, ma_dt, khoang_cach_m) values (%s,%s,%s)",
                            (mb_ids[str(r["dia_chi"]).strip()], row[0], _num(r["khoang_cach_m"])))
            for _, r in tien_ich.iterrows():
                key = (str(r["ten_ti"]).strip(), str(r["loai_ti"]).strip(), _val(r.get("quy_mo")),
                       _num(r.get("vi_do")), _num(r.get("kinh_do")))
                cur.execute(
                    "select ma_ti from tien_ich where ten_ti=%s and loai_ti=%s and quy_mo is not distinct from %s "
                    "and vi_do is not distinct from %s and kinh_do is not distinct from %s", key)
                row = cur.fetchone()
                if row is None:
                    cur.execute("insert into tien_ich (ten_ti, loai_ti, quy_mo, vi_do, kinh_do) "
                                "values (%s,%s,%s,%s,%s) returning ma_ti", key)
                    row = cur.fetchone()
                    counts["tien_ich"] += 1
                cur.execute("insert into mat_bang_tien_ich (ma_mb, ma_ti, khoang_cach_di_bo_m) values (%s,%s,%s)",
                            (mb_ids[str(r["dia_chi"]).strip()], row[0], _num(r["khoang_cach_di_bo_m"])))
    commit_if_needed(conn)
    return counts


def load_directory(directory, conn) -> dict:
    """Đọc 3 file CSV trong `directory` và nạp vào PostgreSQL (chỉ khi không có lỗi)."""
    directory = Path(directory)
    frames = []
    missing = []
    for name, cols in ((MAT_BANG_FILE, MAT_BANG_COLS), (DOI_THU_FILE, DOI_THU_COLS), (TIEN_ICH_FILE, TIEN_ICH_COLS)):
        path = directory / name
        if not path.exists():
            missing.append({"file": name, "dong": 0, "truong": "-", "ly_do": f"không tìm thấy file trong {directory}"})
            frames.append(pd.DataFrame(columns=cols))
        else:
            frames.append(read_csv(path))
    if missing:
        raise LoaderError(missing)
    return load_frames(conn, *frames)


# ---------------------------------------------------------------- kết nối và CLI

def _read_env_file(path: Path) -> dict:
    values = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                values[k.strip()] = v.strip()
    return values


def connect_from_env():
    """Kết nối PostgreSQL từ biến môi trường hoặc file .env (POSTGRES_PASSWORD, POSTGRES_PORT)."""
    import psycopg

    env = {**_read_env_file(Path(".env")), **os.environ}
    if not env.get("POSTGRES_PASSWORD"):
        raise RuntimeError("Thiếu POSTGRES_PASSWORD: tạo file .env từ .env.example hoặc đặt biến môi trường")
    return psycopg.connect(
        host=env.get("POSTGRES_HOST", "localhost"),
        port=int(env.get("POSTGRES_PORT", "5432")),
        dbname=env.get("POSTGRES_DB", "store_dss"),
        user=env.get("POSTGRES_USER", "dss"),
        password=env["POSTGRES_PASSWORD"],
        connect_timeout=5,
    )


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):  # console Windows mặc định cp1252 không in được tiếng Việt
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Nạp 3 file CSV mặt bằng vào PostgreSQL (có validate)")
    parser.add_argument("--dir", default="data/collected", help="thư mục chứa 3 file CSV")
    args = parser.parse_args(argv)
    try:
        with connect_from_env() as conn:
            counts = load_directory(args.dir, conn)
    except LoaderError as e:
        print("Dữ liệu không hợp lệ, chưa nạp gì:", file=sys.stderr)
        print(format_errors(e.errors), file=sys.stderr)
        return 1
    except Exception as e:  # lỗi kết nối: không in mật khẩu
        print(f"Không nạp được: {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    if counts["mat_bang"] == 0:
        print("Không có dòng dữ liệu nào để nạp (file chỉ có tiêu đề).")
    else:
        print(f"Đã nạp {counts['mat_bang']} mặt bằng, {counts['doi_thu']} đối thủ mới, {counts['tien_ich']} tiện ích mới.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
