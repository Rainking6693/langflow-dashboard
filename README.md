# Langflow Dashboard - Automated Sevalla Deployment

Fully automated CI/CD pipeline for Langflow deployment on Sevalla with comprehensive observability.

## 🚀 Quick Start

**👉 Start Here:** Read [`START_HERE.md`](START_HERE.md) for 5-step setup (15 minutes)

## What This Is

This repository contains a **professional automated deployment system** for Langflow Dashboard:

- ✅ **Push to GitHub = Automatic Deployment** (2-3 minutes)
- ✅ **Comprehensive Monitoring** (Sevalla + LangWatch + Health Dashboard)
- ✅ **Zero Manual Work** (fully automated CI/CD pipeline)
- ✅ **Complete Observability** (request traces, tool analytics, error tracking)

## System Architecture

```
Push to GitHub
    ↓
GitHub Actions (automated)
    ↓
Sevalla Deployment (2-3 min)
    ↓
LangWatch Monitoring (automatic)
    ↓
Health Dashboard (generated)
    ↓
✅ Done!
```

## Documentation

### Start Here (Pick One)
- **[START_HERE.md](START_HERE.md)** - 5-minute quick start guide ⭐ **RECOMMENDED**
- **[AUTOMATION_README.md](AUTOMATION_README.md)** - Simple explanation of everything
- **[SETUP_CHECKLIST.md](SETUP_CHECKLIST.md)** - Interactive step-by-step checklist

### Technical Documentation
- **[SEVALLA_AUTOMATED_DEPLOYMENT.md](SEVALLA_AUTOMATED_DEPLOYMENT.md)** - Complete technical guide
- **[DEPLOYMENT_SYSTEM_SUMMARY.md](DEPLOYMENT_SYSTEM_SUMMARY.md)** - System architecture reference

### Troubleshooting
- **[FIX_CRASH.md](FIX_CRASH.md)** - Fixes "web process keeps crashing" issue

## What's Included

### 1. GitHub Actions Workflow
**File:** `.github/workflows/sevalla-deploy.yml`

Automatically triggers on every push to:
- Deploy to Sevalla via API
- Generate health dashboard
- Upload dashboard artifact

### 2. Health Dashboard Generator
**File:** `scripts/sevalla_health_dashboard.py`

Python script that:
- Connects to Sevalla API
- Fetches deployment metrics
- Calculates success rate and duration
- Extracts error logs
- Generates beautiful HTML report

### 3. Helper Scripts
**File:** `GET_SEVALLA_APP_ID.ps1`

PowerShell script to fetch your Sevalla application ID.

## Setup (5 Steps)

### Step 1: Get Sevalla App ID
Look at your Sevalla dashboard URL:
```
https://app.sevalla.com/applications/YOUR_APP_ID/overview
```

### Step 2: Add GitHub Secrets
Go to: `Settings → Secrets and variables → Actions`

Add:
- `SEVALLA_API_KEY` = `8e3ba0103501704e7350cf9c7cc34b863b3f363bd1568f5390de16fa7ba98dbc`
- `SEVALLA_APP_ID` = [your app ID from Step 1]

### Step 3: Fix Crashing Issue
In Sevalla Dashboard:
- Go to: `Processes → Web process → Custom start command`
- Enter: `python -m langflow run --host 0.0.0.0 --port 7860`
- Click: "Update process"

### Step 4: Add Environment Variables
In Sevalla Dashboard → Environment, add:
```bash
LANGFLOW_DATABASE_URL=sqlite:///./langflow.db
LANGFLOW_HOST=0.0.0.0
LANGFLOW_PORT=7860
LANGFLOW_AUTO_LOGIN=false
LANGFLOW_SUPERUSER=admin
LANGFLOW_SUPERUSER_PASSWORD=[your-password]
LANGWATCH_API_KEY=sk-lw-ASNB2GzuOH5L8bIHWC6c1dEHuGk4XIoH4BM6ZxIn6cGTSz9x
# ... (see documentation for full list)
```

### Step 5: Push to GitHub
```bash
git push origin main
```

**That's it!** GitHub Actions will automatically deploy to Sevalla.

## Monitoring

### Layer 1: Sevalla Dashboard
- Platform metrics (CPU, RAM, logs)
- Deployment history
- Health checks

### Layer 2: LangWatch
- Request tracing
- Tool call analytics
- Token usage tracking
- Error monitoring

### Layer 3: Health Dashboard
- Deployment success rate
- Average deployment time
- Recent errors
- LangWatch integration status

## Usage

### Deploy to Sevalla
```bash
git add .
git commit -m "Your changes"
git push origin main
```

GitHub Actions automatically:
1. Triggers Sevalla deployment
2. Generates health dashboard
3. Uploads dashboard artifact

### Generate Dashboard Locally
```powershell
# Set environment variables
$env:SEVALLA_API_KEY = "8e3ba0103501704e7350cf9c7cc34b863b3f363bd1568f5390de16fa7ba98dbc"
$env:SEVALLA_APP_ID = "[your-app-id]"

# Generate dashboard
python scripts/sevalla_health_dashboard.py

# View dashboard
start reports/sevalla-dashboard.html
```

### Get Sevalla App ID
```powershell
.\GET_SEVALLA_APP_ID.ps1
```

## Troubleshooting

### Web Process Crashing?
Add start command in Sevalla:
```
python -m langflow run --host 0.0.0.0 --port 7860
```

See: [FIX_CRASH.md](FIX_CRASH.md)

### GitHub Actions Failing?
Check that both secrets are added:
- `SEVALLA_API_KEY`
- `SEVALLA_APP_ID`

### LangWatch Not Working?
Verify `LANGWATCH_API_KEY` is in Sevalla environment variables.

## Key URLs

- **GitHub Actions:** https://github.com/Rainking6693/langflow-dashboard/actions
- **GitHub Secrets:** https://github.com/Rainking6693/langflow-dashboard/settings/secrets/actions
- **Sevalla Dashboard:** https://app.sevalla.com
- **LangWatch Dashboard:** https://langwatch.ai

## Features

✅ **Automated Deployments** - Push = Deploy (no manual work)
✅ **Fast Deployments** - 2-3 minutes (using pre-built Docker image)
✅ **Zero-Downtime** - Health checks prevent bad deploys
✅ **Comprehensive Monitoring** - 3-layer observability stack
✅ **Error Tracking** - Automatic error extraction and reporting
✅ **Health Dashboard** - Generated metrics and analytics
✅ **LangWatch Integration** - Request tracing and tool analytics

## Cost

- **Sevalla:** $7-20/month (depending on pod size)
- **LangWatch:** Free tier (50K traces/month) or $29/month (1M traces)
- **GitHub Actions:** Free (2,000 minutes/month)

**Total:** $7-49/month for fully automated deployment with monitoring

## Support

See documentation in order:
1. [START_HERE.md](START_HERE.md) - Quick start
2. [AUTOMATION_README.md](AUTOMATION_README.md) - Simple explanations
3. [SETUP_CHECKLIST.md](SETUP_CHECKLIST.md) - Step-by-step checklist
4. [SEVALLA_AUTOMATED_DEPLOYMENT.md](SEVALLA_AUTOMATED_DEPLOYMENT.md) - Complete guide

## License

This deployment system is provided as-is for use with Langflow Dashboard.

---

**🚀 Ready to get started? Read [START_HERE.md](START_HERE.md) for 5-step setup!**
