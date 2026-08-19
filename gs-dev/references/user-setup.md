# User Setup (Setup cho con người)

Cấu hình bên ngoài chỉ con người làm được, dùng cho `user_setup` trong frontmatter PLAN.

## Quy tắc

Chỉ liệt kê những gì agent không tự làm được: đăng ký tài khoản, lấy secret, cấu hình trên dashboard trình duyệt.
Loại trừ: cài đặt, code, file, CLI mà agent tự chạy được.

## Frontmatter

```yaml
user_setup:
  - service: stripe
    why: "Payments cần API key"
    env_vars:
      - name: STRIPE_SECRET_KEY
        source: "Dashboard → API keys → Secret key"
    dashboard_config:
      - task: "Tạo webhook"
        location: "Dashboard → Webhooks"
        details: "URL: https://[domain]/api/webhooks/stripe"
    local_dev:
      - "stripe listen --forward-to localhost:3000/api/webhooks/stripe"
```

Dùng `user_setup: []` khi không có gì.

## File output

`.planning/phases/{phase}/{phase}-USER-SETUP.md`

```markdown
# User Setup — Phase {phase}

## [service]
**Vì sao:** …

### Env vars
- [ ] `NAME` — nguồn: …

### Dashboard
- [ ] …

### Local dev
- [ ] …

### Verify
- [ ] …
```

Link từ SUMMARY khi có.
