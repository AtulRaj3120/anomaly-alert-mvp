from flask import Flask, render_template, request, jsonify
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from utils import detect_anomalies

app = Flask(__name__)

df = pd.read_csv('data/kpi.csv', parse_dates=['ts'])
# Precompute derived columns (safety if user edits data)
df['ctr'] = (df['clicks'] / df['impressions'].clip(lower=1)) * 100.0
df['cvr'] = (df['conversions'] / df['clicks'].clip(lower=1)) * 100.0
df['cpa'] = df['spend'] / df['conversions'].replace(0,np.nan)
df['roas'] = df['revenue'] / df['spend'].replace(0,np.nan)

def force_fresh_anomalies(df):
    """Inject obvious anomalies at the latest slot so the homepage always shows alerts."""
    last = df['ts'].max()
    mask_last = df['ts'] == last
    # Spend spike for first 2 campaigns
    for cid in df['campaign_id'].unique()[:2]:
        m = (df['campaign_id']==cid) & mask_last
        df.loc[m, 'spend'] = df.loc[m, 'spend'] * 2.2
    # Conversion drop for next 2 campaigns
    for cid in df['campaign_id'].unique()[2:4]:
        m = (df['campaign_id']==cid) & mask_last
        df.loc[m, 'conversions'] = (df.loc[m, 'conversions'] * 0.2).astype(int)
    # Recompute derived fields
    df['ctr'] = (df['clicks'] / df['impressions'].clip(lower=1)) * 100.0
    df['cvr'] = (df['conversions'] / df['clicks'].clip(lower=1)) * 100.0
    df['cpa'] = df['spend'] / df['conversions'].replace(0,np.nan)
    df['roas'] = df['revenue'] / df['spend'].replace(0,np.nan)

# Ensure fresh anomalies on startup
force_fresh_anomalies(df)

@app.route('/force-alert')
def force_alert():
    force_fresh_anomalies(df)
    return jsonify({"status":"ok","message":"Anomalies injected for latest hour."})

def latest_slot():
    # latest full hour
    last = df['ts'].max()
    return last

@app.route('/')
def index():
    now_ts = latest_slot()
    alerts = detect_anomalies(df, now_ts)
    # group alerts by campaign
    by_campaign = {}
    for a in alerts:
        by_campaign.setdefault(a['campaign_id'], []).append(a)
    campaigns = sorted(df['campaign_id'].unique())
    return render_template('index.html', now_ts=now_ts, campaigns=campaigns, by_campaign=by_campaign, alerts=alerts)

@app.route('/campaign/<campaign_id>')
def campaign_detail(campaign_id):
    metric = request.args.get('metric','spend').lower()
    # last 48h
    end = df['ts'].max()
    start = end - pd.Timedelta(hours=48)
    g = df[(df['campaign_id']==campaign_id) & (df['ts']>=start) & (df['ts']<=end)].copy()
    g = g.sort_values('ts')
    # Compute rolling median & band (visual proxy for baseline)
    med = g[metric].rolling(window=12, min_periods=3, center=False).median()
    mad = (g[metric] - med).abs().rolling(window=12, min_periods=3).median()
    sigma = mad * 1.4826
    low = med - 3*sigma
    high = med + 3*sigma
    data = {
        "ts": g['ts'].dt.strftime('%Y-%m-%d %H:%M').tolist(),
        "y": g[metric].fillna(0).astype(float).round(4).tolist(),
        "low": low.fillna(method='bfill').fillna(method='ffill').astype(float).round(4).tolist(),
        "high": high.fillna(method='bfill').fillna(method='ffill').astype(float).round(4).tolist()
    }
    return render_template('campaign.html', campaign_id=campaign_id, metric=metric.upper(), chart_data=data)

@app.route('/api/alerts')
def api_alerts():
    now_ts = latest_slot()
    alerts = detect_anomalies(df, now_ts)
    return jsonify(alerts)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)
