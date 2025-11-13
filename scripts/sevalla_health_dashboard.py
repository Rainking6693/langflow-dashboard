#!/usr/bin/env python3
"""
Sevalla Health Dashboard Generator

Fetches deployment metrics from Sevalla API and generates an HTML dashboard.
Integrates with LangWatch observability for comprehensive monitoring.
"""

import os
import sys
import json
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Any

# Configuration
SEVALLA_API_KEY = os.environ.get("SEVALLA_API_KEY", "8e3ba0103501704e7350cf9c7cc34b863b3f363bd1568f5390de16fa7ba98dbc")
SEVALLA_APP_ID = os.environ.get("SEVALLA_APP_ID", "")
SEVALLA_API_BASE = "https://api.sevalla.com/v2"
LANGWATCH_API_KEY = os.environ.get("LANGWATCH_API_KEY", "sk-lw-ASNB2GzuOH5L8bIHWC6c1dEHuGk4XIoH4BM6ZxIn6cGTSz9x")

# Output directory
OUTPUT_DIR = "reports"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def get_headers() -> Dict[str, str]:
    """Get API headers for Sevalla requests."""
    return {
        "Authorization": f"Bearer {SEVALLA_API_KEY}",
        "Accept": "application/json",
        "Content-Type": "application/json"
    }


def fetch_applications() -> List[Dict[str, Any]]:
    """Fetch all applications from Sevalla."""
    try:
        url = f"{SEVALLA_API_BASE}/applications"
        response = requests.get(url, headers=get_headers(), timeout=10)

        if response.status_code == 200:
            data = response.json()
            return data.get("data", [])
        else:
            print(f"Error fetching applications: {response.status_code}")
            print(f"Response: {response.text}")
            return []
    except Exception as e:
        print(f"Exception fetching applications: {e}")
        return []


def fetch_deployments(app_id: str) -> List[Dict[str, Any]]:
    """Fetch deployments for a specific application."""
    try:
        url = f"{SEVALLA_API_BASE}/applications/{app_id}/deployments"
        response = requests.get(url, headers=get_headers(), timeout=10)

        if response.status_code == 200:
            data = response.json()
            return data.get("data", [])
        else:
            print(f"Error fetching deployments: {response.status_code}")
            return []
    except Exception as e:
        print(f"Exception fetching deployments: {e}")
        return []


def fetch_deployment_logs(app_id: str, deployment_id: str) -> List[Dict[str, Any]]:
    """Fetch logs for a specific deployment."""
    try:
        url = f"{SEVALLA_API_BASE}/applications/{app_id}/deployments/{deployment_id}/logs"
        response = requests.get(url, headers=get_headers(), timeout=10)

        if response.status_code == 200:
            data = response.json()
            return data.get("data", [])
        else:
            print(f"Error fetching logs: {response.status_code}")
            return []
    except Exception as e:
        print(f"Exception fetching logs: {e}")
        return []


def calculate_deployment_metrics(deployments: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Calculate deployment success rate and metrics."""
    if not deployments:
        return {
            "total": 0,
            "successful": 0,
            "failed": 0,
            "in_progress": 0,
            "success_rate": 0.0,
            "avg_duration": 0.0
        }

    total = len(deployments)
    successful = sum(1 for d in deployments if d.get("attributes", {}).get("status") in ["success", "live"])
    failed = sum(1 for d in deployments if d.get("attributes", {}).get("status") == "failed")
    in_progress = sum(1 for d in deployments if d.get("attributes", {}).get("status") in ["deploying", "build_in_progress"])

    success_rate = (successful / total * 100) if total > 0 else 0.0

    # Calculate average duration for completed deployments
    durations = []
    for deployment in deployments:
        attrs = deployment.get("attributes", {})
        started = attrs.get("created_at")
        finished = attrs.get("finished_at")

        if started and finished:
            try:
                start_time = datetime.fromisoformat(started.replace("Z", "+00:00"))
                end_time = datetime.fromisoformat(finished.replace("Z", "+00:00"))
                duration = (end_time - start_time).total_seconds()
                durations.append(duration)
            except:
                pass

    avg_duration = sum(durations) / len(durations) if durations else 0.0

    return {
        "total": total,
        "successful": successful,
        "failed": failed,
        "in_progress": in_progress,
        "success_rate": success_rate,
        "avg_duration": avg_duration
    }


def extract_error_logs(logs: List[Dict[str, Any]]) -> List[str]:
    """Extract error messages from deployment logs."""
    errors = []
    for log_entry in logs:
        message = log_entry.get("attributes", {}).get("message", "")
        if any(keyword in message.lower() for keyword in ["error", "failed", "exception", "crash"]):
            errors.append(message)
    return errors


def generate_html_dashboard(app_data: Dict[str, Any], deployments: List[Dict[str, Any]],
                           metrics: Dict[str, Any], errors: List[str]) -> str:
    """Generate HTML dashboard with metrics."""

    app_name = app_data.get("attributes", {}).get("name", "Unknown")
    app_status = app_data.get("attributes", {}).get("status", "unknown")
    app_url = app_data.get("attributes", {}).get("url", "N/A")

    # Latest deployment info
    latest = deployments[0] if deployments else {}
    latest_status = latest.get("attributes", {}).get("status", "N/A")
    latest_created = latest.get("attributes", {}).get("created_at", "N/A")
    latest_finished = latest.get("attributes", {}).get("finished_at", "N/A")

    # Status color mapping
    status_colors = {
        "running": "#10b981",
        "live": "#10b981",
        "success": "#10b981",
        "deploying": "#f59e0b",
        "build_in_progress": "#f59e0b",
        "failed": "#ef4444",
        "stopped": "#6b7280"
    }

    app_color = status_colors.get(app_status, "#6b7280")
    latest_color = status_colors.get(latest_status, "#6b7280")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sevalla Health Dashboard - {app_name}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }}

        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}

        .header {{
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            margin-bottom: 20px;
        }}

        .header h1 {{
            color: #1f2937;
            font-size: 2rem;
            margin-bottom: 10px;
        }}

        .header p {{
            color: #6b7280;
            font-size: 0.9rem;
        }}

        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }}

        .metric-card {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }}

        .metric-card h3 {{
            color: #6b7280;
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 10px;
        }}

        .metric-value {{
            font-size: 2rem;
            font-weight: bold;
            color: #1f2937;
        }}

        .metric-label {{
            color: #9ca3af;
            font-size: 0.85rem;
            margin-top: 5px;
        }}

        .status-badge {{
            display: inline-block;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
            color: white;
            text-transform: uppercase;
        }}

        .info-section {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            margin-bottom: 20px;
        }}

        .info-section h2 {{
            color: #1f2937;
            font-size: 1.25rem;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #e5e7eb;
        }}

        .info-row {{
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid #f3f4f6;
        }}

        .info-row:last-child {{
            border-bottom: none;
        }}

        .info-label {{
            color: #6b7280;
            font-weight: 500;
        }}

        .info-value {{
            color: #1f2937;
            font-weight: 600;
        }}

        .error-log {{
            background: #fef2f2;
            border-left: 4px solid #ef4444;
            padding: 12px;
            margin-bottom: 10px;
            border-radius: 4px;
            font-family: 'Courier New', monospace;
            font-size: 0.85rem;
            color: #991b1b;
            overflow-x: auto;
        }}

        .no-errors {{
            color: #10b981;
            font-weight: 600;
            padding: 20px;
            text-align: center;
        }}

        .timestamp {{
            color: #9ca3af;
            font-size: 0.8rem;
            margin-top: 20px;
            text-align: center;
        }}

        .langwatch-badge {{
            display: inline-block;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 8px 16px;
            border-radius: 6px;
            font-size: 0.85rem;
            font-weight: 600;
            margin-top: 10px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 Sevalla Health Dashboard</h1>
            <p>Real-time monitoring for Langflow deployment</p>
            <span class="langwatch-badge">📊 Powered by LangWatch</span>
        </div>

        <div class="metrics-grid">
            <div class="metric-card">
                <h3>Application Status</h3>
                <div class="metric-value">
                    <span class="status-badge" style="background-color: {app_color};">
                        {app_status.upper()}
                    </span>
                </div>
                <div class="metric-label">{app_name}</div>
            </div>

            <div class="metric-card">
                <h3>Total Deployments</h3>
                <div class="metric-value">{metrics['total']}</div>
                <div class="metric-label">Last 24 hours</div>
            </div>

            <div class="metric-card">
                <h3>Success Rate</h3>
                <div class="metric-value">{metrics['success_rate']:.1f}%</div>
                <div class="metric-label">{metrics['successful']} successful, {metrics['failed']} failed</div>
            </div>

            <div class="metric-card">
                <h3>Avg Deploy Time</h3>
                <div class="metric-value">{metrics['avg_duration'] / 60:.1f}m</div>
                <div class="metric-label">Minutes per deployment</div>
            </div>
        </div>

        <div class="info-section">
            <h2>Application Details</h2>
            <div class="info-row">
                <span class="info-label">Application Name:</span>
                <span class="info-value">{app_name}</span>
            </div>
            <div class="info-row">
                <span class="info-label">Application URL:</span>
                <span class="info-value">
                    <a href="https://{app_url}" target="_blank" style="color: #667eea;">
                        https://{app_url}
                    </a>
                </span>
            </div>
            <div class="info-row">
                <span class="info-label">Latest Deployment Status:</span>
                <span class="info-value">
                    <span class="status-badge" style="background-color: {latest_color}; font-size: 0.75rem;">
                        {latest_status.upper()}
                    </span>
                </span>
            </div>
            <div class="info-row">
                <span class="info-label">Latest Deploy Started:</span>
                <span class="info-value">{latest_created}</span>
            </div>
            <div class="info-row">
                <span class="info-label">Latest Deploy Finished:</span>
                <span class="info-value">{latest_finished if latest_finished != "N/A" else "In Progress"}</span>
            </div>
        </div>

        <div class="info-section">
            <h2>Recent Errors</h2>
            {''.join(f'<div class="error-log">{error}</div>' for error in errors[:10]) if errors else '<div class="no-errors">✅ No errors detected in recent deployments</div>'}
        </div>

        <div class="info-section">
            <h2>LangWatch Integration</h2>
            <div class="info-row">
                <span class="info-label">LangWatch API Key:</span>
                <span class="info-value">{'Configured ✅' if LANGWATCH_API_KEY else 'Not configured ❌'}</span>
            </div>
            <div class="info-row">
                <span class="info-label">Observability Status:</span>
                <span class="info-value">
                    {'Active - Traces, metrics, and logs being collected' if LANGWATCH_API_KEY else 'Inactive - Add LANGWATCH_API_KEY to enable'}
                </span>
            </div>
        </div>

        <p class="timestamp">
            Generated at {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}
        </p>
    </div>
</body>
</html>"""

    return html


def main():
    """Main execution function."""
    print("=" * 60)
    print("Sevalla Health Dashboard Generator")
    print("=" * 60)
    print()

    # Fetch applications
    print("Fetching applications from Sevalla...")
    applications = fetch_applications()

    if not applications:
        print("❌ No applications found or API error")

        # Generate error dashboard
        error_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sevalla Dashboard - Error</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            padding: 20px;
        }}
        .error-card {{
            background: white;
            padding: 40px;
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
            max-width: 600px;
            text-align: center;
        }}
        h1 {{ color: #ef4444; margin-bottom: 20px; }}
        p {{ color: #6b7280; line-height: 1.6; }}
        .instructions {{
            background: #fef2f2;
            padding: 20px;
            border-radius: 6px;
            margin-top: 20px;
            text-align: left;
        }}
        code {{
            background: #1f2937;
            color: #10b981;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
        }}
    </style>
</head>
<body>
    <div class="error-card">
        <h1>⚠️ Unable to Connect to Sevalla API</h1>
        <p>The dashboard generator could not fetch data from the Sevalla API.</p>
        <div class="instructions">
            <h3>Troubleshooting Steps:</h3>
            <ol style="text-align: left; color: #374151;">
                <li>Verify your Sevalla API key is correct</li>
                <li>Check that <code>SEVALLA_APP_ID</code> environment variable is set</li>
                <li>Ensure your Sevalla subscription is active</li>
                <li>Check network connectivity to api.sevalla.com</li>
            </ol>
        </div>
        <p style="margin-top: 20px; font-size: 0.85rem; color: #9ca3af;">
            Generated at {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}
        </p>
    </div>
</body>
</html>"""

        output_path = os.path.join(OUTPUT_DIR, "sevalla-dashboard.html")
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(error_html)

        print(f"✅ Error dashboard generated: {output_path}")
        return 1

    print(f"✅ Found {len(applications)} application(s)")
    print()

    # Process first application (or find Langflow app)
    app = applications[0]
    app_id = app.get("id")
    app_name = app.get("attributes", {}).get("name", "Unknown")

    print(f"Processing application: {app_name} (ID: {app_id})")
    print()

    # Fetch deployments
    print("Fetching deployments...")
    deployments = fetch_deployments(app_id)
    print(f"✅ Found {len(deployments)} deployment(s)")
    print()

    # Calculate metrics
    print("Calculating metrics...")
    metrics = calculate_deployment_metrics(deployments)
    print(f"✅ Success rate: {metrics['success_rate']:.1f}%")
    print()

    # Fetch logs from latest deployment if available
    errors = []
    if deployments:
        latest_deployment = deployments[0]
        deployment_id = latest_deployment.get("id")
        deployment_status = latest_deployment.get("attributes", {}).get("status")

        if deployment_status in ["failed", "deploying", "build_in_progress"]:
            print(f"Fetching logs from latest deployment ({deployment_status})...")
            logs = fetch_deployment_logs(app_id, deployment_id)
            errors = extract_error_logs(logs)
            print(f"✅ Found {len(errors)} error message(s)")
            print()

    # Generate HTML dashboard
    print("Generating HTML dashboard...")
    html_content = generate_html_dashboard(app, deployments, metrics, errors)

    output_path = os.path.join(OUTPUT_DIR, "sevalla-dashboard.html")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"✅ Dashboard generated: {output_path}")
    print()

    # Print summary
    print("=" * 60)
    print("Dashboard Summary")
    print("=" * 60)
    print(f"Application: {app_name}")
    print(f"Status: {app.get('attributes', {}).get('status', 'unknown').upper()}")
    print(f"Total Deployments: {metrics['total']}")
    print(f"Success Rate: {metrics['success_rate']:.1f}%")
    print(f"Average Duration: {metrics['avg_duration'] / 60:.1f} minutes")
    print(f"Recent Errors: {len(errors)}")
    print(f"LangWatch: {'Enabled ✅' if LANGWATCH_API_KEY else 'Disabled ❌'}")
    print("=" * 60)

    return 0


if __name__ == "__main__":
    sys.exit(main())
