# Anomaly Alerts MVP (Flask)

A minimal working prototype for **Alerting System for Anomalies in Ad Campaign Performance**.

## Features
- Seasonal baseline per campaign/metric (Median + MAD by hour-of-day/day-of-week)
- Alert list for the latest hour with severity & confidence
- Campaign detail page with 48h sparkline & expected band (Chart.js)
- Seeded fake data with injected anomalies

## Quick Start

### 1) Setup
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2) Run
```bash
python app.py
# Open http://localhost:8000
```

### 3) Explore
- Home shows current alerts.
- Click a campaign to view a chart and switch metrics via tabs.
- API: `/api/alerts` returns JSON alerts for the current hour.

## How it works
- Data: `data/kpi.csv` (35 days x hourly x 6 campaigns)
- Detection: Median+MAD seasonal baseline by hour-of-day & day-of-week; outside 3σ band triggers an alert.
- Confidence: Heuristic from |z|-score; severity buckets.

## Notes
- This is a demo; production would add message routing, mute/snooze, persistence of alerts, and cohort baselines for low volume.
