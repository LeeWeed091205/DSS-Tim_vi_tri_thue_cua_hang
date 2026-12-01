"""Chạy trọn luồng độ lệch -> AHP -> TOPSIS trên dữ liệu trong CSDL và in bảng thứ hạng.

    python -m src.run_ranking --ma-bo 1 [--p-star 25] [--a-star 80]

Chưa có bộ ưu tiên `--ma-bo` thì tạo một người dùng và bộ ưu tiên mẫu đánh dấu `SYNTHETIC:` (P*, A* tạm =
trung vị giá thuê và diện tích của dữ liệu hiện có) rồi mới chạy. Trọng số lấy từ ma trận AHP mặc định.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from src.ahp import ahp_weights, can_run_topsis
from src.criteria_query import load_decision_matrix
from src.data_loader import commit_if_needed, connect_from_env
from src.scoring import CRITERIA, KINDS
from src.topsis import topsis
from src.weights_store import save_weights

DEFAULT_MATRIX = Path("data/ahp/default_matrix.csv")


def ensure_priority_set(conn, ma_bo: int) -> bool:
    """Tạo người dùng + bộ ưu tiên mẫu `SYNTHETIC:` với id `ma_bo` nếu chưa có. Trả True nếu vừa tạo."""
    if conn.execute("SELECT 1 FROM bo_uu_tien WHERE ma_bo = %s", (ma_bo,)).fetchone():
        return False
    median = conn.execute("SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY gia_thue_tr), "
                          "percentile_cont(0.5) WITHIN GROUP (ORDER BY dien_tich_m2) FROM mat_bang").fetchone()
    if median[0] is None:
        raise ValueError("chưa có mặt bằng nào trong CSDL để đặt P*, A* tạm")
    with conn.transaction():
        ma_nd = conn.execute("INSERT INTO nguoi_dung (ho_ten) VALUES ('SYNTHETIC: người dùng mẫu') "
                             "RETURNING ma_nd").fetchone()[0]
        conn.execute(
            "INSERT INTO bo_uu_tien (ma_bo, ma_nd, ten_kich_ban, gia_mong_muon, dien_tich_mong_muon) "
            "OVERRIDING SYSTEM VALUE VALUES (%s, %s, 'SYNTHETIC: bộ ưu tiên mẫu (P*, A* = trung vị)', "
            "round(%s::numeric, 2), round(%s::numeric, 2))", (ma_bo, ma_nd, float(median[0]), float(median[1])))
        # id tự sinh không được trùng id vừa chèn tay
        seq = conn.execute("SELECT pg_get_serial_sequence('bo_uu_tien', 'ma_bo')").fetchone()[0]
        last = conn.execute(f"SELECT last_value FROM {seq}").fetchone()[0]
        conn.execute("SELECT setval(%s, %s)", (seq, max(last, ma_bo)))
    commit_if_needed(conn)
    return True


def weights_from_matrix(path=DEFAULT_MATRIX):
    """(trọng số theo C1..C8, kết quả AHP, ma trận) từ file CSV; CR > 0,10 thì ValueError."""
    matrix = np.loadtxt(path, delimiter=",")
    result = ahp_weights(matrix)
    ok, message = can_run_topsis(result.cr)
    if not ok:
        raise ValueError(message)
    return dict(zip(CRITERIA, result.weights.tolist())), result, matrix


def rank_with_weights(conn, ma_bo: int, p_star, a_star, weights):
    """(bảng xếp hạng, ma trận quyết định) với trọng số cho trước (dict C1..C8); bảng sắp theo hạng gồm tên, giá,
    diện tích, độ lệch C1/C2, điểm, hạng. Dùng chung cho CLI và giao diện để hai nơi cho cùng thứ hạng."""
    decision = load_decision_matrix(conn, ma_bo, p_star, a_star)
    ranked = topsis(decision[CRITERIA], [weights[c] for c in CRITERIA], [KINDS[c] for c in CRITERIA])
    table = decision[["ten_mat_bang", "gia_thue_tr", "dien_tich_m2", "C1", "C2"]].join(ranked[["score", "rank"]])
    table = table.rename(columns={"C1": "lech_gia", "C2": "lech_dt"})
    return table.sort_values("rank", kind="stable"), decision


def run_ranking(conn, ma_bo: int, p_star=None, a_star=None, matrix_path=DEFAULT_MATRIX, save: bool = True):
    """Bảng xếp hạng mọi mặt bằng, sắp theo hạng: tên, giá, diện tích, độ lệch C1/C2, điểm, hạng."""
    weights, ahp, matrix = weights_from_matrix(matrix_path)
    if save:
        save_weights(conn, ma_bo, weights, ahp.cr, matrix=matrix)
    table, _ = rank_with_weights(conn, ma_bo, p_star, a_star, weights)
    return table


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Xếp hạng mặt bằng bằng độ lệch + AHP + TOPSIS")
    parser.add_argument("--ma-bo", type=int, default=1, help="mã bộ ưu tiên (chưa có thì tạo bộ mẫu SYNTHETIC)")
    parser.add_argument("--p-star", type=float, help="ghi đè P* (triệu đồng/tháng)")
    parser.add_argument("--a-star", type=float, help="ghi đè A* (m²)")
    args = parser.parse_args(argv)
    conn = connect_from_env()
    try:
        if ensure_priority_set(conn, args.ma_bo):
            print(f"Đã tạo bộ ưu tiên mẫu SYNTHETIC với ma_bo = {args.ma_bo}")
        need = conn.execute("SELECT gia_mong_muon, dien_tich_mong_muon FROM bo_uu_tien WHERE ma_bo = %s",
                            (args.ma_bo,)).fetchone()
        p = args.p_star if args.p_star is not None else float(need[0])
        a = args.a_star if args.a_star is not None else float(need[1])
        print(f"ma_bo = {args.ma_bo}, P* = {p} triệu/tháng, A* = {a} m²")
        table = run_ranking(conn, args.ma_bo, args.p_star, args.a_star)
        with pd.option_context("display.width", 200, "display.max_columns", None):
            print(table.to_string(float_format=lambda v: f"{v:.4f}"))
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
