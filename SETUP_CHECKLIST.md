# Sevalla Automated Deployment - Setup Checklist

## Complete This Checklist to Enable Automated Deployments

---

## ☑️ Step 1: Get Sevalla Application ID

**Run this PowerShell script:**
```powershell
.\GET_SEVALLA_APP_ID.ps1
```

**Copy the Application ID shown** (looks like: `app-12345678`)

**Status:** ⬜ Not completed

---

## ☑️ Step 2: Configure GitHub Secrets

**Go to:** https://github.com/RAINKING6693/langflow-dashboard/settings/secrets/actions

**Add these 2 secrets:**

### Secret 1: SEVALLA_API_KEY
```
Name:  SEVALLA_API_KEY
Value: 8e3ba0103501704e7350cf9c7cc34b863b3f363bd1568f5390de16fa7ba98dbc
```
**Status:** ⬜ Not completed

### Secret 2: SEVALLA_APP_ID
```
Name:  SEVALLA_APP_ID
Value: [paste the ID from Step 1]
```
**Status:** ⬜ Not completed

---

## ☑️ Step 3: Configure Sevalla Environment Variables

**Go to:** Sevalla Dashboard → Your Application → Environment

**Add these environment variables:**

### Required Variables
```bash
LANGFLOW_DATABASE_URL=sqlite:///./langflow.db
LANGFLOW_HOST=0.0.0.0
LANGFLOW_PORT=7860
LANGFLOW_WORKERS=1
LANGFLOW_LOG_LEVEL=INFO
LANGFLOW_AUTO_LOGIN=false
LANGFLOW_SUPERUSER=admin
LANGFLOW_SUPERUSER_PASSWORD=[create a secure password]
LANGFLOW_REMOVE_API_KEYS=true
LANGFLOW_STORE_ENVIRONMENT_VARIABLES=true
LANGFLOW_SAVE_DB_IN_CONFIG_DIR=true
LANGFLOW_DATABASE_CONNECTION_RETRY=true
LANGFLOW_CACHE_TYPE=memory
LANGFLOW_MCP_COMPOSER_ENABLED=true
```

### Observability (CRITICAL FOR MONITORING)
```bash
LANGWATCH_API_KEY=sk-lw-ASNB2GzuOH5L8bIHWC6c1dEHuGk4XIoH4BM6ZxIn6cGTSz9x
```

**Status:** ⬜ Not completed

---

## ☑️ Step 4: Set Sevalla Start Command

**Go to:** Sevalla Dashboard → Processes → Web process

**Find:** "Custom start command" field

**Enter:**
```bash
python -m langflow run --host 0.0.0.0 --port 7860
```

**Click:** "Update process"

**Status:** ⬜ Not completed

---

## ☑️ Step 5: Configure Sevalla Deployment Method

**Go to:** Sevalla Dashboard → Build Settings

**Choose ONE of these options:**

### Option A: Pre-Built Docker Image (RECOMMENDED - 2-3 minutes)
```
Build Method: Docker Image
Image: langflowai/langflow:latest
Port: 7860
```

### Option B: Build from GitHub (20-30 minutes)
```
Build Method: Git Repository
Repository: https://github.com/RAINKING6693/langflow-dashboard.git
Branch: master
Dockerfile Path: docker/render.Dockerfile
Port: 7860
```

**Status:** ⬜ Not completed

---

## ☑️ Step 6: Push to GitHub (Triggers Automated Deployment)

**Run these commands:**
```powershell
cd "C:\Users\Ben\Desktop\Github\Claude-Clean-Code-Genesis\LANGFLOW GENESIS DASHBOARD"

git add .
git commit -m "Setup automated Sevalla deployment with LangWatch observability"
git push origin master
```

**Status:** ⬜ Not completed

---

## ☑️ Step 7: Monitor Deployment

### GitHub Actions
**Go to:** https://github.com/RAINKING6693/langflow-dashboard/actions

**You should see:**
- ✅ "Deploy to Sevalla" workflow running
- ✅ Deployment triggered
- ✅ Health dashboard generated
- ✅ Artifact uploaded

**Status:** ⬜ Not completed

### Sevalla Dashboard
**Go to:** Sevalla Dashboard → Deployments

**You should see:**
- ⏳ Build in progress (if using GitHub method)
- ⏳ Container starting
- ✅ Health check passed
- ✅ Application running

**Status:** ⬜ Not completed

---

## ☑️ Step 8: Verify Deployment

### Test Application URL
```powershell
# Replace with your actual Sevalla URL
curl https://[your-app].sevalla.app/health_check
```

**Expected:** `{"status":"healthy"}` or similar

**Status:** ⬜ Not completed

### Test LangWatch Integration

**Go to:** https://langwatch.ai/

**Login and verify:**
- ✅ Traces being received
- ✅ Request logs appearing
- ✅ Token usage tracked

**Status:** ⬜ Not completed

### Download Health Dashboard

**Go to:** https://github.com/RAINKING6693/langflow-dashboard/actions

**Steps:**
1. Click latest workflow run
2. Scroll to "Artifacts" section
3. Download "sevalla-dashboard"
4. Extract and open `sevalla-dashboard.html`

**Status:** ⬜ Not completed

---

## ☑️ Step 9: Test Automated Deployments

**Make a small change and push:**
```powershell
# Make a test change
echo "# Test automated deployment" >> README.md

# Commit and push
git add README.md
git commit -m "Test: Verify automated deployment works"
git push origin master
```

**Verify:**
- ✅ GitHub Actions workflow triggered automatically
- ✅ Sevalla redeployed automatically
- ✅ New health dashboard generated
- ✅ Application still accessible

**Status:** ⬜ Not completed

---

## Troubleshooting

### If GitHub Actions workflow fails:

**Check:**
1. Are both secrets (SEVALLA_API_KEY, SEVALLA_APP_ID) added to GitHub?
2. Is the Sevalla API key still valid?
3. Is the Application ID correct?

**View logs:**
- GitHub Actions → Workflow run → View logs

### If Sevalla deployment fails:

**Check:**
1. Is the start command set? (`python -m langflow run --host 0.0.0.0 --port 7860`)
2. Are all environment variables configured?
3. Is the Docker image/Dockerfile path correct?

**View logs:**
- Sevalla Dashboard → Deployments → Latest → Logs

### If LangWatch not receiving data:

**Check:**
1. Is `LANGWATCH_API_KEY` set in Sevalla environment variables?
2. Check Langflow logs for LangWatch connection messages
3. Verify API key at https://langwatch.ai/

---

## Summary

Once all steps are completed (✅), you will have:

✅ **Fully automated CI/CD pipeline**
- Push to GitHub → Automatic Sevalla deployment

✅ **Real-time monitoring**
- Sevalla dashboard (CPU, RAM, logs)
- LangWatch observability (traces, metrics, errors)
- Health dashboard (deployment stats, success rate)

✅ **Zero maintenance**
- GitHub Actions handles deployments
- Health dashboard auto-generated
- Monitoring always active

---

## Quick Reference

### Key URLs
- **GitHub Repo:** https://github.com/RAINKING6693/langflow-dashboard
- **GitHub Actions:** https://github.com/RAINKING6693/langflow-dashboard/actions
- **GitHub Secrets:** https://github.com/RAINKING6693/langflow-dashboard/settings/secrets/actions
- **Sevalla Dashboard:** https://app.sevalla.com
- **LangWatch Dashboard:** https://langwatch.ai

### Key Commands
```powershell
# Get Sevalla App ID
.\GET_SEVALLA_APP_ID.ps1

# Push to GitHub (trigger deployment)
git push origin master

# Generate dashboard locally
python scripts/sevalla_health_dashboard.py

# View dashboard
start reports/sevalla-dashboard.html
```

### Your API Keys
```
SEVALLA_API_KEY: 8e3ba0103501704e7350cf9c7cc34b863b3f363bd1568f5390de16fa7ba98dbc
LANGWATCH_API_KEY: sk-lw-ASNB2GzuOH5L8bIHWC6c1dEHuGk4XIoH4BM6ZxIn6cGTSz9x
```

---

**Print this checklist and mark off each step as you complete it!**
