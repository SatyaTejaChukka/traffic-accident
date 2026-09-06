# CrashGuard AI: Production Deployment Guide

This guide provides step-by-step instructions to deploy **CrashGuard AI**:
- **Backend API**: Hosted on **Render** (FastAPI, Python 3.11, scikit-learn)
- **Frontend Dashboard**: Hosted globally on **Vercel** (Edge CDN, Cyber-Slate UI)

---

## Architecture Overview

```
                        ┌─────────────────────────────────────────┐
                        │              User Browser               │
                        └──────────────────┬──────────────────────┘
                                           │
                    ┌──────────────────────┴──────────────────────┐
                    │                                             │
                    ▼                                             ▼
        ┌───────────────────────┐                     ┌───────────────────────┐
        │     Vercel Edge       │                     │    Render Web Service │
        │  Frontend Application │  ─── API Calls ───▶ │   FastAPI + ML Model  │
        │    (Static / CDN)     │                     │     (Python 3.11)     │
        └───────────────────────┘                     └───────────────────────┘
```

---

## Part 1: Deploying Backend to Render

### Method A: Using the `render.yaml` Blueprint (Fastest)

1. Push your code to your GitHub repository:
   ```bash
   git add .
   git commit -m "Production ready deployment"
   git push origin main
   ```
2. Log into [Render](https://render.com).
3. In your Render Dashboard, click **New +** ➔ **Blueprint**.
4. Connect your GitHub repository.
5. Render will automatically detect `render.yaml` at the root of the repository:
   - **Service Name**: `traffic-accident-api`
   - **Runtime**: Python 3.11
   - **Build Command**: `pip install -r backend/requirements.txt`
   - **Start Command**: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path**: `/health`
6. Click **Apply**. Render will provision and deploy your service.
7. Once deployed, note your service URL (e.g., `https://traffic-accident-api.onrender.com`).

---

### Method B: Manual Web Service Setup on Render

If you prefer to configure manually via the Render UI:

1. In your Render Dashboard, click **New +** ➔ **Web Service**.
2. Connect your GitHub repository.
3. Configure the service settings:
   - **Name**: `traffic-accident-api`
   - **Region**: Oregon (US West) or your nearest region
   - **Branch**: `main`
   - **Root Directory**: `backend` (or leave empty if using root start command)
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt` (if Root Directory is `backend`) or `pip install -r backend/requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Plan**: `Free`
4. Expand **Advanced Settings**:
   - Add Environment Variable:
     - `PYTHON_VERSION` = `3.11.9`
     - `ALLOWED_ORIGINS` = `*` (or your specific Vercel URL)
   - **Health Check Path**: `/health`
5. Click **Create Web Service**.
6. After the build completes, test your live endpoint in your browser:
   `https://<your-render-subdomain>.onrender.com/health`
   Expected response:
   ```json
   {
     "status": "healthy",
     "model_loaded": true,
     "model_source": "RandomForestClassifier (model.pkl)",
     "uptime_seconds": 12.4
   }
   ```

---

## Part 2: Deploying Frontend to Vercel

The frontend is configured with both root [vercel.json](file:///c:/Users/satya/Desktop/projects/traffic-accident/vercel.json) and [frontend/vercel.json](file:///c:/Users/satya/Desktop/projects/traffic-accident/frontend/vercel.json) for zero-config deployment.

### Option A: Via Vercel Dashboard (Recommended)

1. Log into [Vercel](https://vercel.com).
2. Click **Add New...** ➔ **Project**.
3. Import your GitHub repository.
4. In the configuration screen:
   - **Project Name**: `crashguard-ai` (or your preferred name)
   - **Framework Preset**: `Other`
   - **Root Directory**: Select `frontend` (or leave as `.` root — both work automatically thanks to pre-configured `vercel.json` files).
   - **Environment Variables**: Expand the **Environment Variables** section and add:
     - **Key**: `BACKEND_API_URL` (or `API_URL`)
     - **Value**: `https://<your-render-service>.onrender.com` (your live Render backend URL)
5. Click **Deploy**.
6. Your site will be live worldwide in ~10 seconds at `https://<your-project>.vercel.app`.

---

### Option B: Via Vercel CLI

```bash
# Install Vercel CLI if needed
npm install -g vercel

# From the project root, add your environment variable
vercel env add BACKEND_API_URL production

# Deploy to production
vercel --prod
```

---

## Part 3: How the Frontend Resolves the Backend URL Dynamically

CrashGuard AI contains **zero hardcoded backend URLs**:

1. **Vercel Serverless Function (`GET /api/config`)**:
   - At runtime, the dashboard automatically queries `/api/config`, which reads `process.env.BACKEND_API_URL` configured in your Vercel Project Settings.
2. **Build-Time Injection (`build-env.js`)**:
   - During Vercel's build step, `package.json` runs `build-env.js`, injecting `window.__ENV__.BACKEND_API_URL`.
3. **Localhost Fallback**:
   - When running on `localhost` or `127.0.0.1`, it automatically connects to `http://localhost:8000`.
4. **Interactive In-App Settings**:
   - You can also click the top-right health pill or ⚙️ gear icon at any time to test latency or manually override the endpoint.

---

## Render Free Tier Cold-Start Note

> [!NOTE]
> On Render's Free Tier, services spin down after 15 minutes of inactivity. When a new request arrives, Render takes **30–50 seconds** to wake up the container.
> 
> **CrashGuard AI includes built-in cold-start intelligence:**
> - If an assessment or ping takes > 3.5 seconds, the top alert banner automatically displays:
>   `⏳ Render Free Tier Cold-Start: The backend is spinning up from sleep (~30-45s)...`
> - The client automatically maintains request timeouts up to 45 seconds so your prediction completes smoothly as soon as the server wakes up.

---

## Part 4: Local Development & Verification

To run both services locally:

### 1. Run Automated Test Suite
```bash
pytest backend/tests/test_api.py -v
```
All 7 test cases (root, health, presets, minor scenario, critical scenario, validation, CORS) will run with in-memory `TestClient`.

### 2. Start Backend Locally
```bash
python backend/start_server.py
# Running on http://127.0.0.1:8000
```

### 3. Start Frontend Locally
```bash
cd frontend
python -m http.server 8080
# Open http://localhost:8080 in your browser
```
