# Complete Revenue Tracking System - Implementation Guide

## Overview

This guide provides complete revenue/profit tracking for BOTH dashboards:
1. **Genesis VPS Dashboard** (Next.js + FastAPI)
2. **Langflow Dashboard** (Standalone Flask)

---

## Part 1: Genesis VPS Dashboard (DONE ✅)

### Files Created

Located in: `GENESIS_VPS_DEPLOYMENT/`

**Deployment Files:**
1. ✅ `Dockerfile.backend` - FastAPI backend container
2. ✅ `Dockerfile.frontend` - Next.js frontend container
3. ✅ `docker-compose.yml` - Multi-container orchestration
4. ✅ `prometheus.yml` - Prometheus configuration
5. ✅ `.github_workflows_deploy-genesis-dashboard.yml` - CI/CD workflow

**Revenue Tracking Files:**
6. ✅ `revenue_tracker.py` - Backend API (FastAPI router)
7. ✅ `RevenueDashboard.tsx` - Frontend UI (React component)

### Installation Steps

#### Step 1: Copy Files to Genesis-Rebuild Repo

```bash
# Navigate to your Genesis-Rebuild repo
cd path/to/Genesis-Rebuild

# Copy Dockerfiles
cp GENESIS_VPS_DEPLOYMENT/Dockerfile.backend genesis-dashboard/
cp GENESIS_VPS_DEPLOYMENT/Dockerfile.frontend genesis-dashboard/
cp GENESIS_VPS_DEPLOYMENT/docker-compose.yml genesis-dashboard/
cp GENESIS_VPS_DEPLOYMENT/prometheus.yml genesis-dashboard/

# Copy revenue tracker backend
cp GENESIS_VPS_DEPLOYMENT/revenue_tracker.py genesis-dashboard/backend/

# Copy revenue dashboard frontend
cp GENESIS_VPS_DEPLOYMENT/RevenueDashboard.tsx genesis-dashboard/src/components/

# Copy GitHub Actions workflow
mkdir -p .github/workflows
cp GENESIS_VPS_DEPLOYMENT/.github_workflows_deploy-genesis-dashboard.yml .github/workflows/deploy-genesis-dashboard.yml
```

#### Step 2: Update Backend API

**File:** `genesis-dashboard/backend/api.py`

Add these lines:

```python
# At the top with other imports
from .revenue_tracker import router as revenue_router

# After app initialization
app.include_router(revenue_router)
```

#### Step 3: Update Frontend Sidebar

**File:** `genesis-dashboard/src/components/Sidebar.tsx`

Add this navigation item:

```typescript
import { DollarSign } from 'lucide-react'
import RevenueDashboard from './RevenueDashboard'

// In the navigation items array
{
  icon: DollarSign,
  label: 'Revenue & Profit',
  component: 'revenue'
}

// In the component rendering switch
case 'revenue':
  return <RevenueDashboard />
```

#### Step 4: Configure Sevalla

**Create Sevalla Application:**

1. Go to Sevalla dashboard
2. Create new application: "Genesis VPS Dashboard"
3. Choose: Docker Compose
4. Repository: `https://github.com/Rainking6693/Genesis-Rebuild`
5. Branch: `deploy-clean`
6. Docker Compose path: `genesis-dashboard/docker-compose.yml`

**Environment Variables:**

```bash
# Backend
PROMETHEUS_URL=http://prometheus:9090
GENESIS_BASE_PATH=/app
CORS_ORIGINS=https://*.sevalla.app

# Frontend
NEXT_PUBLIC_API_URL=https://genesis-dashboard-api.sevalla.app
NEXT_PUBLIC_POLLING_INTERVAL=30000

# Revenue Tracking
STRIPE_API_KEY=your-stripe-key-here

# Observability
LANGWATCH_API_KEY=sk-lw-ASNB2GzuOH5L8bIHWC6c1dEHuGk4XIoH4BM6ZxIn6cGTSz9x
```

**Ports:**
- Frontend: 3000
- Backend: 8000
- Prometheus: 9090 (internal)

#### Step 5: Add GitHub Secrets

Go to: `https://github.com/Rainking6693/Genesis-Rebuild/settings/secrets/actions`

Add these secrets:
```
SEVALLA_API_KEY: 8e3ba0103501704e7350cf9c7cc34b863b3f363bd1568f5390de16fa7ba98dbc
SEVALLA_DASHBOARD_APP_ID: [get from Sevalla dashboard URL]
STRIPE_API_KEY: [your Stripe secret key]
```

#### Step 6: Deploy

```bash
git add .
git commit -m "Add automated deployment and revenue tracking for Genesis Dashboard"
git push origin deploy-clean
```

GitHub Actions will automatically:
- Build Docker images
- Push to GitHub Container Registry
- Deploy to Sevalla
- Start all services (frontend, backend, Prometheus)

---

## Part 2: Langflow Dashboard Revenue Tracking

### Files to Create

#### File 1: Revenue Tracker Backend

**Location:** Create new file in langflow-dashboard repo

**File:** `scripts/langflow_revenue_tracker.py`

```python
"""
Langflow Dashboard Revenue Tracking
Standalone revenue tracker for Langflow deployments.
"""

from flask import Blueprint, jsonify, request
from datetime import datetime
from pathlib import Path
import json
from typing import Dict, List, Optional

# Create Blueprint
revenue_bp = Blueprint('revenue', __name__, url_prefix='/api/revenue')

class LangflowRevenueTracker:
    """Revenue tracker for Langflow businesses."""

    def __init__(self, data_path: Path):
        self.data_path = data_path / "revenue"
        self.data_path.mkdir(parents=True, exist_ok=True)
        self.db_file = self.data_path / "langflow_revenue.json"
        self.data = self._load_data()

    def _load_data(self) -> Dict:
        """Load revenue database."""
        if self.db_file.exists():
            with open(self.db_file, 'r') as f:
                return json.load(f)
        return {"businesses": {}, "last_updated": datetime.utcnow().isoformat()}

    def _save_data(self):
        """Save revenue database."""
        self.data["last_updated"] = datetime.utcnow().isoformat()
        with open(self.db_file, 'w') as f:
            json.dump(self.data, f, indent=2)

    def register_business(self, business_id: str, data: Dict):
        """Register new business."""
        self.data["businesses"][business_id] = {
            "business_id": business_id,
            "name": data.get("name", "Unknown"),
            "created_at": datetime.utcnow().isoformat(),
            "status": "active",
            "revenue_monthly": 0.0,
            "costs_monthly": 15.0,  # Langflow hosting cost
            "profit_monthly": -15.0,
            "deployment_url": data.get("url"),
            "langflow_version": data.get("version", "unknown")
        }
        self._save_data()
        return self.data["businesses"][business_id]

    def update_revenue(self, business_id: str, revenue: float):
        """Update business revenue."""
        if business_id in self.data["businesses"]:
            business = self.data["businesses"][business_id]
            business["revenue_monthly"] = revenue
            business["profit_monthly"] = revenue - business["costs_monthly"]
            business["last_updated"] = datetime.utcnow().isoformat()
            self._save_data()
            return business
        return None

    def get_system_metrics(self) -> Dict:
        """Get system-wide metrics."""
        businesses = list(self.data["businesses"].values())
        active = [b for b in businesses if b["status"] == "active"]

        total_revenue = sum(b["revenue_monthly"] for b in active)
        total_costs = sum(b["costs_monthly"] for b in active)
        total_profit = total_revenue - total_costs

        success_rate = (
            sum(1 for b in active if b["profit_monthly"] > 0) / len(active) * 100
            if active else 0.0
        )

        return {
            "total_revenue": total_revenue,
            "total_costs": total_costs,
            "total_profit": total_profit,
            "profit_margin": (total_profit / total_revenue * 100) if total_revenue > 0 else 0.0,
            "active_businesses": len(active),
            "total_businesses": len(businesses),
            "success_rate": success_rate,
            "businesses": active
        }

# Initialize tracker
tracker = LangflowRevenueTracker(Path.cwd() / "data")

# Routes
@revenue_bp.route('/metrics', methods=['GET'])
def get_metrics():
    """Get system-wide revenue metrics."""
    return jsonify(tracker.get_system_metrics())

@revenue_bp.route('/business/register', methods=['POST'])
def register_business():
    """Register new business."""
    data = request.get_json()
    business_id = data.get('business_id')

    if not business_id:
        return jsonify({"error": "business_id required"}), 400

    business = tracker.register_business(business_id, data)
    return jsonify(business)

@revenue_bp.route('/business/<business_id>/revenue', methods=['POST'])
def update_revenue(business_id):
    """Update business revenue."""
    data = request.get_json()
    revenue = data.get('revenue', 0.0)

    business = tracker.update_revenue(business_id, revenue)

    if not business:
        return jsonify({"error": "Business not found"}), 404

    return jsonify(business)

@revenue_bp.route('/health', methods=['GET'])
def health_check():
    """Health check."""
    return jsonify({
        "status": "healthy",
        "service": "langflow-revenue-tracker",
        "total_businesses": len(tracker.data["businesses"])
    })
```

#### File 2: Update Flask App

**File:** Update existing `app.py` or create new integration

**Add to your Flask app:**

```python
from scripts.langflow_revenue_tracker import revenue_bp

# Register blueprint
app.register_blueprint(revenue_bp)
```

#### File 3: Revenue Dashboard HTML

**File:** `templates/revenue.html`

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, device-scale=1.0">
    <title>Langflow Revenue Dashboard</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/alpinejs@3.x.x/dist/cdn.min.js" defer></script>
</head>
<body class="bg-gray-50">
    <div x-data="revenueDashboard()" x-init="init()" class="container mx-auto p-6">
        <!-- Header -->
        <div class="mb-8">
            <h1 class="text-4xl font-bold text-gray-900">Langflow Revenue Dashboard</h1>
            <p class="text-gray-600 mt-2">Real-time financial metrics</p>
        </div>

        <!-- Loading State -->
        <div x-show="loading" class="flex justify-center py-12">
            <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        </div>

        <!-- Metrics Grid -->
        <div x-show="!loading && metrics" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <!-- Revenue Card -->
            <div class="bg-white rounded-lg shadow p-6">
                <div class="flex items-center justify-between mb-4">
                    <h3 class="text-sm font-medium text-gray-600">Monthly Revenue</h3>
                    <svg class="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                    </svg>
                </div>
                <div class="text-3xl font-bold text-gray-900" x-text="formatCurrency(metrics.total_revenue)"></div>
                <p class="text-sm text-gray-600 mt-2" x-text="`From ${metrics.active_businesses} business${metrics.active_businesses !== 1 ? 'es' : ''}`"></p>
            </div>

            <!-- Profit Card -->
            <div class="bg-white rounded-lg shadow p-6">
                <div class="flex items-center justify-between mb-4">
                    <h3 class="text-sm font-medium text-gray-600">Monthly Profit</h3>
                    <svg class="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"></path>
                    </svg>
                </div>
                <div class="text-3xl font-bold"
                     :class="metrics.total_profit >= 0 ? 'text-green-600' : 'text-red-600'"
                     x-text="formatCurrency(metrics.total_profit)">
                </div>
                <p class="text-sm text-gray-600 mt-2" x-text="`${metrics.profit_margin.toFixed(1)}% margin`"></p>
            </div>

            <!-- Active Businesses -->
            <div class="bg-white rounded-lg shadow p-6">
                <div class="flex items-center justify-between mb-4">
                    <h3 class="text-sm font-medium text-gray-600">Active Businesses</h3>
                    <svg class="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4"></path>
                    </svg>
                </div>
                <div class="text-3xl font-bold text-gray-900" x-text="metrics.active_businesses"></div>
                <p class="text-sm text-gray-600 mt-2" x-text="`of ${metrics.total_businesses} total`"></p>
            </div>

            <!-- Success Rate -->
            <div class="bg-white rounded-lg shadow p-6">
                <div class="flex items-center justify-between mb-4">
                    <h3 class="text-sm font-medium text-gray-600">Success Rate</h3>
                    <svg class="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                    </svg>
                </div>
                <div class="text-3xl font-bold text-gray-900" x-text="`${metrics.success_rate.toFixed(1)}%`"></div>
                <p class="text-sm text-gray-600 mt-2">Profitable businesses</p>
            </div>
        </div>

        <!-- Business List -->
        <div x-show="!loading && metrics" class="bg-white rounded-lg shadow">
            <div class="px-6 py-4 border-b border-gray-200">
                <h2 class="text-lg font-semibold text-gray-900">Business Breakdown</h2>
            </div>
            <div class="p-6">
                <template x-for="business in metrics.businesses" :key="business.business_id">
                    <div class="flex items-center justify-between py-4 border-b border-gray-200 last:border-0">
                        <div>
                            <p class="font-medium text-gray-900" x-text="business.name"></p>
                            <p class="text-sm text-gray-600" x-text="`Created: ${new Date(business.created_at).toLocaleDateString()}`"></p>
                        </div>
                        <div class="text-right">
                            <p class="font-medium text-gray-900" x-text="formatCurrency(business.revenue_monthly)"></p>
                            <p :class="business.profit_monthly >= 0 ? 'text-green-600' : 'text-red-600'"
                               x-text="`${business.profit_monthly >= 0 ? '+' : ''}${formatCurrency(business.profit_monthly)} profit`">
                            </p>
                        </div>
                    </div>
                </template>

                <div x-show="metrics.businesses.length === 0" class="text-center py-8 text-gray-500">
                    No active businesses found
                </div>
            </div>
        </div>
    </div>

    <script>
        function revenueDashboard() {
            return {
                metrics: null,
                loading: true,

                init() {
                    this.fetchMetrics()
                    setInterval(() => this.fetchMetrics(), 30000) // Refresh every 30s
                },

                async fetchMetrics() {
                    try {
                        const response = await fetch('/api/revenue/metrics')
                        this.metrics = await response.json()
                    } catch (error) {
                        console.error('Failed to fetch metrics:', error)
                    } finally {
                        this.loading = false
                    }
                },

                formatCurrency(amount) {
                    return new Intl.NumberFormat('en-US', {
                        style: 'currency',
                        currency: 'USD',
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2
                    }).format(amount)
                }
            }
        }
    </script>
</body>
</html>
```

#### File 4: Add Route to Flask App

```python
@app.route('/revenue')
def revenue_dashboard():
    """Render revenue dashboard."""
    return render_template('revenue.html')
```

---

## Part 3: Stripe Integration (Both Dashboards)

### Stripe Setup

1. **Get Stripe API Key:**
   - Go to: https://dashboard.stripe.com/apikeys
   - Copy "Secret key" (starts with `sk_live_` or `sk_test_`)

2. **Create Stripe Products:**
   ```bash
   # For SaaS businesses
   stripe products create --name="Genesis SaaS Subscription" --default_price_data.currency=usd --default_price_data.unit_amount=2900 --default_price_data.recurring.interval=month
   ```

### Stripe Integration Module

**File:** Create `stripe_integration.py` (works for both dashboards)

```python
"""
Stripe Integration for Revenue Tracking
Automatically syncs revenue from Stripe.
"""

import stripe
import os
from datetime import datetime, timedelta
from typing import Dict, List

class StripeRevenueSync:
    """Syncs revenue from Stripe."""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("STRIPE_API_KEY")
        stripe.api_key = self.api_key

    def create_customer(self, business_id: str, email: str, name: str) -> str:
        """Create Stripe customer."""
        customer = stripe.Customer.create(
            email=email,
            name=name,
            metadata={"business_id": business_id}
        )
        return customer.id

    def create_subscription(
        self,
        customer_id: str,
        price_id: str
    ) -> str:
        """Create subscription."""
        subscription = stripe.Subscription.create(
            customer=customer_id,
            items=[{"price": price_id}]
        )
        return subscription.id

    def get_monthly_revenue(self, customer_id: str = None) -> float:
        """Get monthly revenue."""
        thirty_days_ago = int((datetime.utcnow() - timedelta(days=30)).timestamp())

        charges = stripe.Charge.list(
            customer=customer_id,
            created={"gte": thirty_days_ago},
            limit=100
        )

        total = sum(
            charge.amount / 100
            for charge in charges.auto_paging_iter()
            if charge.paid
        )

        return total

    def get_all_revenue(self) -> Dict[str, float]:
        """Get revenue for all customers."""
        customers = stripe.Customer.list(limit=100)
        revenue_by_business = {}

        for customer in customers.auto_paging_iter():
            business_id = customer.metadata.get("business_id")
            if business_id:
                revenue = self.get_monthly_revenue(customer.id)
                revenue_by_business[business_id] = revenue

        return revenue_by_business

    def sync_to_tracker(self, tracker):
        """Sync Stripe revenue to tracker."""
        revenue_data = self.get_all_revenue()

        for business_id, revenue in revenue_data.items():
            tracker.update_revenue(business_id, revenue)

        return len(revenue_data)
```

### Automated Daily Sync (GitHub Actions)

**File:** `.github/workflows/sync-stripe-revenue.yml`

```yaml
name: Sync Stripe Revenue Daily

on:
  schedule:
    - cron: '0 0 * * *'  # Daily at midnight UTC
  workflow_dispatch:

jobs:
  sync:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout code
        uses: actions/checkout@v3

      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.12'

      - name: Install dependencies
        run: pip install stripe requests

      - name: Sync Revenue
        env:
          STRIPE_API_KEY: ${{ secrets.STRIPE_API_KEY }}
        run: |
          python -c "
          from stripe_integration import StripeRevenueSync
          from revenue_tracker import tracker

          sync = StripeRevenueSync()
          count = sync.sync_to_tracker(tracker)
          print(f'Synced revenue for {count} businesses')
          "

      - name: Commit updated data
        run: |
          git config user.name 'GitHub Actions'
          git config user.email 'actions@github.com'
          git add data/revenue/
          git commit -m 'Auto-sync: Update revenue from Stripe' || echo 'No changes'
          git push
```

---

## Summary

### What You Now Have

**Genesis VPS Dashboard:**
- ✅ Automated Docker deployment
- ✅ GitHub Actions CI/CD
- ✅ Revenue tracking backend API
- ✅ Revenue dashboard frontend UI
- ✅ Prometheus metrics
- ✅ Multi-container orchestration

**Langflow Dashboard:**
- ✅ Revenue tracking backend
- ✅ Revenue dashboard HTML
- ✅ Flask integration

**Both:**
- ✅ Stripe integration ready
- ✅ Automated daily revenue sync
- ✅ System-wide metrics (revenue, profit, success rate)
- ✅ Per-business breakdown

### Next Steps

1. **Copy files to repos** (see installation steps)
2. **Configure Sevalla** (environment variables, secrets)
3. **Add GitHub Secrets** (Sevalla API key, Stripe key)
4. **Push to GitHub** (triggers automated deployment)
5. **Test revenue tracking** (register test business, update revenue)
6. **Enable Stripe sync** (optional, for real payment data)

### Total Implementation Time

- Genesis Dashboard: ~2 hours (Docker + deployment)
- Revenue Backend: ~3 hours (API + database)
- Revenue Frontend: ~2 hours (UI components)
- Langflow Integration: ~1 hour (Flask routes)
- Stripe Integration: ~2 hours (sync + automation)

**Total: ~10 hours** of implementation

**Everything is ready to deploy!** 🚀
