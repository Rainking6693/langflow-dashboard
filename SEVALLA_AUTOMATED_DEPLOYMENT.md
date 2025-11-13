# Sevalla Automated Deployment Guide

## Overview

This guide sets up a **fully automated CI/CD pipeline** for Langflow Dashboard deployment on Sevalla using:

1. **GitHub Actions** - Automated deployments on every push
2. **Sevalla API** - Direct deployment control
3. **LangWatch Observability** - Real-time monitoring and tracing
4. **Health Dashboard** - Generated metrics and status reports

---

## Architecture

```
GitHub Push (main/master)
    ↓
GitHub Actions Workflow Triggered
    ↓
[Deploy to Sevalla via API]
    ↓
[Generate Health Dashboard]
    ↓
[Upload Dashboard Artifact]
    ↓
✅ Deployment Complete + Monitoring Active
```

---

## Prerequisites

1. **Sevalla Account** with application created
2. **GitHub Repository** (already set up: `RAINKING6693/langflow-dashboard`)
3. **Sevalla API Key** (you have: `8e3ba0103501704e7350cf9c7cc34b863b3f363bd1568f5390de16fa7ba98dbc`)
4. **LangWatch API Key** (you have: `sk-lw-ASNB2GzuOH5L8bIHWC6c1dEHuGk4XIoH4BM6ZxIn6cGTSz9x`)

---

## Step 1: Configure GitHub Secrets

Add these secrets to your GitHub repository:

### Go to: `https://github.com/RAINKING6693/langflow-dashboard/settings/secrets/actions`

**Required Secrets:**

1. **SEVALLA_API_KEY**
   ```
   8e3ba0103501704e7350cf9c7cc34b863b3f363bd1568f5390de16fa7ba98dbc
   ```

2. **SEVALLA_APP_ID**
   ```
   Get this from Sevalla dashboard:
   - Go to your application
   - Look in the URL: https://app.sevalla.com/applications/[APP_ID]/overview
   - Copy the APP_ID
   ```

3. **LANGWATCH_API_KEY** (optional, for observability)
   ```
   sk-lw-ASNB2GzuOH5L8bIHWC6c1dEHuGk4XIoH4BM6ZxIn6cGTSz9x
   ```

---

## Step 2: Get Your Sevalla App ID

**Option 1: From Sevalla Dashboard URL**
```
URL: https://app.sevalla.com/applications/YOUR_APP_ID_HERE/overview
                                           ^^^^^^^^^^^^^^^^^^^
                                           Copy this part
```

**Option 2: Using API**
```powershell
# Run this PowerShell script:
$API_KEY = "8e3ba0103501704e7350cf9c7cc34b863b3f363bd1568f5390de16fa7ba98dbc"

$response = Invoke-RestMethod -Uri "https://api.sevalla.com/v2/applications" `
    -Headers @{
        "Authorization" = "Bearer $API_KEY"
        "Accept" = "application/json"
    }

# Show all applications and their IDs
$response.data | ForEach-Object {
    Write-Host "App Name: $($_.attributes.name)"
    Write-Host "App ID: $($_.id)"
    Write-Host "---"
}
```

---

## Step 3: Configure Sevalla Application Environment Variables

In Sevalla dashboard, add these environment variables to your application:

### Core Langflow Configuration
```bash
# Database
LANGFLOW_DATABASE_URL=sqlite:///./langflow.db

# Server
LANGFLOW_HOST=0.0.0.0
LANGFLOW_PORT=7860

# Workers (adjust based on pod size)
LANGFLOW_WORKERS=1

# Logging
LANGFLOW_LOG_LEVEL=INFO

# Authentication
LANGFLOW_AUTO_LOGIN=false
LANGFLOW_SUPERUSER=admin
LANGFLOW_SUPERUSER_PASSWORD=your-secure-password-here

# Security
LANGFLOW_REMOVE_API_KEYS=true
LANGFLOW_STORE_ENVIRONMENT_VARIABLES=true

# Storage
LANGFLOW_SAVE_DB_IN_CONFIG_DIR=true
LANGFLOW_DATABASE_CONNECTION_RETRY=true

# Caching
LANGFLOW_CACHE_TYPE=memory

# Features
LANGFLOW_MCP_COMPOSER_ENABLED=true
```

### LangWatch Observability (CRITICAL)
```bash
LANGWATCH_API_KEY=sk-lw-ASNB2GzuOH5L8bIHWC6c1dEHuGk4XIoH4BM6ZxIn6cGTSz9x
```

**Once this key is added, Langflow will automatically:**
- Send traces to LangWatch
- Log tool calls and timings
- Track token usage
- Monitor errors and exceptions

---

## Step 4: Configure Sevalla Deployment Settings

### Docker Image Configuration

In Sevalla dashboard → Application → Build Settings:

**Option 1: Use Pre-Built Image (RECOMMENDED - 2-3 minutes)**
```
Build Method: Docker Image
Image: langflowai/langflow:latest
Port: 7860
```

**Option 2: Build from GitHub (20-30 minutes)**
```
Build Method: Git Repository
Repository: https://github.com/RAINKING6693/langflow-dashboard.git
Branch: main (or master)
Dockerfile Path: docker/render.Dockerfile
Port: 7860
```

### Start Command (CRITICAL)

In Sevalla dashboard → Processes → Web process → Custom start command:

```bash
python -m langflow run --host 0.0.0.0 --port 7860
```

**Without this command, the container will crash immediately!**

### Health Check

```
Health Check Path: /health_check
Health Check Timeout: 300 seconds
```

---

## Step 5: Push to GitHub to Trigger Deployment

The GitHub Actions workflow (`.github/workflows/sevalla-deploy.yml`) will automatically trigger on:

- Push to `main` branch
- Push to `master` branch
- Manual workflow dispatch

**To trigger deployment:**

```bash
cd "C:\Users\Ben\Desktop\Github\Claude-Clean-Code-Genesis\LANGFLOW GENESIS DASHBOARD"

git add .
git commit -m "Setup automated Sevalla deployment"
git push origin master  # or main, depending on your branch
```

---

## Step 6: Monitor Deployment

### GitHub Actions

Watch the deployment progress:
```
https://github.com/RAINKING6693/langflow-dashboard/actions
```

You'll see:
- ✅ Checkout code
- ✅ Trigger Sevalla deployment
- ✅ Generate health dashboard
- ✅ Upload dashboard artifact

### Sevalla Dashboard

Monitor in real-time:
```
https://app.sevalla.com/applications/YOUR_APP_ID/deployments
```

You'll see:
- Build logs (if building from source)
- Runtime logs
- Deployment status
- Health checks

### LangWatch Dashboard

View observability data:
```
https://langwatch.ai/
```

Login with your account to see:
- Request traces
- Tool call analytics
- Token usage
- Error rates

---

## Step 7: View Health Dashboard

After each deployment, GitHub Actions generates a health dashboard:

1. Go to: `https://github.com/RAINKING6693/langflow-dashboard/actions`
2. Click on the latest workflow run
3. Scroll to "Artifacts" section
4. Download `sevalla-dashboard`
5. Open `sevalla-dashboard.html` in your browser

**Dashboard includes:**
- Application status
- Deployment success rate
- Average deployment time
- Recent errors
- LangWatch integration status

---

## How the Automation Works

### GitHub Actions Workflow

**File:** `.github/workflows/sevalla-deploy.yml`

**On every push:**

1. **Trigger Sevalla Deployment**
   - Calls Sevalla API to redeploy application
   - Waits for deployment to start
   - Fetches deployment status

2. **Generate Health Dashboard**
   - Runs `scripts/sevalla_health_dashboard.py`
   - Fetches metrics from Sevalla API
   - Generates HTML report

3. **Upload Dashboard Artifact**
   - Makes dashboard available for download
   - Retained for 30 days

4. **Create Deployment Summary**
   - Shows key metrics in GitHub Actions summary

### Health Dashboard Script

**File:** `scripts/sevalla_health_dashboard.py`

**Features:**
- Fetches all applications from Sevalla API
- Retrieves deployment history
- Calculates success rate and average duration
- Extracts error logs from failed deployments
- Checks LangWatch integration status
- Generates beautiful HTML dashboard

---

## Testing the Pipeline

### Manual Deployment Trigger

You can manually trigger deployment from GitHub:

1. Go to: `https://github.com/RAINKING6693/langflow-dashboard/actions`
2. Click "Deploy to Sevalla" workflow
3. Click "Run workflow" button
4. Select branch (main/master)
5. Click green "Run workflow" button

### Local Health Dashboard Generation

Test the dashboard script locally:

```powershell
cd "C:\Users\Ben\Desktop\Github\Claude-Clean-Code-Genesis\LANGFLOW GENESIS DASHBOARD"

# Set environment variables
$env:SEVALLA_API_KEY = "8e3ba0103501704e7350cf9c7cc34b863b3f363bd1568f5390de16fa7ba98dbc"
$env:SEVALLA_APP_ID = "your-app-id-here"

# Run dashboard generator
python scripts/sevalla_health_dashboard.py

# Open generated dashboard
start reports/sevalla-dashboard.html
```

---

## Troubleshooting

### Problem: GitHub Actions workflow fails with "SEVALLA_APP_ID not set"

**Solution:** Add `SEVALLA_APP_ID` secret to GitHub repository:
1. Get your app ID from Sevalla dashboard URL
2. Go to GitHub repo → Settings → Secrets and variables → Actions
3. Add new repository secret: `SEVALLA_APP_ID` = `your-app-id`

### Problem: Sevalla deployment triggered but fails

**Check:**
1. Sevalla dashboard → Application → Deployments → Logs
2. Look for errors in runtime logs
3. Verify start command is set: `python -m langflow run --host 0.0.0.0 --port 7860`

### Problem: LangWatch not receiving data

**Solution:**
1. Verify `LANGWATCH_API_KEY` is set in Sevalla environment variables
2. Check Langflow logs for LangWatch connection messages
3. Test API key at https://langwatch.ai/

### Problem: Dashboard shows "No applications found"

**Possible causes:**
1. Sevalla API key is invalid
2. API endpoint has changed
3. Network connectivity issue

**Solution:**
```powershell
# Test API connection
$API_KEY = "8e3ba0103501704e7350cf9c7cc34b863b3f363bd1568f5390de16fa7ba98dbc"

Invoke-RestMethod -Uri "https://api.sevalla.com/v2/applications" `
    -Headers @{
        "Authorization" = "Bearer $API_KEY"
        "Accept" = "application/json"
    }
```

---

## Monitoring Stack Overview

### Layer 1: Sevalla Built-In Monitoring
- **CPU/RAM usage** charts
- **Request logs** (access, errors)
- **Deployment history**
- **Health check status**
- **Zero-downtime deploys**

### Layer 2: LangWatch Observability
- **Distributed tracing** (request flows)
- **Tool call analytics** (timing, failures)
- **Token usage tracking** (costs)
- **Error monitoring** (exceptions, stack traces)
- **Structured logging** (searchable)

### Layer 3: Health Dashboard
- **Deployment metrics** (success rate, duration)
- **Application status** (running, deploying, failed)
- **Recent errors** (from logs)
- **LangWatch integration** (enabled/disabled)

---

## Cost Optimization

### Sevalla Pods

Choose pod size based on expected load:

- **Starter (Free):** 0.5 vCPU, 512 MB RAM → Good for testing
- **Basic ($7/mo):** 1 vCPU, 1 GB RAM → Good for low traffic
- **Standard ($20/mo):** 2 vCPU, 2 GB RAM → Good for production

### Langflow Workers

Adjust `LANGFLOW_WORKERS` based on pod size:

```bash
# Starter/Basic pods
LANGFLOW_WORKERS=1

# Standard pods
LANGFLOW_WORKERS=2

# Pro pods
LANGFLOW_WORKERS=4
```

### LangWatch

Free tier includes:
- 50K traces/month
- 30 days retention
- Unlimited projects

Paid tier ($29/mo):
- 1M traces/month
- 90 days retention
- Advanced analytics

---

## Next Steps

1. **Add GitHub Secrets** (SEVALLA_API_KEY, SEVALLA_APP_ID)
2. **Get Sevalla App ID** (from dashboard or API)
3. **Configure Sevalla Environment Variables** (including LANGWATCH_API_KEY)
4. **Set Start Command** (python -m langflow run --host 0.0.0.0 --port 7860)
5. **Push to GitHub** (triggers automated deployment)
6. **Monitor Deployment** (GitHub Actions + Sevalla dashboard)
7. **View Health Dashboard** (download artifact from GitHub Actions)
8. **Check LangWatch** (verify traces are being received)

---

## Quick Reference

### Key Files
- `.github/workflows/sevalla-deploy.yml` - GitHub Actions workflow
- `scripts/sevalla_health_dashboard.py` - Dashboard generator
- `docker/render.Dockerfile` - Langflow Dockerfile (if building from source)

### Key URLs
- **GitHub Repo:** https://github.com/RAINKING6693/langflow-dashboard
- **GitHub Actions:** https://github.com/RAINKING6693/langflow-dashboard/actions
- **Sevalla Dashboard:** https://app.sevalla.com
- **LangWatch Dashboard:** https://langwatch.ai

### Key Commands

```powershell
# Trigger deployment
git push origin master

# Generate dashboard locally
python scripts/sevalla_health_dashboard.py

# View dashboard
start reports/sevalla-dashboard.html

# Test Sevalla API
$API_KEY = "8e3ba0103501704e7350cf9c7cc34b863b3f363bd1568f5390de16fa7ba98dbc"
Invoke-RestMethod -Uri "https://api.sevalla.com/v2/applications" `
    -Headers @{"Authorization" = "Bearer $API_KEY"; "Accept" = "application/json"}
```

---

## Summary

You now have a **fully automated deployment pipeline** with:

✅ **Continuous Deployment** - Every push to GitHub triggers Sevalla redeploy
✅ **Health Monitoring** - Automated dashboard generation with metrics
✅ **Observability** - LangWatch integration for deep tracing
✅ **Zero Maintenance** - GitHub Actions handles everything automatically

**No more manual deployments, no more guessing if things are working!**
