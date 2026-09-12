# gs-dev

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
