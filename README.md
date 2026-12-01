# Demo hỗ trợ chọn mặt bằng cửa hàng tiện lợi (AHP + TOPSIS)

Bài tập học phần "Hệ trợ giúp quyết định" (ĐHBK Hà Nội). Ứng dụng giúp chọn mặt bằng thuê cho một cửa hàng tiện lợi ở quận Cầu Giấy: người dùng nhập **giá thuê mong muốn P\*** và **diện tích mong muốn A\***, chỉnh **ma trận so sánh cặp AHP** của 8 tiêu chí, rồi xem **thứ hạng TOPSIS**, **giải thích** từng mặt bằng và **phân tích độ nhạy**.

> **Dữ liệu trong bản demo là dữ liệu giả lập** (tên và nguồn có tiền tố `SYNTHETIC:`), ma trận AHP mặc định là **mô phỏng nội bộ** (chưa có khảo sát). Kết quả chỉ chứng minh luồng tính đúng, không nói gì về địa điểm thật. Dữ liệu thật nạp ở phase `real-data`.

Phần cuối tệp này (từ mục "Bộ công cụ gs-dev") là tài liệu của bộ công cụ quản lý quy trình làm dự án, không liên quan đến cách chạy demo.

## Yêu cầu

- Python (đã chạy trên Python 3.13) và `pip`.
- Docker Desktop (chạy PostgreSQL 16).

## Bước 0 — làm khi còn mạng (để demo chạy được khi không có mạng)

```bash
docker compose pull                  # kéo image PostgreSQL về máy
pip install -r requirements.txt      # cài thư viện Python
```

## Chạy demo — đúng thứ tự

1. **Tạo file cấu hình** (file `.env` không được đưa lên git):
   - Windows PowerShell: `Copy-Item .env.example .env`; Linux/macOS: `cp .env.example .env`
   - Mở `.env`, đặt `POSTGRES_PASSWORD=<mật khẩu tự chọn>`. Máy đã có PostgreSQL khác ở cổng 5432 thì đặt thêm `POSTGRES_PORT=5433`.
2. **Khởi động CSDL** và chờ trạng thái `healthy`:
   ```bash
   docker compose up -d
   docker compose ps
   ```
   Lần đầu Docker tự tạo các bảng (`db/schema.sql`) và 8 tiêu chí (`db/seed_criteria.sql`).
3. **Nạp dữ liệu giả lập** (chọn một trong hai):
   ```bash
   python -m src.synthetic_data load                       # sinh lại 16 mặt bằng giả lập
   ```
   hoặc nạp từ bản dump `db/seed_demo.sql`:
   ```bash
   docker compose exec -T db psql -U dss -d store_dss < db/seed_demo.sql
   ```
   (PowerShell không có toán tử `<`: dùng cách thứ nhất, hoặc chạy lệnh `psql` trong Git Bash.)
4. **Chạy ứng dụng**:
   ```bash
   streamlit run app.py
   ```
   Mở http://localhost:8501.

Kiểm nhanh bằng dòng lệnh (không cần giao diện): `python -m src.run_ranking --ma-bo 1` in bảng thứ hạng 16 mặt bằng (tự tạo bộ ưu tiên mẫu nếu chưa có).

## Dùng ứng dụng

- **Danh sách bộ** (trang chủ): mỗi bộ ưu tiên là một thẻ. Bấm **Thêm bộ** để tạo bộ mới (Tên bộ, P\*, A\*); bấm một thẻ để vào màn thông tin của bộ.
- **Dữ liệu**: bảng mặt bằng dùng chung cho mọi bộ.
- Trong màn thông tin của bộ có 4 tab:
  - **Nhu cầu**: nhập P\*, A\* (có số điền sẵn 25 triệu/tháng và 120 m², sửa được), xem độ lệch từng mặt bằng, bấm **Lưu nhu cầu** để lưu cho bộ.
  - **AHP**: sửa trực tiếp ô trên bảng ma trận 8×8 (ô đối xứng tự lấy nghịch đảo). Sửa sai (ô trống, ≤ 0, hoặc CR > 0,10) thì app báo nguyên nhân và trả bảng về giá trị hợp lệ trước đó. Bấm **Lưu** để lưu trọng số và ma trận cho bộ.
  - **Kết quả**: bấm **Chạy xếp hạng** để xem bảng thứ hạng (điểm C\* của TOPSIS), hai biểu đồ và giải thích từng mặt bằng.
  - **Độ nhạy**: chọn mức thay đổi P\*, A\* (mặc định 20%, là **mức thực nghiệm**) và các kịch bản; nút "Xem thông tin các kịch bản" giải thích từng kịch bản. Kịch bản trọng số là **what-if, không phải kết quả AHP**.

## Chạy test

```bash
pytest -q
```

Cần Docker đang chạy. Bộ test có kiểm tra xóa dữ liệu giả lập, nên **sau khi chạy test hãy nạp lại** bằng `python -m src.synthetic_data load`.

## Chạy khi không có mạng

Sau khi đã làm Bước 0 một lần (kéo image, cài thư viện), mọi bước trên chạy hoàn toàn cục bộ, không cần internet. Docker Desktop vẫn phải được bật. Đã kiểm gián tiếp: trình duyệt chỉ gọi `localhost`, và Docker dựng được bằng image có sẵn với `docker compose up -d --pull never`. Nên chạy thử một lần thật trên máy demo khi tắt mạng.

## Demo dự phòng

Nếu máy trình chiếu không dựng được Docker, dùng ảnh chụp các bước chính trong `docs/demo-backup/` (đánh số theo thứ tự trình bày).

## Kết nối bằng DBeaver (tùy chọn)

Host `localhost`, cổng theo `POSTGRES_PORT` trong `.env` (5432 nếu không đặt), database `store_dss` (chữ thường), user `dss`, mật khẩu là `POSTGRES_PASSWORD` trong `.env`. PostgreSQL chỉ đọc mật khẩu khi tạo CSDL lần đầu: đổi mật khẩu trong `.env` sau đó không đổi mật khẩu thật trong CSDL.

Dựng lại CSDL từ đầu (**xóa toàn bộ dữ liệu**): `docker compose down -v` rồi `docker compose up -d`.

## Các quy ước cần nêu khi trình bày

- Giá thuê và diện tích được đánh giá theo **độ lệch hai phía** `d = |x − p| / p` so với P\*, A\* (không lọc cứng, không "càng rẻ càng tốt").
- AHP có 8 tiêu chí (C1–C8), RI = 1,41, chỉ chạy xếp hạng khi CR ≤ 0,10. Điểm xếp hạng là **C\*** của TOPSIS, `C* = D⁻ / (D⁺ + D⁻)` trong [0, 1], so sánh tương đối giữa các mặt bằng trong cùng lần chạy.
- Rubric đổi điểm 1–5 của C3, C4, C7 và mốc từng thành phần C8 theo slide 9 của báo cáo; cách trung bình thành phần C8 và điểm chính chủ là quy ước của nhóm. Với tập dữ liệu khảo sát chỉ có loại hợp đồng, C8 được đơn giản hóa thành điểm thời hạn hợp đồng (xem `docs/data-dictionary.md`).
- `luot_qua_lai_gio` (C4) bắt buộc phải có ở mọi mặt bằng.
- Phân tích độ nhạy kiểm tra xem hạng 1 có bền khi ma trận AHP và P\*, A\* lệch nhẹ không; nó bổ sung cho AHP, không thay thế.
- Kiểm chứng: thứ hạng khớp tính lại độc lập bằng Decimal, sai số cỡ 1e-16 (`docs/validation.md`).

## Cấu trúc thư mục của demo

```
app.py                 điểm vào Streamlit (menu thanh bên)
views/                 các trang: danh_sach_bo, du_lieu, chi_tiet_bo
src/                   scoring, topsis, ahp, ahp_input, criteria_query, run_ranking, explanations,
                       sensitivity, bo_store, weights_store, data_loader, synthetic_data, db, ui
db/                    schema.sql, seed_criteria.sql, seed_demo.sql, check_constraints.sql
data/                  ahp/default_matrix.csv, collected/*.csv (mẫu nạp dữ liệu thật)
docs/                  data-dictionary, data-quality, ahp-survey, validation, demo-backup, ảnh
tests/                 pytest (độ lệch, AHP, TOPSIS, CSDL, giao diện)
docker-compose.yml     PostgreSQL 16 (cổng theo POSTGRES_PORT)
.planning/             kế hoạch, trạng thái, kiểm chứng theo quy trình gs-dev
```

---

# Bộ công cụ gs-dev

Bộ công cụ (pack) dùng cục bộ để **phát triển cùng AI-agent**: lập kế hoạch phase, thực thi plan, kiểm chứng kết quả, duy trì state.

Repo này (root) đã đóng gói sẵn đúng hình dạng 1 workspace: pack thật nằm lồng trong subfolder `gs-dev/` (để mọi tham chiếu `@gs-dev/...` trong pack luôn đúng dù đứng từ root nào), còn `.mcp.json`/`.gitignore`/`.claude/`/`README.md` nằm ở root — clone thẳng (không đổi cấu trúc) là dùng được ngay cho cả dùng cá nhân lẫn mô hình team (xem mục "Dùng cho team nhiều project" bên dưới).

```
(root)
  README.md
  .mcp.json
  .gitignore
  .claude/
    commands/gs/*.md            11 slash command /gs:* cho Claude Code (thuộc pack, commit)
    settings.local.json         (cá nhân, không commit)
  gs-dev/
    USER-GUIDE.md          Hướng dẫn sử dụng
    phase-prompt.md         Định dạng PLAN.md + quy tắc cho planner
    workflows/             Các bước orchestration
    references/             Template & contract
```

Dữ liệu sống của project nằm trong `.planning/` của repo (được tạo bởi init). Thư mục này là pack tái sử dụng — dùng cá nhân thì copy `gs-dev/` **và** `.claude/commands/` vào repo của bạn (thiếu `.claude/commands/` thì mất lệnh `/gs:*`, `@` vẫn chạy). Dùng cho team nhiều project: xem mục "Dùng cho team nhiều project" bên dưới (mô hình fork + upstream).

## Vòng lặp (Loop)

```
init → [adopt-codebase] → [explore-requirement] → plan-phase → review-plan → execute-plan → review-execution → verify-phase → [sync-capabilities] → update-state
```

Phase `done` tự rời bảng tiến độ của `.planning/STATE.md` xuống bảng Lịch sử phase (do `update-state`). Thư mục phase giữ nguyên chỗ cũ vì phase sau còn tra `{phase}-SUMMARY.md` của nó; muốn dọn cả thư mục thì chạy `/gs:archive <slug>…` — có chủ đích, vì nó phải quét và sửa mọi reference trỏ tới path cũ trước khi di chuyển.

`review-plan` và `review-execution` là gate bắt buộc (`execute-plan` từ chối chạy nếu plan chưa `reviewed`) — không phải bước tùy chọn dù không xuất hiện trong sơ đồ rút gọn trước đây.

`adopt-codebase` chỉ chạy cho **brownfield** (project đã có code sẵn), đúng một lần sau `init`: nó điền `PROJECT.md`/`RULES-*` từ code thật và dựng `.planning/capabilities/` — tầng ghi "hệ thống hiện tại làm gì" (`BHV-*`) mà brownfield bắt buộc phải có để `explore-requirement`/`plan-phase` không đoán hiện trạng. Greenfield bỏ qua.

`sync-capabilities` chạy tự động từ `verify-phase` khi verify **pass**: đẩy hành vi vừa kiểm chứng vào tầng capability, để phase sau tra được hiện trạng thay vì đọc lại code.

Việc **nhỏ** (≤3 task, 1 subsystem, ≤1 capability, không cần `[e2e]`/secret) không đi vòng này: dùng `/gs:change <mô tả>` — 1 file `.planning/changes/{change}/{change}-CHANGE.md`, 1 gate trước khi code + 1 gate sau. Vượt ngưỡng giữa đường thì graduate thành phase, mang theo hiện trạng/impact đã tra. Phần brownfield không bị cắt: `modify`/`remove` vẫn cần `BHV-NN` + `path:line` và vẫn sync capability.

`explore-requirement` là bước tùy chọn: chạy khi requirement của một phase còn mơ hồ (hoặc chưa có phase tương ứng), để làm rõ cùng user trước khi `plan-phase` phải đoán mò.

## Dùng cho team nhiều project (fork + upstream)

Khi nhiều project (mỗi project gồm các repo code riêng, vd `BE/`, `FE/`) cùng dùng `gs-dev`, và team cần chia sẻ `.planning/` qua git: **fork** repo `gs-dev` này riêng cho từng project (làm "workspace" của project đó), giữ repo gốc làm remote `upstream` để nhận cải tiến sau này.

```
myproject-workspace/          repo riêng của project (fork từ gs-dev gốc)
  gs-dev/                      pack — pull từ upstream để nhận cải tiến
  .claude/commands/gs/         slash command /gs:* — cũng pull từ upstream
  .mcp.json
  .planning/                   sinh bởi init.md — KHÔNG tồn tại ở upstream, không bao giờ conflict khi merge
  BE/                          clone riêng, .git riêng — thêm tên vào .gitignore (xem placeholder có sẵn)
  FE/                          clone riêng, .git riêng — thêm tên vào .gitignore
```

### Setup lần đầu cho 1 project mới

1. Clone repo `gs-dev` gốc về làm workspace của project → đổi tên remote đó thành `upstream`.
2. Tạo 1 repo rỗng riêng cho project, add làm remote `origin`, push nhánh đầu.
3. Chạy `/gs:init` (agent khác: `@gs-dev/workflows/init.md`) → sinh `.planning/`.
4. Clone các repo code (`BE`, `FE`...) vào làm subfolder của workspace.
5. Điền tên các folder đó vào `.gitignore` (placeholder có sẵn) — tên tuỳ project, không hardcode được ở template gốc.
6. Commit, push lên `origin`. Team clone `origin` (không phải `gs-dev` gốc) để làm việc.

### Nhận cải tiến từ `gs-dev` gốc

```
git fetch upstream
git merge upstream/main    # hoặc rebase, theo convention team
git push origin main
```

Merge sạch vì `.planning/` không tồn tại ở upstream — không bao giờ đụng nhau. Điều kiện giữ sạch: **không sửa trực tiếp file trong `gs-dev/` và `.claude/commands/gs/*.md`** ở workspace của project (lệnh riêng của project đặt **ngoài** thư mục `gs/` — vd `.claude/commands/<project>/` → khác namespace, không bao giờ đụng upstream) — customization riêng project đi qua `.planning/RULES-BE.md`/`RULES-FE.md` (ngoài `gs-dev/`, đúng chỗ đã thiết kế sẵn cho việc này, xem `@gs-dev/workflows/init.md`). Sửa thẳng trong `gs-dev/` tạo local change, dễ conflict ở lần merge sau.

### Ví dụ cụ thể

Project giả định: **"shop"**, gồm 2 repo code có sẵn `shop-be` và `shop-fe`. `<git-host>` là git server thật của team (GitHub/GitLab/Gitea/self-host...).

```bash
# 1. Clone gs-dev gốc, đặt tên workspace theo project, đổi remote gốc thành upstream
git clone <git-host>/tools/gs-dev.git shop-workspace
cd shop-workspace
git remote rename origin upstream

# 2. Tạo repo rỗng "shop-workspace" riêng trên git host, add làm origin, push
git remote add origin <git-host>/shop/shop-workspace.git
git push -u origin main

# 3. Init planning cho project "shop" (chạy qua AI agent, không phải lệnh shell)
#    /gs:init          (agent khác: @gs-dev/workflows/init.md)
#    Init planning for project "shop". Stack: ... Goal: ...
#    → sinh ra .planning/PROJECT.md, ROADMAP.md, STATE.md, CAPABILITIES.md (chưa có phase nào)
#    Repo đã có code sẵn → chạy tiếp /gs:adopt trước khi tạo phase đầu tiên

# 4. Clone 2 repo code vào làm subfolder
git clone <git-host>/shop/shop-be.git shop-be
git clone <git-host>/shop/shop-fe.git shop-fe

# 5. Điền tên 2 folder vào .gitignore (mở file, bỏ dấu # ở 2 dòng ví dụ, sửa đúng tên)
#    BE/  → shop-be/
#    FE/  → shop-fe/

# 6. Commit + push .planning/ vừa sinh
git add .planning .gitignore
git commit -m "init: planning pack cho project shop"
git push origin main
```

Kết quả trên máy:

```
shop-workspace/            (remote origin = shop/shop-workspace, remote upstream = tools/gs-dev)
  gs-dev/
  .claude/commands/
  .mcp.json
  .gitignore                (đã điền: shop-be/, shop-fe/)
  .planning/
    PROJECT.md
    ROADMAP.md
    STATE.md
    CAPABILITIES.md
    capabilities/
      order-list/
        order-list-CAPABILITY.md
    changes/                 (chỉ khi dùng quick-change)
    phases/
      foundation/
        foundation-REQUIREMENTS.md
        foundation-STATE.md
  shop-be/                  (git riêng, remote gốc của nó là shop/shop-be)
  shop-fe/                  (git riêng, remote gốc của nó là shop/shop-fe)
```

Đồng nghiệp khác vào project: chỉ cần `git clone <git-host>/shop/shop-workspace.git`, rồi tự clone `shop-be`/`shop-fe` vào đúng subfolder — không cần biết `tools/gs-dev` gốc trừ khi muốn kéo cải tiến (mục "Nhận cải tiến" trên).

## Sơ đồ

`gs-dev/diagrams/*.html` — mở bằng trình duyệt, không cần cài gì: vào việc & chọn lane, vòng lặp phase đầy đủ nhánh fail, vòng đời quick-change. Xem [diagrams/README.md](./gs-dev/diagrams/README.md).

## Slash command (Claude Code)

Pack có sẵn 11 lệnh `/gs:*` trong `.claude/commands/gs/` — clone/copy workspace về là dùng được, không cài gì thêm. Gõ `/gs` để autocomplete hiện đủ danh sách.

Đặt trong thư mục con `gs/` để namespace theo pack (giống `commands/opsx/` của OpenSpec): workspace về sau thêm bộ lệnh khác thì mỗi bộ một thư mục, không trộn vào nhau và không bao giờ đụng tên.

```
/gs:init                 /gs:plan <phase>              /gs:verify <phase>
/gs:adopt                /gs:review-plan <path>        /gs:change <mô tả>
/gs:explore <phase>      /gs:execute <path>            /gs:archive <slug>…
                         /gs:review-exec <path>        /gs:state <event> <phase>
```

Mỗi lệnh là wrapper mỏng trỏ về đúng workflow trong `gs-dev/workflows/` — không có logic riêng, nên pack vẫn chạy nguyên vẹn với agent khác (Cursor…) qua dạng `@gs-dev/workflows/...`. Bảng ánh xạ đầy đủ: [USER-GUIDE.md](./gs-dev/USER-GUIDE.md) mục Cheat sheet.

`/` là cho **người gõ**; `@` là cho **agent và artifact** (`<execution_context>` trong PLAN, workflow gọi workflow, `Bước tiếp theo` trong `{phase}-STATE.md`). `.planning/` cố ý vẫn ghi dạng `@` để không khoá cứng vào Claude Code.

## Bắt đầu nhanh

Xem [USER-GUIDE.md](./gs-dev/USER-GUIDE.md).
