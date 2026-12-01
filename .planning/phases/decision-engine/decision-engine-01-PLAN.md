---
phase: decision-engine
plan: 01
type: execute
wave: 1
depends_on: ["store-location-01"]
files_modified:
  - src/scoring.py
  - src/topsis.py
  - tests/test_scoring.py
  - tests/test_topsis.py
  - tests/fixtures/topsis_reference.json
autonomous: false
requirements: [REQ-NEED-01, REQ-TOPSIS-01]
user_setup: []
must_haves:
  truths:
    - "Hàm độ lệch d(x, p) = |x − p| / p cho d = 0 khi đúng nhu cầu và cùng d khi cao hơn hay thấp hơn p cùng tỷ lệ"
    - "p ≤ 0 hoặc không phải số bị chặn bằng lỗi có thông báo cụ thể"
    - "TOPSIS chuẩn hóa đúng chiều (C1, C2, C5 chi phí; C3, C4, C6, C7, C8 lợi ích), điểm trong [0,1]"
    - "Cột hằng số, D⁺ + D⁻ = 0 và chỉ 1 mặt bằng không gây chia cho 0"
    - "Kết quả TOPSIS khớp bộ đối chiếu tính tay/Excel"
  preserved: []
  artifacts:
    - path: "src/scoring.py"
      provides: "Hàm độ lệch hai phía và dựng ma trận quyết định"
      exports: ["deviation", "build_matrix"]
    - path: "src/topsis.py"
      provides: "Chuẩn hóa vector, A⁺/A⁻, D⁺/D⁻, điểm và thứ hạng"
      exports: ["topsis"]
    - path: "tests/fixtures/topsis_reference.json"
      provides: "Bộ đối chiếu tính tay/Excel (đầu vào, trọng số, kết quả kỳ vọng)"
  key_links:
    - from: "tests/test_topsis.py"
      to: "src/scoring.py"
      via: "ma trận quyết định từ build_matrix đưa vào topsis (src/topsis.py là hàm thuần, không import scoring)"
      pattern: "build_matrix"
    - from: "tests/test_topsis.py"
      to: "tests/fixtures/topsis_reference.json"
      via: "đọc kết quả kỳ vọng"
      pattern: "topsis_reference"
---

<objective>
Chốt hai câu hỏi còn mở của DESIGN (cách chọn A⁺/A⁻, phép hai phía cho giá thuê có được giảng viên chấp nhận không), rồi cài hàm độ lệch hai phía và TOPSIS thuần (nhận DataFrame/ma trận) kèm test đối chiếu.
Mục đích: lõi thuật toán kiểm chứng được, không phụ thuộc CSDL hay giao diện.
Output: `src/scoring.py`, `src/topsis.py`, hai file test, bộ đối chiếu tính tay/Excel.
</objective>

<execution_context>
@gs-dev/workflows/execute-plan.md
@gs-dev/references/summary.md
@gs-dev/references/checkpoints.md
</execution_context>

<context>
@.planning/PROJECT.md
@.planning/ROADMAP.md
@.planning/STATE.md
@.planning/phases/decision-engine/decision-engine-REQUIREMENTS.md
@.planning/phases/decision-engine/decision-engine-SPEC.md
@.planning/phases/decision-engine/decision-engine-DESIGN.md
@.planning/phases/decision-engine/decision-engine-STATE.md
</context>

<tasks>
<task type="checkpoint:decision">
  <name>Task 1: Chốt cách chọn A⁺/A⁻ cho hai cột độ lệch (Câu hỏi còn mở số 3 của DESIGN)</name>
  <files>.planning/phases/decision-engine/decision-engine-STATE.md</files>
  <read_first>.planning/phases/decision-engine/decision-engine-DESIGN.md (mục Câu hỏi còn mở)</read_first>
  <action>
Hỏi user qua AskUserQuestion, nêu hệ quả từng option:
  - Option A: `A⁺`/`A⁻` theo min/max của từng cột sau khi chuẩn hóa và nhân trọng số (chuẩn TOPSIS, dễ đối chiếu Excel). [Inference] Mặc định đề xuất.
  - Option B: với hai cột độ lệch, đặt `A⁺ = 0` (đúng nhu cầu là lý tưởng tuyệt đối), `A⁻` theo max; điểm so sánh được giữa các lần chạy khi đổi P*, A*, nhưng khác bản chuẩn.
Ghi lựa chọn vào Decisions log của `decision-engine-STATE.md` kèm ngày. Không tự quyết hộ user.
  </action>
  <verify>Đọc lại `decision-engine-STATE.md`, thấy dòng Decisions log nhắc A⁺/A⁻ với plan = 01.</verify>
  <acceptance_criteria>
    - Decisions log có dòng ghi lựa chọn A⁺/A⁻ và ngày
  </acceptance_criteria>
  <done>Quy tắc A⁺/A⁻ đã chốt và ghi trong STATE; resume signal: user chọn A hoặc B.</done>
</task>

<task type="checkpoint:decision">
  <name>Task 2: Chốt phép hai phía hay một phía cho giá thuê (Câu hỏi còn mở số 2 của DESIGN)</name>
  <files>.planning/phases/decision-engine/decision-engine-STATE.md</files>
  <read_first>.planning/phases/decision-engine/decision-engine-DESIGN.md (phương án C và D, mục Hệ quả cần ghi trong báo cáo)</read_first>
  <action>
Việc cần ý kiến của giảng viên (bên ngoài repo). Hỏi user qua AskUserQuestion:
  - Option 1: giữ hai phía cho giá thuê (phương án C): `d = |x − p| / p`; mặt bằng rẻ hơn mong muốn cũng bị trừ điểm.
  - Option 2: chuyển giá thuê sang một phía (phương án D): `d = max(0, x − p) / p`; chỉ phạt phần vượt; diện tích vẫn hai phía.
  - Option 3: chưa hỏi được giảng viên: giữ hai phía, đánh dấu "chờ giảng viên xác nhận" trong STATE và báo cáo; đổi sau chỉ là một công thức ở `src/scoring.py`.
Ghi lựa chọn vào Decisions log. Không tự quyết hộ user.
  </action>
  <verify>Đọc lại `decision-engine-STATE.md`, thấy dòng Decisions log về hai phía/một phía với plan = 01.</verify>
  <acceptance_criteria>
    - Decisions log có dòng ghi lựa chọn (1, 2 hoặc 3) và ngày
  </acceptance_criteria>
  <done>Phép độ lệch cho giá thuê đã chốt; resume signal: user trả lời.</done>
</task>

<task type="auto">
  <name>Task 3: Cài hàm độ lệch và TOPSIS kèm test đối chiếu</name>
  <files>src/scoring.py, src/topsis.py, tests/test_scoring.py, tests/test_topsis.py, tests/fixtures/topsis_reference.json</files>
  <read_first>.planning/phases/decision-engine/decision-engine-DESIGN.md (Xử lý ca biên), .planning/phases/decision-engine/decision-engine-STATE.md (quyết định A⁺/A⁻ và hai/một phía), docs/data-dictionary.md (chiều lợi ích/chi phí của 8 tiêu chí; tạo ở store-location-01)</read_first>
  <action>
Theo decision-engine-DESIGN.md phương án C (hoặc D nếu Task 2 chọn Option 2) và quy tắc A⁺/A⁻ ở Task 1:
  - `src/scoring.py`: `deviation(x, p)` trả `|x − p| / p` (hoặc `max(0, x − p) / p` cho giá thuê nếu chọn D) trên Series/mảng; chặn `p ≤ 0`, không hữu hạn hoặc không phải số bằng `ValueError` có thông báo. `build_matrix(df, p_star, a_star)` dựng ma trận quyết định 8 cột C1..C8: C1, C2 là độ lệch (cột gốc giữ nguyên ở df, không ghi đè); C3..C8 lấy từ cột đầu vào đã quy đổi. Hằng số chiều tiêu chí: lợi ích C3, C4, C6, C7, C8; chi phí C1, C2, C5. Không mặt bằng nào bị loại.
  - `src/topsis.py`: `topsis(matrix, weights, kinds)` chuẩn hóa vector `x / sqrt(sum(x²))`, nhân trọng số, xác định A⁺/A⁻ theo Task 1, tính D⁺, D⁻ và `C = D⁻ / (D⁺ + D⁻)`, trả điểm trong [0,1] và thứ hạng. Ca biên: cột có chuẩn bằng 0 hoặc mọi giá trị bằng nhau → không chia cho 0, cột đó không đóng góp; `D⁺ + D⁻ = 0` → trả `0,5` cho mọi mặt bằng [đề xuất, ghi trong docstring]; chỉ 1 mặt bằng → trả mặt bằng đó, điểm `None`.
  - `tests/fixtures/topsis_reference.json`: bộ đối chiếu tối thiểu 4 mặt bằng × 8 tiêu chí (hoặc 4 tiêu chí) tính độc lập bằng tay/Excel (ghi cách tính từng bước), gồm trọng số, ma trận, A⁺/A⁻, D⁺, D⁻, C kỳ vọng.
  - Test: ít nhất một test dựng ma trận bằng `build_matrix` rồi đưa vào `topsis`; độ lệch bằng 0, đối xứng hai phía (hoặc không đối xứng nếu D), tham số sai (`0`, âm, `nan`, chuỗi); TOPSIS khớp fixture (sai số ≤ 1e-6), cột hằng số, `D⁺ + D⁻ = 0`, 1 mặt bằng, đổi chiều lợi ích/chi phí cho thứ hạng đảo đúng.
  </action>
  <verify>`pytest tests/test_scoring.py tests/test_topsis.py -q`</verify>
  <acceptance_criteria>
    - Unit test `tests/test_scoring.py` pass
    - Unit test `tests/test_topsis.py` pass
    - `grep -n "def deviation" src/scoring.py` và `grep -n "def topsis" src/topsis.py` có kết quả
    - Fixture `tests/fixtures/topsis_reference.json` có ghi các bước tính tay và test so với fixture pass
  </acceptance_criteria>
  <done>Hàm độ lệch và TOPSIS pass test, khớp bộ đối chiếu, xử lý đủ ca biên của DESIGN.</done>
</task>
</tasks>

<verification>
- [ ] `pytest tests/test_scoring.py tests/test_topsis.py -q` pass
- [ ] Decisions log có quyết định A⁺/A⁻ và hai/một phía
- [ ] Không task nào đi ngược phương án C (hoặc D nếu user chọn)
</verification>

<success_criteria>
- Tất cả task đã hoàn thành
- Verification pass
- REQ-NEED-01 và REQ-TOPSIS-01 có bằng chứng bằng test
</success_criteria>

<output>
Sau khi hoàn thành, tạo `.planning/phases/decision-engine/decision-engine-01-SUMMARY.md`
</output>
