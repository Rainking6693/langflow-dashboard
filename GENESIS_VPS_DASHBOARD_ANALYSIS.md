# Genesis VPS Dashboard Automation & Revenue Tracking

## Understanding Your Two Systems

You have **TWO separate Genesis systems:**

### System 1: Local Genesis (Claude-Clean-Code-Genesis)
**Location:** `C:\Users\Ben\Desktop\Github\Claude-Clean-Code-Genesis\`
**Dashboard:** Flask-based monitoring dashboard (`dashboard/` folder)
**What I already analyzed:** This is what my previous analysis was about

### System 2: VPS Genesis (Genesis-Rebuild)
**Location (VPS):** Your remote VPS server
**GitHub:** https://github.com/Rainking6693/Genesis-Rebuild/tree/deploy-clean
**Dashboard:** **Next.js + FastAPI** dashboard (`genesis-dashboard/` folder)
**What your VPS coder mentioned:** THIS is what you're asking about!

---

## Genesis-Rebuild Dashboard Stack

### Technology Stack

**Frontend:**
- **Next.js 14** with TypeScript
- **React** components
- **Tailwind CSS** for styling
- **shadcn/ui** component library

**Backend:**
- **FastAPI** (Python 3.12+)
- **Prometheus** integration (metrics at localhost:9090)
- **OpenTelemetry** (OTEL traces)
- **JSONL files** for data storage

**Architecture:**
```
┌─────────────────────────────────────────────┐
│          Next.js Frontend (Port 3000)       │
│  - React Components                         │
│  - Tailwind CSS                             │
│  - Real-time polling (5s refresh)           │
└─────────────────────────────────────────────┘
                    ↓ HTTP
┌─────────────────────────────────────────────┐
│         FastAPI Backend (Port 8000)         │
│  - REST API endpoints                       │
│  - Prometheus scraping                      │
│  - JSONL file reading                       │
│  - OTEL trace collection                    │
└─────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────┐
│              Data Sources                    │
│  - Prometheus (localhost:9090)              │
│  - CaseBank JSONL files                     │
│  - Business generation logs                 │
│  - Genesis agent metrics                    │
└─────────────────────────────────────────────┘
```

### Dashboard Features (Already Built)

**6 Monitoring Views:**
1. **OverviewDashboard** - System-wide metrics
2. **AgentStatusGrid** - Agent performance
3. **HALORoutes** - Routing decisions
4. **CaseBankMemory** - Memory system stats
5. **OTELTraces** - Distributed tracing
6. **HumanApprovals** - Human-in-loop approvals

**Real-time Updates:**
- 5-second polling for live data
- Auto-refresh metrics

---

## Answer 1: Automated Deployment for Genesis VPS Dashboard

### Difficulty: **EASY** ⭐⭐ (2-3 hours)

**Why slightly harder than Langflow:**
- Two components (Frontend + Backend) instead of one
- Need to coordinate both services
- More environment variables

### Current Setup

**Directory Structure:**
```
genesis-dashboard/
├── src/
│   ├── app/              # Next.js pages
│   └── components/       # React components
├── backend/
│   ├── api.py           # FastAPI server
│   └── requirements.txt # Python dependencies
├── next.config.js
├── package.json
├── start-backend.sh
└── start-frontend.sh
```

### Automated Deployment Plan

#### Option A: Sevalla with Docker Compose (RECOMMENDED)

**Step 1: Create Docker Compose Configuration**

**File:** `genesis-dashboard/docker-compose.yml`

```yaml
version: '3.8'

services:
  backend:
    build:
      context: .
      dockerfile: Dockerfile.backend
    ports:
      - "8000:8000"
    environment:
      - PROMETHEUS_URL=http://prometheus:9090
      - GENESIS_BASE_PATH=/data
      - CORS_ORIGINS=http://localhost:3000,https://*.sevalla.app
    volumes:
      - ../logs:/data/logs
      - ../data:/data/data
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    restart: unless-stopped

  frontend:
    build:
      context: .
      dockerfile: Dockerfile.frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://backend:8000
    depends_on:
      - backend
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3000"]
      interval: 30s
      timeout: 10s
      retries: 3
    restart: unless-stopped

  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus-data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
    restart: unless-stopped

volumes:
  prometheus-data:
```

**Step 2: Backend Dockerfile**

**File:** `genesis-dashboard/Dockerfile.backend`

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Copy backend files
COPY backend/ /app/backend/
COPY ../infrastructure/ /app/infrastructure/

# Install dependencies
RUN pip install --no-cache-dir -r backend/requirements.txt

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Start FastAPI
CMD ["uvicorn", "backend.api:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Step 3: Frontend Dockerfile**

**File:** `genesis-dashboard/Dockerfile.frontend`

```dockerfile
FROM node:20-alpine AS builder

WORKDIR /app

# Copy package files
COPY package*.json ./
COPY tsconfig.json ./
COPY next.config.js ./
COPY tailwind.config.ts ./
COPY postcss.config.js ./

# Install dependencies
RUN npm ci

# Copy source code
COPY src/ ./src/
COPY public/ ./public/

# Build Next.js app
RUN npm run build

# Production image
FROM node:20-alpine

WORKDIR /app

# Copy built files
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/package.json ./package.json
COPY --from=builder /app/public ./public

# Expose port
EXPOSE 3000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=90s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://localhost:3000 || exit 1

# Start Next.js
CMD ["npm", "start"]
```

**Step 4: GitHub Actions Workflow**

**File:** `.github/workflows/deploy-genesis-dashboard.yml`

```yaml
name: Deploy Genesis Dashboard to Sevalla

on:
  push:
    branches: [main, deploy-clean]
    paths:
      - 'genesis-dashboard/**'
  workflow_dispatch:

env:
  REGISTRY: ghcr.io
  IMAGE_BACKEND: ${{ github.repository }}/genesis-dashboard-backend
  IMAGE_FRONTEND: ${{ github.repository }}/genesis-dashboard-frontend

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout code
        uses: actions/checkout@v3

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v2

      - name: Log in to GitHub Container Registry
        uses: docker/login-action@v2
        with:
          registry: ${{ env.REGISTRY }}
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - name: Build and push backend image
        uses: docker/build-push-action@v4
        with:
          context: ./genesis-dashboard
          file: ./genesis-dashboard/Dockerfile.backend
          push: true
          tags: |
            ${{ env.REGISTRY }}/${{ env.IMAGE_BACKEND }}:latest
            ${{ env.REGISTRY }}/${{ env.IMAGE_BACKEND }}:${{ github.sha }}
          cache-from: type=gha
          cache-to: type=gha,mode=max

      - name: Build and push frontend image
        uses: docker/build-push-action@v4
        with:
          context: ./genesis-dashboard
          file: ./genesis-dashboard/Dockerfile.frontend
          push: true
          tags: |
            ${{ env.REGISTRY }}/${{ env.IMAGE_FRONTEND }}:latest
            ${{ env.REGISTRY }}/${{ env.IMAGE_FRONTEND }}:${{ github.sha }}
          cache-from: type=gha
          cache-to: type=gha,mode=max

      - name: Deploy to Sevalla
        env:
          SEVALLA_API_KEY: ${{ secrets.SEVALLA_API_KEY }}
          SEVALLA_DASHBOARD_APP_ID: ${{ secrets.SEVALLA_DASHBOARD_APP_ID }}
        run: |
          echo "Triggering Sevalla deployment..."

          curl -X POST \
            "https://api.sevalla.com/v2/applications/$SEVALLA_DASHBOARD_APP_ID/deployments" \
            -H "Authorization: Bearer $SEVALLA_API_KEY" \
            -H "Content-Type: application/json" \
            -H "Accept: application/json"

      - name: Wait for deployment
        run: sleep 60

      - name: Verify deployment
        run: |
          # Add health check verification here
          echo "Deployment triggered successfully"
```

**Step 5: Sevalla Configuration**

**In Sevalla Dashboard:**

1. **Create Application:**
   - Name: `genesis-vps-dashboard`
   - Build Method: Docker Compose
   - Repository: `https://github.com/Rainking6693/Genesis-Rebuild`
   - Branch: `deploy-clean`
   - Docker Compose Path: `genesis-dashboard/docker-compose.yml`

2. **Environment Variables:**
   ```bash
   # Backend
   PROMETHEUS_URL=http://prometheus:9090
   GENESIS_BASE_PATH=/data
   CORS_ORIGINS=https://*.sevalla.app

   # Frontend
   NEXT_PUBLIC_API_URL=https://genesis-dashboard-api.sevalla.app
   NEXT_PUBLIC_POLLING_INTERVAL=5000

   # Optional: LangWatch
   LANGWATCH_API_KEY=sk-lw-ASNB2GzuOH5L8bIHWC6c1dEHuGk4XIoH4BM6ZxIn6cGTSz9x
   ```

3. **Ports:**
   - Frontend: 3000
   - Backend: 8000
   - Prometheus: 9090 (internal only)

**Deployment Time:** 3-5 minutes (multi-container build)

#### Option B: Railway Deployment (Alternative)

Railway has better support for monorepos with multiple services:

**Step 1: Create `railway.toml`**

```toml
[build]
builder = "DOCKERFILE"

[deploy]
startCommand = "docker-compose up"
healthcheckPath = "/"
healthcheckTimeout = 300

[services.backend]
port = 8000

[services.frontend]
port = 3000
```

**Step 2: Deploy**
```bash
railway login
railway init
railway up
```

**Deployment Time:** 4-6 minutes

---

## Answer 2: Revenue/Profit Tracking Integration

### Difficulty: **MEDIUM** ⭐⭐⭐ (6-8 hours)

**What Already Exists in Genesis-Rebuild:**

Looking at the dashboard components, I can see:
- OverviewDashboard (likely has system metrics)
- Business generation logs (in `logs/business_generation/`)
- Prometheus metrics collection

**What's Missing:**
- Revenue tracking per business
- Profit calculations
- Stripe integration
- Success rate calculations

### Integration Plan

#### Phase 1: Backend Revenue API (2-3 hours)

**File:** `genesis-dashboard/backend/revenue_tracker.py` (NEW)

```python
"""
Genesis Revenue Tracking System
Tracks revenue, costs, and profit for Genesis-generated businesses.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime
from pathlib import Path
import json
from typing import Dict, List, Optional

router = APIRouter(prefix="/api/revenue", tags=["revenue"])

class BusinessMetrics(BaseModel):
    business_id: str
    name: str
    created_at: str
    status: str  # active, paused, shutdown
    revenue_monthly: float
    costs_monthly: float
    profit_monthly: float
    quality_score: float
    deployment_url: Optional[str]
    stripe_customer_id: Optional[str]

class SystemMetrics(BaseModel):
    total_revenue: float
    total_costs: float
    total_profit: float
    profit_margin: float
    active_businesses: int
    total_businesses: int
    success_rate: float
    businesses: List[BusinessMetrics]

class RevenueTracker:
    """Tracks revenue for all Genesis businesses."""

    def __init__(self, data_path: Path):
        self.data_path = data_path
        self.db_file = data_path / "revenue_tracking.json"
        self.db_file.parent.mkdir(parents=True, exist_ok=True)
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

    def register_business(self, business_id: str, business_data: Dict):
        """Register a new business."""
        self.data["businesses"][business_id] = {
            "business_id": business_id,
            "name": business_data.get("name"),
            "created_at": datetime.utcnow().isoformat(),
            "status": "active",
            "revenue_monthly": 0.0,
            "costs_monthly": 10.0,  # Default estimated cost
            "profit_monthly": -10.0,
            "quality_score": business_data.get("quality_score", 0),
            "deployment_url": business_data.get("url"),
            "stripe_customer_id": None
        }
        self._save_data()

    def update_revenue(self, business_id: str, revenue: float):
        """Update business revenue."""
        if business_id in self.data["businesses"]:
            business = self.data["businesses"][business_id]
            business["revenue_monthly"] = revenue
            business["profit_monthly"] = revenue - business["costs_monthly"]
            self._save_data()

    def get_system_metrics(self) -> SystemMetrics:
        """Get system-wide revenue metrics."""
        businesses = list(self.data["businesses"].values())
        active = [b for b in businesses if b["status"] == "active"]

        total_revenue = sum(b["revenue_monthly"] for b in active)
        total_costs = sum(b["costs_monthly"] for b in active)
        total_profit = total_revenue - total_costs

        profit_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0.0
        success_rate = sum(1 for b in active if b["profit_monthly"] > 0) / len(active) * 100 if active else 0.0

        return SystemMetrics(
            total_revenue=total_revenue,
            total_costs=total_costs,
            total_profit=total_profit,
            profit_margin=profit_margin,
            active_businesses=len(active),
            total_businesses=len(businesses),
            success_rate=success_rate,
            businesses=[BusinessMetrics(**b) for b in active]
        )

# Initialize tracker
tracker = RevenueTracker(Path("/data"))

@router.get("/metrics", response_model=SystemMetrics)
async def get_revenue_metrics():
    """Get system-wide revenue metrics."""
    return tracker.get_system_metrics()

@router.post("/business/{business_id}/revenue")
async def update_business_revenue(business_id: str, revenue: float):
    """Update revenue for a specific business."""
    tracker.update_revenue(business_id, revenue)
    return {"status": "success", "business_id": business_id, "revenue": revenue}

@router.post("/business/register")
async def register_business(business_data: Dict):
    """Register a new business for tracking."""
    business_id = business_data.get("id")
    if not business_id:
        raise HTTPException(status_code=400, detail="business_id required")

    tracker.register_business(business_id, business_data)
    return {"status": "success", "business_id": business_id}
```

**Update:** `genesis-dashboard/backend/api.py`

```python
# Add this import
from .revenue_tracker import router as revenue_router

# Add this route
app.include_router(revenue_router)
```

#### Phase 2: Frontend Revenue Dashboard (2-3 hours)

**File:** `genesis-dashboard/src/components/RevenueDashboard.tsx` (NEW)

```typescript
'use client'

import { useEffect, useState } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { DollarSign, TrendingUp, Building2, Percent } from 'lucide-react'

interface SystemMetrics {
  total_revenue: number
  total_costs: number
  total_profit: number
  profit_margin: number
  active_businesses: number
  total_businesses: number
  success_rate: number
  businesses: BusinessMetrics[]
}

interface BusinessMetrics {
  business_id: string
  name: string
  revenue_monthly: number
  costs_monthly: number
  profit_monthly: number
  status: string
  quality_score: number
}

export default function RevenueDashboard() {
  const [metrics, setMetrics] = useState<SystemMetrics | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchMetrics = async () => {
      try {
        const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/revenue/metrics`)
        const data = await response.json()
        setMetrics(data)
      } catch (error) {
        console.error('Failed to fetch revenue metrics:', error)
      } finally {
        setLoading(false)
      }
    }

    fetchMetrics()
    const interval = setInterval(fetchMetrics, 30000) // Refresh every 30s

    return () => clearInterval(interval)
  }, [])

  if (loading) {
    return <div className="p-8">Loading revenue data...</div>
  }

  if (!metrics) {
    return <div className="p-8">Failed to load revenue data</div>
  }

  return (
    <div className="space-y-6 p-6">
      <h2 className="text-3xl font-bold">Revenue & Profit Dashboard</h2>

      {/* System-Wide Metrics */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Monthly Revenue</CardTitle>
            <DollarSign className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">${metrics.total_revenue.toFixed(2)}</div>
            <p className="text-xs text-muted-foreground">From {metrics.active_businesses} active businesses</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Monthly Profit</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className={`text-2xl font-bold ${metrics.total_profit >= 0 ? 'text-green-600' : 'text-red-600'}`}>
              ${metrics.total_profit.toFixed(2)}
            </div>
            <p className="text-xs text-muted-foreground">
              {metrics.profit_margin.toFixed(1)}% margin
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Businesses</CardTitle>
            <Building2 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{metrics.active_businesses}</div>
            <p className="text-xs text-muted-foreground">of {metrics.total_businesses} total</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Success Rate</CardTitle>
            <Percent className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{metrics.success_rate.toFixed(1)}%</div>
            <p className="text-xs text-muted-foreground">Profitable businesses</p>
          </CardContent>
        </Card>
      </div>

      {/* Per-Business Breakdown */}
      <Card>
        <CardHeader>
          <CardTitle>Business Breakdown</CardTitle>
          <CardDescription>Revenue and profit by business</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {metrics.businesses.map((business) => (
              <div key={business.business_id} className="flex items-center justify-between border-b pb-4">
                <div>
                  <p className="font-medium">{business.name}</p>
                  <p className="text-sm text-muted-foreground">Quality: {business.quality_score}/100</p>
                </div>
                <div className="text-right">
                  <p className="font-medium">${business.revenue_monthly.toFixed(2)} revenue</p>
                  <p className={`text-sm ${business.profit_monthly >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                    ${business.profit_monthly.toFixed(2)} profit
                  </p>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
```

#### Phase 3: Stripe Integration (2-3 hours)

**Same approach as before** - add Stripe revenue syncing with automated GitHub Actions workflow.

---

## Summary

### Genesis VPS Dashboard Deployment

**Difficulty:** ⭐⭐ EASY (2-3 hours)

**Stack:** Next.js + FastAPI (more complex than Langflow, but still straightforward)

**Approach:**
- Docker Compose for multi-container deployment
- GitHub Actions for automated builds
- Sevalla or Railway for hosting
- Same monitoring as Langflow (LangWatch compatible)

**What I'd build:**
- `Dockerfile.backend` (FastAPI)
- `Dockerfile.frontend` (Next.js)
- `docker-compose.yml`
- `.github/workflows/deploy-genesis-dashboard.yml`
- Sevalla/Railway configuration docs

### Revenue/Profit Tracking

**Difficulty:** ⭐⭐⭐ MEDIUM (6-8 hours)

**Already exists:** Prometheus metrics, business logs, monitoring infrastructure

**What to add:**
1. Backend revenue API (FastAPI router)
2. Revenue tracking database (JSON)
3. Frontend revenue dashboard (React component)
4. Stripe integration (optional)
5. Automated sync workflow

**Metrics you'll get:**
- ✅ System-wide monthly revenue
- ✅ System-wide monthly profit
- ✅ Per-business breakdown
- ✅ Success rate (profitable businesses %)
- ✅ Active business count
- ✅ Profit margin calculation

---

## Total Effort

**Genesis Dashboard Deployment:** 2-3 hours
**Revenue Tracking System:** 6-8 hours
**Combined:** 8-11 hours (1-2 days)

---

## Want Me to Build It?

I can build either or both for the **Genesis-Rebuild VPS dashboard**:

**Option A:** Automated deployment only (2-3 hours)
**Option B:** Revenue tracking only (6-8 hours)
**Option C:** Both! (8-11 hours)

Let me know what you want! 🚀
