# SAIS — Authentication & Password Reset Email Setup

## 1. Security Architecture

- **Password Hashing:** Passwords are hashed using **Argon2id** (`argon2-cffi`) and never stored or returned in plain text.
- **JWT Tokens:** Signed `HS256` tokens (`PyJWT`) separate `access` tokens (`ACCESS_TOKEN_EXPIRE_MINUTES`, default `60`) from `refresh` tokens (`REFRESH_TOKEN_EXPIRE_DAYS`, default `7`, or `30` when **Remember Me** is selected).
- **Secret Handling:** All secrets live exclusively in `.env` on the server and are never bundled into the React frontend.
- **Reset Tokens:** Password reset tokens are generated with `secrets.token_urlsafe(32)`, stored server-side only as `SHA-256` digests, and expire after `PASSWORD_RESET_TOKEN_EXPIRE_MINUTES` (default `30`).

---

## 2. Configuring SMTP for Password Reset Emails

By default in local development (`APP_ENV=development`), if `SMTP_HOST`, `SMTP_USER`, or `SMTP_PASSWORD` are left blank, SAIS skips sending an external email and returns a `development_console` notice so you can test the reset flow locally.

To enable real emails in staging/production, set these variables in `.env`:

```env
APP_ENV=production
FRONTEND_URL=https://your-sais-domain.com
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-smtp-username@example.com
SMTP_PASSWORD=your-app-specific-password
EMAIL_FROM=noreply@your-sais-domain.com
PASSWORD_RESET_TOKEN_EXPIRE_MINUTES=30
```

> **Note:** For Gmail or Google Workspace, generate an **App Password** rather than using your main account password. For transactional scale (SendGrid, AWS SES, Postmark, Resend), use their SMTP relay credentials.
