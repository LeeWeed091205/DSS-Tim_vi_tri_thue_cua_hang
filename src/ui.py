"""Thành phần giao diện Streamlit dùng chung cho các trang trong views/.

Dữ liệu mặt bằng dùng chung cho mọi bộ; nhu cầu P*, A* và ma trận AHP thuộc từng bộ ưu tiên.
"""
from __future__ import annotations

import html
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import psycopg
import streamlit as st

from src.ahp import ahp_weights, can_run_topsis
from src.ahp_input import explain_inconsistency, matrix_from_table
from src.bo_store import update_needs
from src.criteria_query import load_decision_matrix
from src.db import DatabaseError, get_connection
from src.explanations import CRITERIA_NAMES, explain_site, explain_top
from src.run_ranking import rank_with_weights
from src.scoring import CRITERIA, KINDS, check_param
from src.sensitivity import WHAT_IF, default_scenarios, run_scenarios
from src.weights_store import load_matrix, save_weights

# Số điền sẵn khi thêm bộ (docs/validation.md); người dùng nhập đè được, chốt lại ở real-data-03.
DEFAULT_P_STAR, DEFAULT_A_STAR = "25", "120"
DEFAULT_MATRIX = Path("data/ahp/default_matrix.csv")


def parse_number(text, name: str) -> float:
    """Chuỗi người dùng nhập -> số (chấp nhận dấu phẩy thập phân); rỗng hoặc không phải số thì ValueError."""
    s = str(text).strip().replace(",", ".")
    if not s:
        raise ValueError(f"{name} đang để trống")
    try:
        return float(s)
    except ValueError:
        raise ValueError(f"{name} phải là số, nhận {text!r}") from None


def parse_needs(p_text, a_text):
    """(P*, A*, danh sách lỗi): mỗi ô sai cho một thông báo; hợp lệ khi danh sách lỗi rỗng."""
    values, errors = {}, []
    for name, text in (("P*", p_text), ("A*", a_text)):
        try:
            values[name] = check_param(parse_number(text, name), name)
        except ValueError as e:
            errors.append(str(e))
    return values.get("P*"), values.get("A*"), errors


def fmt_number(x) -> str:
    return f"{float(x):g}"


# CSS chung cho mọi trang (app.py nạp một lần cho mỗi lần chạy).
APP_CSS = """
<style>
.block-container { max-width: 1240px; padding-top: 3rem; padding-bottom: 4rem; }
h1 { font-weight: 800; letter-spacing: -0.5px; }
h1 + div [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] { opacity: 0.8; }
[data-testid="stSidebar"] { border-right: 1px solid rgba(255, 255, 255, 0.08); }
[data-testid="stSidebar"] [data-testid="stPageLink"] a { border-radius: 10px; padding: 0.5rem 0.75rem; transition: background .15s; }
[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover { background: rgba(255, 255, 255, 0.12); }
[data-testid="stMetric"] {
    background: rgba(255, 255, 255, 0.04); border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 12px; padding: 0.9rem 1.2rem;
}
[data-testid="stAlert"] { border-radius: 12px; }
[data-testid="stTextInput"] input { border-radius: 10px; }
[data-testid="stDataFrame"], [data-testid="stDataFrameResizable"] { border-radius: 12px; overflow: hidden; }
[data-baseweb="tab-list"] { gap: 1.75rem; }
[data-testid="stButton"] button { border-radius: 10px; }
</style>
"""

# Màu tên bộ, chọn theo mã bộ nên cố định cho từng bộ.
CARD_COLORS = ["#ffffff", "#bfbfbf", "#8a8a8a", "#d9d9d9", "#707070"]

# Mỗi thẻ bộ là một container có khóa bo_card_<mã>, nằm trong container bo_cards. Nút "Mở bộ" bên trong được kéo giãn
# phủ cả thẻ và làm trong suốt, nên bấm ở đâu trên thẻ cũng mở bộ. Các thẻ cùng chiều cao; ngày tạo ở góc trên bên phải;
# P*, A*, CR nằm trong lưới 3 cột thẳng hàng.
BO_CARD_CSS = """
<style>
.st-key-bo_cards [data-testid="stHorizontalBlock"] { gap: 1.5rem; }
.st-key-bo_cards [class*="st-key-bo_card_"] {
    position: relative; min-height: 10.5rem !important; padding: 1.1rem 1.3rem 1.4rem; margin-bottom: 1.25rem;
    box-sizing: border-box;
    border-radius: 14px; border: 1px solid rgba(255, 255, 255, 0.14); background: rgba(255, 255, 255, 0.04);
    transition: border-color .15s, background .15s, transform .15s;
}
.st-key-bo_cards [class*="st-key-bo_card_"]:hover {
    border-color: #ffffff; background: rgba(255, 255, 255, 0.10); transform: translateY(-2px);
}
.st-key-bo_cards [class*="st-key-bo_card_"] [data-testid="stElementContainer"]:has(button) {
    position: absolute !important; inset: 0 !important; width: 100% !important; height: 100% !important; margin: 0 !important;
}
.st-key-bo_cards [class*="st-key-bo_card_"] [data-testid="stButton"] { width: 100%; height: 100%; }
.st-key-bo_cards [class*="st-key-bo_card_"] button { width: 100%; height: 100%; opacity: 0; cursor: pointer; }
.bo-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 0.75rem; margin-bottom: 1rem; }
.bo-name {
    font-size: 1.15rem; font-weight: 700; line-height: 1.35; min-height: 2.7em; display: -webkit-box;
    -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; overflow-wrap: anywhere;
}
.bo-date { flex-shrink: 0; font-size: 0.8rem; opacity: 0.65; padding-top: 0.25rem; white-space: nowrap; }
.bo-grid { display: grid; grid-template-columns: 1.15fr 1fr 1fr; gap: 0.75rem; }
.bo-label { font-size: 0.72rem; letter-spacing: 0.06em; text-transform: uppercase; opacity: 0.6; }
.bo-value { font-size: 1.05rem; font-weight: 600; }
.bo-value small { font-size: 0.75rem; font-weight: 400; opacity: 0.7; }
</style>
"""


def bo_card_html(bo: dict, color: str) -> str:
    """HTML của thẻ bộ: tên bộ có màu (tối đa 2 dòng) cùng ngày tạo ở góc trên bên phải, rồi lưới P*, A*, CR."""
    cr = "chưa tính" if pd.isna(bo["ty_so_cr"]) else f"{bo['ty_so_cr']:.4f}"  # pandas đổi None thành NaN
    name = html.escape(str(bo["ten_kich_ban"]))
    return (
        f'<div class="bo-head"><div class="bo-name" style="color:{color}" title="{name}">{name}</div>'
        f'<div class="bo-date">{bo["ngay_tao"]:%d/%m/%Y}</div></div>'
        '<div class="bo-grid">'
        f'<div><div class="bo-label">P*</div><div class="bo-value">{fmt_number(bo["gia_mong_muon"])} '
        '<small>triệu/tháng</small></div></div>'
        f'<div><div class="bo-label">A*</div><div class="bo-value">{fmt_number(bo["dien_tich_mong_muon"])} '
        '<small>m²</small></div></div>'
        f'<div><div class="bo-label">CR</div><div class="bo-value">{cr}</div></div></div>')


def open_db():
    """(kết nối, None) hoặc (None, thông báo lỗi); app không dừng khi mất kết nối."""
    try:
        return get_connection(), None
    except DatabaseError as e:
        return None, str(e)


def render_data(conn) -> None:
    """Bảng mặt bằng dùng chung cho mọi bộ."""
    if conn is None:
        st.warning("Chưa có kết nối CSDL nên chưa hiển thị được dữ liệu.")
        return
    try:
        rows = conn.execute(
            "SELECT m.ma_mb, m.ten_mat_bang, m.dia_chi, k.ten_phuong, k.quan_huyen, m.gia_thue_tr, m.dien_tich_m2, "
            "m.nguon_url, m.ngay_thu_thap FROM mat_bang m JOIN khu_vuc k ON k.ma_kv = m.ma_kv ORDER BY m.ma_mb"
        ).fetchall()
    except psycopg.Error as e:
        st.error(f"Không đọc được bảng mat_bang: {e}")
        return
    if not rows:
        st.info("CSDL chưa có mặt bằng nào (nạp bằng `python -m src.synthetic_data load` hoặc bộ nạp CSV).")
        return
    df = pd.DataFrame(rows, columns=["Mã", "Tên mặt bằng", "Địa chỉ", "Phường", "Quận", "Giá thuê (triệu/tháng)",
                                     "Diện tích (m²)", "Nguồn", "Ngày thu thập"])
    df["Giá thuê (triệu/tháng)"] = df["Giá thuê (triệu/tháng)"].astype(float)
    df["Diện tích (m²)"] = df["Diện tích (m²)"].astype(float)
    st.caption(f"{len(df)} mặt bằng")
    st.dataframe(df, hide_index=True, height="content")


def render_need(conn, bo: dict) -> None:
    """Nhu cầu P*, A* của bộ (điền sẵn từ CSDL), nút lưu và bảng độ lệch theo giá trị đang nhập."""
    ma_bo = bo["ma_bo"]
    left, right = st.columns(2)
    p_text = left.text_input("Giá thuê mong muốn P* (triệu đồng/tháng)", value=fmt_number(bo["gia_mong_muon"]),
                             key=f"p_star_{ma_bo}")
    a_text = right.text_input("Diện tích mong muốn A* (m²)", value=fmt_number(bo["dien_tich_mong_muon"]),
                              key=f"a_star_{ma_bo}")
    p_star, a_star, errors = parse_needs(p_text, a_text)
    for message in errors:
        st.error(message)
    if errors:
        return
    st.session_state["p_star"], st.session_state["a_star"] = p_star, a_star
    unchanged = (abs(p_star - bo["gia_mong_muon"]) < 1e-9 and abs(a_star - bo["dien_tich_mong_muon"]) < 1e-9)
    if st.button("Lưu nhu cầu cho bộ này", key=f"save_need_{ma_bo}", disabled=unchanged or conn is None):
        try:
            update_needs(conn, ma_bo, p_star, a_star)
        except (ValueError, psycopg.Error) as e:
            st.error(f"Không lưu được: {e}")
        else:
            st.toast("Đã lưu nhu cầu")
            st.rerun()
    st.caption("Độ lệch d = |x − p| / p: mặt bằng rẻ hơn hay đắt hơn mong muốn cùng tỷ lệ thì lệch như nhau; "
               "càng gần nhu cầu càng tốt. Không mặt bằng nào bị loại.")
    if conn is None:
        st.warning("Chưa có kết nối CSDL nên chưa tính được độ lệch.")
        return
    try:
        matrix = load_decision_matrix(conn, ma_bo, p_star, a_star)
    except (ValueError, psycopg.Error) as e:
        st.error(f"Không dựng được bảng độ lệch: {e}")
        return
    st.dataframe(pd.DataFrame({
        "Mặt bằng": matrix["ten_mat_bang"],
        "Giá thuê gốc (triệu)": matrix["gia_thue_tr"],
        "Diện tích gốc (m²)": matrix["dien_tich_m2"],
        "C1 lệch giá (%)": matrix["C1"] * 100,
        "C2 lệch diện tích (%)": matrix["C2"] * 100,
    }), hide_index=True, height="content")


def initial_matrix(conn, ma_bo: int):
    """(ma trận 8×8, nguồn): ma trận đã lưu của bộ ưu tiên nếu có, không thì ma trận mặc định."""
    if conn is not None:
        try:
            saved = load_matrix(conn, ma_bo)
        except (ValueError, psycopg.Error) as e:
            st.warning(f"Không đọc được ma trận đã lưu ({e}); dùng ma trận mặc định.")
        else:
            if saved is not None:
                return np.asarray(saved, dtype=float), "đã lưu cho bộ này"
    return np.loadtxt(DEFAULT_MATRIX, delimiter=","), "ma trận mặc định (mô phỏng nội bộ, data/ahp/default_matrix.csv)"


_PAIR_COLUMNS = {
    "Bạn nhập": st.column_config.NumberColumn(format="%.4g"),
    "Trọng số ngụ ý": st.column_config.NumberColumn(format="%.4g"),
    "Lệch (lần)": st.column_config.NumberColumn(format="%.1f"),
}


def render_ahp(conn, ma_bo: int) -> None:
    """Bảng ma trận AHP sửa trực tiếp. Sửa không hợp lệ (ô sai hoặc CR > 0,10) thì báo nguyên nhân và trả bảng
    về ma trận hợp lệ trước đó (đổi khóa của bảng sửa để xóa các ô vừa sửa)."""
    valid_key, saved_key, source_key = f"ahp_valid_{ma_bo}", f"ahp_saved_{ma_bo}", f"ahp_source_{ma_bo}"
    version_key, notice_key = f"ahp_version_{ma_bo}", f"ahp_notice_{ma_bo}"
    if valid_key not in st.session_state:  # lần đầu mở bộ trong phiên: nạp ma trận đã lưu hoặc mặc định
        first, source = initial_matrix(conn, ma_bo)
        st.session_state[valid_key], st.session_state[saved_key] = first, first.copy()
        st.session_state[source_key] = source
    base, version = st.session_state[valid_key], st.session_state.get(version_key, 0)
    unsaved = not np.allclose(base, st.session_state[saved_key])
    st.caption(f"Nguồn ma trận: {st.session_state[source_key]}" + (" · đang có chỉnh sửa chưa lưu" if unsaved else ""))
    notice = st.session_state.pop(notice_key, None)
    if notice:
        for message in notice["messages"]:
            st.error(message)
        if notice["rows"]:
            st.dataframe(pd.DataFrame(notice["rows"]), hide_index=True, height="content", column_config=_PAIR_COLUMNS)
        st.info("Bảng đã được trả về giá trị hợp lệ trước đó.")
    st.caption("Sửa trực tiếp các ô trên bảng: ô (hàng Ci, cột Cj) cho biết Ci quan trọng hơn Cj bao nhiêu lần "
               "(thang Saaty 1–9). Sửa ô nào thì ô đối xứng tự lấy nghịch đảo; đường chéo luôn bằng 1.")
    edited = st.data_editor(
        pd.DataFrame(base, index=CRITERIA, columns=CRITERIA), key=f"ahp_editor_{ma_bo}_{version}", height="content",
        column_config={c: st.column_config.NumberColumn(c, format="%.6g", help=CRITERIA_NAMES[c]) for c in CRITERIA})
    matrix, errors = matrix_from_table(edited, base)
    result = None if errors else ahp_weights(matrix)
    ok, message = (False, "") if result is None else can_run_topsis(result.cr)
    if errors or not np.allclose(matrix, base):  # người dùng vừa sửa bảng
        if errors or not ok:
            messages, rows = errors, []
            if not errors:
                cause, rows = explain_inconsistency(matrix, result.weights, result.cr)
                messages = [f"{message}\n\n{cause}"]
            st.session_state[notice_key] = {"messages": messages, "rows": rows}
        else:
            st.session_state[valid_key] = matrix
        st.session_state[version_key] = version + 1
        st.rerun()
    weights = dict(zip(CRITERIA, result.weights.tolist()))
    st.session_state.update(ahp_ok=ok, ahp_weights=weights, ahp_matrix=matrix, ahp_cr=result.cr)
    if st.button("Lưu trọng số và ma trận cho bộ này", key="ahp_save", disabled=(not ok or conn is None)):
        try:
            save_weights(conn, ma_bo, weights, result.cr, matrix=matrix)
        except (ValueError, psycopg.Error) as e:
            st.error(f"Không lưu được: {e}")
        else:
            st.session_state[saved_key] = matrix.copy()
            st.success("Đã lưu trọng số, CR và ma trận cho bộ này.")
    c1, c2, c3 = st.columns(3)
    c1.metric("λmax", f"{result.lambda_max:.4f}")
    c2.metric("CI", f"{result.ci:.4f}")
    c3.metric("CR (RI = 1,41)", f"{result.cr:.4f}")
    if ok:
        st.success("Ma trận nhất quán (CR ≤ 0,10): được phép chạy xếp hạng.")
    else:
        cause, rows = explain_inconsistency(matrix, result.weights, result.cr)
        st.error(f"{message}\n\n{cause}")
        st.dataframe(pd.DataFrame(rows), hide_index=True, height="content", column_config=_PAIR_COLUMNS)
    st.dataframe(pd.DataFrame({"Tiêu chí": [f"{c} {CRITERIA_NAMES[c]}" for c in CRITERIA],
                               "Trọng số": [weights[c] for c in CRITERIA]}), hide_index=True, height="content")
    st.caption(f"Tổng trọng số = {sum(weights.values()):.4f}")


def _normalized_scores(decision: pd.DataFrame) -> pd.DataFrame:
    """Điểm chuẩn hóa 0–1 theo từng tiêu chí (1 = tốt nhất; tiêu chí chi phí đảo chiều) để so sánh các mặt bằng."""
    out = {}
    for c in CRITERIA:
        col = decision[c].astype(float)
        spread = col.max() - col.min()
        norm = pd.Series(0.5, index=col.index) if spread == 0 else (col - col.min()) / spread
        out[c] = 1 - norm if KINDS[c] == "cost" else norm
    return pd.DataFrame(out)


def _style_chart(fig, height: int):
    fig.update_layout(template="plotly_dark", height=height, margin=dict(l=0, r=0, t=10, b=0),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#ffffff"),
                      colorway=["#ffffff", "#bfbfbf", "#808080", "#404040", "#d9d9d9"])
    return fig


def _score_chart(table: pd.DataFrame):
    scored = table.dropna(subset=["score"]).sort_values("score")
    fig = px.bar(scored, x="score", y="ten_mat_bang", orientation="h", text=scored["score"].map(lambda s: f"{s:.3f}"),
                 labels={"score": "Điểm TOPSIS", "ten_mat_bang": ""})
    fig.update_xaxes(range=[0, 1])
    return _style_chart(fig, max(300, 30 * len(scored) + 100))


def _top3_chart(table: pd.DataFrame, decision: pd.DataFrame):
    top = table.sort_values("rank").index[:3]
    norm = _normalized_scores(decision)
    rows = [{"Mặt bằng": decision.loc[ma, "ten_mat_bang"], "Tiêu chí": f"{c} {CRITERIA_NAMES[c]}",
             "Điểm chuẩn hóa (1 = tốt nhất)": float(norm.loc[ma, c])} for ma in top for c in CRITERIA]
    fig = px.bar(pd.DataFrame(rows), x="Tiêu chí", y="Điểm chuẩn hóa (1 = tốt nhất)", color="Mặt bằng", barmode="group")
    return _style_chart(fig, 420)


def _show_ranking(res: dict) -> None:
    table, decision, weights, p_star, a_star = res["table"], res["decision"], res["weights"], res["p"], res["a"]
    st.caption(f"Kết quả tính với P* = {p_star:g} triệu/tháng, A* = {a_star:g} m².")
    st.dataframe(pd.DataFrame({
        "Hạng": table["rank"].astype(int), "Mặt bằng": table["ten_mat_bang"], "Điểm TOPSIS": table["score"],
        "Giá thuê (triệu)": table["gia_thue_tr"], "Lệch giá (%)": table["lech_gia"] * 100,
        "Diện tích (m²)": table["dien_tich_m2"], "Lệch diện tích (%)": table["lech_dt"] * 100,
    }), hide_index=True, height="content", column_config={
        "Điểm TOPSIS": st.column_config.NumberColumn(format="%.4f"),
        "Lệch giá (%)": st.column_config.NumberColumn(format="%.1f"),
        "Lệch diện tích (%)": st.column_config.NumberColumn(format="%.1f")})
    if len(table) < 2:
        st.info("Chỉ có một mặt bằng nên không có điểm TOPSIS và không có biểu đồ so sánh.")
    else:
        st.subheader("So sánh điểm")
        st.plotly_chart(_score_chart(table), width="stretch")
        st.subheader("So sánh tiêu chí của top 3")
        st.plotly_chart(_top3_chart(table, decision), width="stretch")
    st.subheader("Giải thích")
    st.success(explain_top(table, decision, p_star, a_star, weights))
    for ma in table.index:
        row, rank, score = decision.loc[ma], int(table.loc[ma, "rank"]), table.loc[ma, "score"]
        info = explain_site(row, decision, p_star, a_star, weights)
        with st.expander(f"#{rank} {row['ten_mat_bang']}" + ("" if pd.isna(score) else f" · điểm {float(score):.4f}")):
            st.markdown(f"- Giá: {info['deviation']['gia']}\n- Diện tích: {info['deviation']['dien_tich']}")
            if info["strengths"]:
                st.markdown("**Điểm mạnh**\n" + "\n".join(f"- {s}" for s in info["strengths"]))
            if info["weaknesses"]:
                st.markdown("**Điểm yếu**\n" + "\n".join(f"- {s}" for s in info["weaknesses"]))
            if info["note"]:
                st.caption(info["note"])


def render_result(conn, bo: dict) -> None:
    """Tab Kết quả: chạy xếp hạng bằng P*, A* đang nhập và trọng số AHP đang hiển thị (chưa cần bấm lưu)."""
    ma_bo, result_key = bo["ma_bo"], f"ranking_{bo['ma_bo']}"
    p_star, a_star, errors = parse_needs(st.session_state.get(f"p_star_{ma_bo}", fmt_number(bo["gia_mong_muon"])),
                                         st.session_state.get(f"a_star_{ma_bo}", fmt_number(bo["dien_tich_mong_muon"])))
    weights, ahp_ok = st.session_state.get("ahp_weights"), st.session_state.get("ahp_ok")
    st.caption("Xếp hạng dùng P*, A* đang nhập ở tab Nhu cầu và trọng số AHP ở tab AHP (chưa cần bấm lưu).")
    if st.button("Chạy xếp hạng", key="run_ranking", type="primary"):
        if errors:
            for message in errors:
                st.error(message)
        elif not ahp_ok or weights is None:
            st.error("Ma trận AHP chưa nhất quán nên không chạy xếp hạng. Hãy sửa lại ở tab AHP.")
        elif conn is None:
            st.warning("Chưa có kết nối CSDL nên chưa chạy được xếp hạng.")
        else:
            try:
                table, decision = rank_with_weights(conn, ma_bo, p_star, a_star, weights)
            except (ValueError, psycopg.Error) as e:
                st.error(f"Không chạy được xếp hạng: {e}")
            else:
                st.session_state[result_key] = {"table": table, "decision": decision, "weights": dict(weights),
                                                "p": p_star, "a": a_star}
    res = st.session_state.get(result_key)
    if res is None:
        st.info("Bấm \"Chạy xếp hạng\" để xem bảng thứ hạng, biểu đồ và giải thích.")
        return
    changed = errors or weights is None or abs(res["p"] - p_star) > 1e-9 or abs(res["a"] - a_star) > 1e-9 or any(
        abs(res["weights"][c] - weights[c]) > 1e-9 for c in CRITERIA)
    if changed:
        st.warning("P*, A* hoặc trọng số đã đổi sau lần chạy này; bấm \"Chạy xếp hạng\" để cập nhật kết quả.")
    _show_ranking(res)


def _sensitivity_tables(res: dict):
    """(bảng hạng theo kịch bản, {tên kịch bản: bảng mặt bằng đổi hạng của kịch bản đó}) từ kết quả `run_scenarios`."""
    out, decision = res["out"], res["decision"]
    base = out["base"]
    order = base.sort_values("rank").index
    names = decision.loc[order, "ten_mat_bang"]
    ranks = pd.DataFrame({"Hạng gốc": base.loc[order, "rank"].astype(int).to_numpy()}, index=names.to_numpy())
    changes = {}
    for item in out["scenarios"]:
        name = item["scenario"]["name"]
        ranks[name] = item["ranking"].loc[order, "rank"].astype(int).to_numpy()
        changes[name] = pd.DataFrame(
            [{"Mặt bằng": decision.loc[ma, "ten_mat_bang"], "Hạng gốc": int(row["hang_goc"]), "Hạng mới": int(row["hang_moi"]),
              "Thay đổi": int(row["doi"])} for ma, row in item["changes"].iterrows()],
            columns=["Mặt bằng", "Hạng gốc", "Hạng mới", "Thay đổi"])
    return ranks, changes


def _rank_change_chart(ranks: pd.DataFrame, top: int = 5):
    """Đường thay đổi hạng của `top` mặt bằng đứng đầu theo từng kịch bản (hạng 1 ở trên cùng)."""
    rows = [{"Mặt bằng": site, "Kịch bản": col, "Hạng": int(ranks.loc[site, col])}
            for site in ranks.index[:top] for col in ranks.columns]
    fig = px.line(pd.DataFrame(rows), x="Kịch bản", y="Hạng", color="Mặt bằng", markers=True)
    fig.update_yaxes(autorange="reversed", dtick=1)
    return _style_chart(fig, 460)


def _show_sensitivity(res: dict, ma_bo: int) -> None:
    out = res["out"]
    st.caption(f"Kết quả tính với P* = {res['p']:g} triệu/tháng, A* = {res['a']:g} m², mức thay đổi {res['pct']:g}% "
               "(mức thực nghiệm, không do mô hình quy định).")
    ranks, changes = _sensitivity_tables(res)
    st.subheader("Hạng theo từng kịch bản")
    st.caption("Ô tô màu xám đậm là mặt bằng đổi hạng so với xếp hạng gốc.")
    base_col = ranks["Hạng gốc"]
    styled = ranks.style.apply(lambda col: ["" if col.name == "Hạng gốc" or v == b else
                                            "background-color: rgba(255, 255, 255, 0.28); font-weight: 700"
                                            for v, b in zip(col, base_col)], axis=0)
    st.dataframe(styled, height="content")
    st.subheader("Mặt bằng đổi hạng và yếu tố gây ra")
    names = list(changes)
    if all(frame.empty for frame in changes.values()):
        st.success("Không kịch bản nào làm đổi thứ hạng: kết quả bền với các thay đổi đã thử.")
    first_changed = next((i for i, n in enumerate(names) if not changes[n].empty), 0)
    chosen = st.selectbox("Chọn kịch bản để xem", names, index=first_changed, key=f"change_scenario_{ma_bo}",
                          format_func=lambda n: f"{n} · {len(changes[n])} mặt bằng đổi hạng")
    factor = next(item["scenario"]["factor"] for item in out["scenarios"] if item["scenario"]["name"] == chosen)
    st.caption(f"Yếu tố gây ra: {factor}")
    if changes[chosen].empty:
        st.info("Kịch bản này không làm đổi hạng mặt bằng nào.")
    else:
        st.dataframe(changes[chosen], hide_index=True, height="content")
    if len(out["base"]) >= 2:
        st.subheader("Thay đổi hạng của top 5")
        st.plotly_chart(_rank_change_chart(ranks), width="stretch")
    else:
        st.info("Chỉ có một mặt bằng nên không có biểu đồ so sánh hạng.")
    if any(item["scenario"]["kind"] == "weights" for item in out["scenarios"]):
        st.caption(f"Các kịch bản trọng số là {WHAT_IF}: thử đổi mức ưu tiên giữa các tiêu chí để xem thứ hạng có đổi không.")


@st.dialog("Thông tin các kịch bản độ nhạy", width="large")
def _scenario_info_dialog(scenarios, base_weights) -> None:
    st.caption("Mỗi kịch bản tính lại xếp hạng từ cùng dữ liệu mặt bằng và chỉ đổi đúng một yếu tố so với xếp hạng gốc "
               "(P*, A* và trọng số AHP bạn đang dùng). Số liệu bên dưới tính theo giá trị hiện tại của bạn.")
    for s in scenarios:
        with st.container(border=True):
            st.markdown(f"**{s['name']}** · {s['label'].removeprefix('what-if ')}")  # tên đã có "what-if"
            st.write(s["description"])
            if s["kind"] == "weights":
                st.dataframe(pd.DataFrame({
                    "Tiêu chí": [f"{c} {CRITERIA_NAMES[c]}" for c in CRITERIA],
                    "Trọng số hiện tại": [base_weights[c] for c in CRITERIA],
                    "Trọng số trong kịch bản": [s["weights"][c] for c in CRITERIA]}),
                    hide_index=True, height="content", column_config={
                        "Trọng số hiện tại": st.column_config.NumberColumn(format="%.3f"),
                        "Trọng số trong kịch bản": st.column_config.NumberColumn(format="%.3f")})
            else:
                st.caption(f"Thay đổi: {s['factor']}")


def render_sensitivity(conn, bo: dict) -> None:
    """Tab Độ nhạy: chạy các kịch bản đổi trọng số (what-if) và đổi P*, A* theo mức % rồi so với xếp hạng gốc."""
    ma_bo, result_key = bo["ma_bo"], f"sensitivity_{bo['ma_bo']}"
    p_star, a_star, errors = parse_needs(st.session_state.get(f"p_star_{ma_bo}", fmt_number(bo["gia_mong_muon"])),
                                         st.session_state.get(f"a_star_{ma_bo}", fmt_number(bo["dien_tich_mong_muon"])))
    weights, ahp_ok = st.session_state.get("ahp_weights"), st.session_state.get("ahp_ok")
    st.caption("Dùng P*, A* đang nhập ở tab Nhu cầu và trọng số AHP ở tab AHP làm xếp hạng gốc.")
    pct = st.slider("Mức thay đổi P*, A* (%) — mức thực nghiệm, không do mô hình quy định", 5, 50, 20, step=5,
                    key=f"pct_{ma_bo}")
    available = [] if errors or weights is None else default_scenarios(weights, p_star, a_star, pct / 100)
    if st.button("Xem thông tin các kịch bản", icon=":material/info:", key="scenario_info", disabled=not available):
        _scenario_info_dialog(available, weights)
    chosen_names = st.multiselect("Kịch bản", [s["name"] for s in available], default=[s["name"] for s in available],
                                  key=f"scenarios_{ma_bo}_{pct}")
    if st.button("Chạy độ nhạy", key="run_sensitivity", type="primary"):
        if errors:
            for message in errors:
                st.error(message)
        elif not ahp_ok or weights is None:
            st.error("Ma trận AHP chưa nhất quán nên chưa có xếp hạng gốc. Hãy sửa lại ở tab AHP.")
        elif conn is None:
            st.warning("Chưa có kết nối CSDL nên chưa chạy được độ nhạy.")
        elif not chosen_names:
            st.error("Chọn ít nhất một kịch bản.")
        else:
            try:
                decision = load_decision_matrix(conn, ma_bo, p_star, a_star)
                chosen = [s for s in available if s["name"] in chosen_names]
                out = run_scenarios(decision, weights, p_star, a_star, chosen, pct / 100)
            except (ValueError, psycopg.Error) as e:
                st.error(f"Không chạy được độ nhạy: {e}")
            else:
                st.session_state[result_key] = {"out": out, "decision": decision, "p": p_star, "a": a_star, "pct": pct}
    res = st.session_state.get(result_key)
    if res is None:
        st.info("Bấm \"Chạy độ nhạy\" để xem thứ hạng đổi thế nào theo từng kịch bản.")
        return
    if errors or abs(res["p"] - p_star) > 1e-9 or abs(res["a"] - a_star) > 1e-9:
        st.warning("P* hoặc A* đã đổi sau lần chạy này; bấm \"Chạy độ nhạy\" để cập nhật kết quả.")
    _show_sensitivity(res, ma_bo)
