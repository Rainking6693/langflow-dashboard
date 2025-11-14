# Quick Start: Deploy Both Dashboards with Revenue Tracking

## What You're Getting

**2 Complete Systems:**

1. **Genesis VPS Dashboard** (Next.js + FastAPI)
   - Automated Sevalla deployment
   - Real-time revenue/profit tracking
   - Prometheus metrics
   - Full CI/CD pipeline

2. **Langflow Dashboard** (Flask)
   - Revenue tracking integration
   - Simple HTML dashboard
   - Stripe sync

---

## Part 1: Genesis VPS Dashboard (30 Minutes)

### Step 1: Copy Files (5 min)

```bash
# Navigate to Genesis-Rebuild repo
cd path/to/Genesis-Rebuild

# Copy all deployment files
cp -r path/to/GENESIS_VPS_DEPLOYMENT/* genesis-dashboard/

# Move workflow to correct location
mv genesis-dashboard/.github_workflows_deploy-genesis-dashboard.yml .github/workflows/deploy-genesis-dashboard.yml
```

### Step 2: Update Code (5 min)

**File:** `genesis-dashboard/backend/api.py`

Add one line at the end:
```python
from .revenue_tracker import router as revenue_router
app.include_router(revenue_router)
```

**File:** `genesis-dashboard/src/components/Sidebar.tsx`

Add:
```typescript
import { DollarSign } from 'lucide-react'
import RevenueDashboard from './RevenueDashboard'

// In navigation array:
{ icon: DollarSign, label: 'Revenue & Profit', component: 'revenue' }

// In render switch:
case 'revenue': return <RevenueDashboard />
```

### Step 3: Configure Sevalla (10 min)

1. **Create Application:**
   - Go to https://app.sevalla.com
   - Click "New Application"
   - Name: "Genesis VPS Dashboard"
   - Build Method: Docker Compose
   - Repository: `https://github.com/Rainking6693/Genesis-Rebuild`
   - Branch: `deploy-clean`
   - Path: `genesis-dashboard/docker-compose.yml`

2. **Environment Variables:**
   ```
   PROMETHEUS_URL=http://prometheus:9090
   GENESIS_BASE_PATH=/app
   CORS_ORIGINS=https://*.sevalla.app
   NEXT_PUBLIC_API_URL=https://your-app.sevalla.app
   LANGWATCH_API_KEY=sk-lw-ASNB2GzuOH5L8bIHWC6c1dEHuGk4XIoH4BM6ZxIn6cGTSz9x
   ```

3. **Get App ID from URL:**
   ```
   https://app.sevalla.com/applications/YOUR_APP_ID_HERE/overview
   ```

### Step 4: Add GitHub Secrets (5 min)

Go to: `https://github.com/Rainking6693/Genesis-Rebuild/settings/secrets/actions`

Add:
```
SEVALLA_API_KEY: 8e3ba0103501704e7350cf9c7cc34b863b3f363bd1568f5390de16fa7ba98dbc
SEVALLA_DASHBOARD_APP_ID: [from Step 3]
```

### Step 5: Deploy! (5 min)

```bash
git add .
git commit -m "Add Genesis Dashboard automated deployment + revenue tracking"
git push origin deploy-clean
```

**Watch deployment:**
- GitHub Actions: https://github.com/Rainking6693/Genesis-Rebuild/actions
- Sevalla Dashboard: https://app.sevalla.com

**Access your dashboard:**
- URL: `https://your-app.sevalla.app`
- Navigate to "Revenue & Profit" in sidebar

---

## Part 2: Langflow Dashboard (15 Minutes)

### Step 1: Copy Revenue Tracker (3 min)

See `COMPLETE_REVENUE_SYSTEM_GUIDE.md` → Part 2 for the complete `langflow_revenue_tracker.py` code.

Copy it to: `scripts/langflow_revenue_tracker.py`

### Step 2: Update Flask App (2 min)

**File:** Your main Flask app (e.g., `app.py`)

Add:
```python
from scripts.langflow_revenue_tracker import revenue_bp

app.register_blueprint(revenue_bp)
```

### Step 3: Add Revenue Template (5 min)

See `COMPLETE_REVENUE_SYSTEM_GUIDE.md` → Part 2 for the complete `revenue.html` code.

Copy it to: `templates/revenue.html`

### Step 4: Add Route (1 min)

```python
@app.route('/revenue')
def revenue_dashboard():
    return render_template('revenue.html')
```

### Step 5: Test Locally (4 min)

```bash
# Start Flask app
python app.py

# Open browser
http://localhost:5000/revenue

# Test registration
curl -X POST http://localhost:5000/api/revenue/business/register \
  -H "Content-Type: application/json" \
  -d '{"business_id": "test-1", "name": "Test Business", "url": "https://test.com"}'

# Test revenue update
curl -X POST http://localhost:5000/api/revenue/business/test-1/revenue \
  -H "Content-Type: application/json" \
  -d '{"revenue": 100.00}'

# View dashboard
# Refresh http://localhost:5000/revenue
```

---

## Part 3: Stripe Integration (Optional - 20 Minutes)

### Step 1: Get Stripe API Key (5 min)

1. Go to: https://dashboard.stripe.com/apikeys
2. Copy "Secret key" (starts with `sk_test_` or `sk_live_`)

### Step 2: Add to GitHub Secrets (2 min)

Both repos:
```
STRIPE_API_KEY: sk_test_your_key_here
```

### Step 3: Create Stripe Integration File (5 min)

See `COMPLETE_REVENUE_SYSTEM_GUIDE.md` → Part 3 for complete code.

Save to both repos: `stripe_integration.py`

### Step 4: Add Automated Sync Workflow (5 min)

See guide for complete `.github/workflows/sync-stripe-revenue.yml`

This will automatically sync revenue from Stripe daily at midnight.

### Step 5: Manual Sync Test (3 min)

```python
from stripe_integration import StripeRevenueSync
from revenue_tracker import tracker  # or your tracker

sync = StripeRevenueSync()
count = sync.sync_to_tracker(tracker)
print(f"Synced {count} businesses")
```

---

## Testing the System

### Genesis Dashboard

1. **Access Dashboard:**
   ```
   https://your-genesis-app.sevalla.app
   ```

2. **Navigate to Revenue:**
   - Click "Revenue & Profit" in sidebar
   - Should see metrics (all zeros initially)

3. **Register Test Business:**
   ```bash
   curl -X POST https://your-app.sevalla.app/api/revenue/business/register \
     -H "Content-Type: application/json" \
     -d '{
       "business_id": "genesis-test-1",
       "name": "Genesis Test SaaS",
       "type": "saas",
       "quality_score": 85.5,
       "estimated_costs": 15.00
     }'
   ```

4. **Update Revenue:**
   ```bash
   curl -X POST https://your-app.sevalla.app/api/revenue/business/genesis-test-1/revenue \
     -H "Content-Type: application/json" \
     -d '{"revenue": 299.00, "source": "manual"}'
   ```

5. **Refresh Dashboard:**
   - Should see: $299 revenue, $15 costs, $284 profit

### Langflow Dashboard

1. **Access Dashboard:**
   ```
   http://your-langflow-url/revenue
   ```

2. **Register Test Business:**
   ```bash
   curl -X POST http://your-url/api/revenue/business/register \
     -H "Content-Type: application/json" \
     -d '{"business_id": "lf-1", "name": "Langflow Test"}'
   ```

3. **Update Revenue:**
   ```bash
   curl -X POST http://your-url/api/revenue/business/lf-1/revenue \
     -H "Content-Type: application/json" \
     -d '{"revenue": 150.00}'
   ```

---

## API Endpoints Reference

### Both Systems

**Get System Metrics:**
```
GET /api/revenue/metrics
```

**Register Business:**
```
POST /api/revenue/business/register
{
  "business_id": "unique-id",
  "name": "Business Name",
  "type": "saas",  // Genesis only
  "quality_score": 85.0,  // Genesis only
  "estimated_costs": 15.00  // optional
}
```

**Update Revenue:**
```
POST /api/revenue/business/{business_id}/revenue
{
  "revenue": 299.00,
  "source": "manual"  // Genesis only: manual, stripe, analytics
}
```

**Get Business Metrics:**
```
GET /api/revenue/business/{business_id}  // Genesis only
```

**Update Status:**
```
POST /api/revenue/business/{business_id}/status?status=active  // Genesis only
```

**Health Check:**
```
GET /api/revenue/health
```

---

## Troubleshooting

### Genesis Dashboard Won't Build

**Check:**
1. All files copied to correct locations
2. `revenue_tracker.py` is in `backend/` folder
3. `RevenueDashboard.tsx` is in `src/components/` folder
4. Environment variables set in Sevalla

**View logs:**
- GitHub Actions: Check workflow logs
- Sevalla: Deployments → Latest → Logs

### Langflow Dashboard 404 on /api/revenue

**Check:**
1. Blueprint registered: `app.register_blueprint(revenue_bp)`
2. Flask app restarted
3. File `scripts/langflow_revenue_tracker.py` exists

**Test:**
```bash
curl http://localhost:5000/api/revenue/health
# Should return: {"status": "healthy", ...}
```

### No Data Showing

**Check:**
1. Businesses registered via API
2. Revenue updated via API
3. Database file exists: `data/revenue/revenue_tracking.json`

**Manual check:**
```bash
cat data/revenue/revenue_tracking.json
# Should show your businesses
```

---

## Success Criteria

✅ **Genesis Dashboard:**
- Deployed to Sevalla successfully
- Frontend accessible at https://your-app.sevalla.app
- Revenue page shows in sidebar
- Can register businesses via API
- Dashboard displays metrics correctly

✅ **Langflow Dashboard:**
- Revenue page accessible at /revenue
- API endpoints respond
- Can register and update businesses
- Metrics display correctly

✅ **Both:**
- System metrics calculated correctly
- Per-business breakdown shows
- Success rate percentage accurate
- Stripe sync ready (if configured)

---

## What's Next?

### Production Deployment

1. **Replace test Stripe key** with live key
2. **Enable automated Stripe sync** (daily at midnight)
3. **Set up monitoring alerts** (Prometheus/Grafana)
4. **Configure backups** for revenue database

### Enhancements

1. **Time-series data** - Track revenue history over time
2. **Charts/graphs** - Visualize revenue trends
3. **Email reports** - Daily/weekly revenue summaries
4. **Business analytics** - Conversion rates, churn, MRR
5. **Multi-currency** - Support international payments

---

## Files Created Summary

**Genesis VPS:**
- `Dockerfile.backend` - FastAPI container
- `Dockerfile.frontend` - Next.js container
- `docker-compose.yml` - Multi-container orchestration
- `prometheus.yml` - Metrics configuration
- `revenue_tracker.py` - Backend API
- `RevenueDashboard.tsx` - Frontend UI
- `.github/workflows/deploy-genesis-dashboard.yml` - CI/CD

**Langflow:**
- `langflow_revenue_tracker.py` - Backend API
- `revenue.html` - Dashboard UI

**Both:**
- `stripe_integration.py` - Stripe sync
- `.github/workflows/sync-stripe-revenue.yml` - Daily sync

**Total:** 11 files, ~2500 lines of code, fully functional revenue tracking for both dashboards! 🚀

---

**Ready to deploy? Follow Part 1 and Part 2 above!**
