# SAIS — Step-by-Step Free Deployment Guide (Vercel + Modal + Neon)

This guide walks through deploying **SMART AGRICULTURE INTELLIGENCE SYSTEM (SAIS)** online for **\$0/month** using:

1. **[Neon](https://neon.tech)** — Free PostgreSQL database (no expiry date, no card required).
2. **[Modal](https://modal.com)** — Free Starter tier (**\$30/month free compute credits every month**), 2 GB RAM container running FastAPI + PyTorch `MobileNetV3` + `Random Forest` + `XGBoost` + `SHAP`, scaling to zero when idle (`\$0/hr`). *(Requires card verification; \$0 charged within the \$30/month free credits.)*
3. **[Vercel](https://vercel.com)** — Free global CDN hosting for the React frontend (no card required).

> **Alternative (Local Docker):** If you run Docker Desktop locally, copy `.env.example` to `.env` and run `docker compose up --build` from `sais/`.

---

## Step 1 — PostgreSQL Database on Neon *(Already Done)*

1. Log in to **[neon.tech](https://neon.tech)** -> open your project -> click **Connect**.
2. Toggle **Connection pooling** **OFF** so Alembic database migrations run on the direct connection string.
3. Click **Show password** to confirm it is visible, then click **Copy snippet** (starts with `postgresql://...` and ends with `?sslmode=require...`). Keep this in Notepad (never share or commit it).

---

## Step 2 — Deploy the Backend + AI Models on Modal

> **Why Modal?** Modal uploads `backend/` and `trained_models/` (including the ~120 MB harvest model) directly from your computer in one command — no GitHub 100 MB file-size headaches and no local Docker installation required.

1. Go to **[modal.com](https://modal.com)** -> sign up (using GitHub or Google) -> verify your account on the **Starter (\$0/mo + \$30 free monthly credits)** plan.
   - *(Tip: In Modal Billing settings, set a spending alert/limit of \$0 overage so you can never accidentally spend past the free \$30/month credits.)*
2. Generate a strong JWT secret in PowerShell (from `C:\Users\anant\.gemini\antigravity\scratch\sais`):
   ```powershell
   .\backend\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
   ```
3. In the Modal dashboard, click **Secrets** -> **Create new secret** -> choose **Custom** -> name it **`sais-secrets`** -> add these keys:
   - `APP_ENV` = `production`
   - `DEBUG` = `false`
   - `DATABASE_URL` = *(paste your Neon direct `postgresql://...` connection string from Step 1)*
   - `JWT_SECRET_KEY` = *(paste the random secret generated above)*
   - `DATA_GOV_IN_API_KEY` = *(your Agmarknet API key from data.gov.in)*
   - `BACKEND_CORS_ORIGINS` = `http://localhost:5173` *(you will add your Vercel URL here in Step 4)*
4. Deploy from your Windows PowerShell terminal:
   ```powershell
   Set-Location C:\Users\anant\.gemini\antigravity\scratch\sais
   .\backend\.venv\Scripts\python.exe -m pip install modal
   .\backend\.venv\Scripts\modal.exe token new
   .\backend\.venv\Scripts\modal.exe deploy deploy/modal_app.py
   ```
5. After ~2–4 minutes, Modal prints your permanent HTTPS URL, for example:
   `https://<your-modal-username>--sais-backend-fastapi-app.modal.run`
6. Open `https://<your-modal-username>--sais-backend-fastapi-app.modal.run/api/v1/health` in your browser and confirm `"status": "ok"` and `"database": "postgresql_connected"`.

---

## Step 3 — Push Frontend Code to GitHub & Deploy on Vercel

1. Push the `sais/` repository to **GitHub** (`.gitignore` already excludes `.env`, raw datasets, and large model files so GitHub pushes stay fast and safe).
2. Log in to **[vercel.com](https://vercel.com)** with GitHub -> **Add New -> Project** -> select your GitHub repo.
3. Configure:
   - **Framework Preset:** `Vite`
   - **Root Directory:** click **Edit** and select `frontend`
   - **Environment Variables:**
     - `VITE_API_BASE_URL` = `https://<your-modal-username>--sais-backend-fastapi-app.modal.run/api/v1`
     - `VITE_APP_NAME` = `SAIS`
4. Click **Deploy**. In ~1 minute Vercel gives you your live HTTPS URL (for example, `https://sais-app.vercel.app`).
   - [vercel.json](file:///C:/Users/anant/.gemini/antigravity/scratch/sais/frontend/vercel.json) is already included so refreshing any React route never returns 404.

---

## Step 4 — Connect CORS Between Vercel & Modal

1. Go back to **Modal -> Secrets -> `sais-secrets`** -> click **Edit**.
2. Add/update:
   - `FRONTEND_URL` = `https://sais-app.vercel.app` *(exact URL from Step 3, no trailing slash)*
   - `BACKEND_CORS_ORIGINS` = `https://sais-app.vercel.app,http://localhost:5173`
3. Re-run `.\backend\.venv\Scripts\modal.exe deploy deploy/modal_app.py` once so the container picks up the updated secret cleanly.

---

## Step 5 — Final Verification Checklist

Open your Vercel URL and confirm:
- [ ] Backend `/api/v1/health` returns `"database": "postgresql_connected"` and all 3 models `true`.
- [ ] Register & log in as a farmer.
- [ ] Add a farm and sync live Open-Meteo weather.
- [ ] Test Crop Recommendation, Weather & Risk, Market Intelligence, Harvest Prediction, and Leaf Disease Detection.
- [ ] Confirm Dashboard AI Insights and charts populate from Neon PostgreSQL records.
