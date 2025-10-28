import pandas as pd
import numpy as np

def seasonal_baseline(df, metric, now_ts, window_weeks=6):
    # Use same Day-of-Week and Hour-of-Day windows from past weeks
    start = now_ts - pd.Timedelta(days=7*window_weeks)
    hist = df[(df['ts']>=start) & (df['ts']<now_ts)]
    hist = hist[(hist['ts'].dt.weekday==now_ts.weekday()) & (hist['ts'].dt.hour==now_ts.hour)]
    series = hist[metric].replace([np.inf, -np.inf], np.nan).dropna()
    if len(series) < 8:
        # fallback: use same hour regardless of weekday
        hist = df[(df['ts']>=start) & (df['ts']<now_ts) & (df['ts'].dt.hour==now_ts.hour)]
        series = hist[metric].replace([np.inf, -np.inf], np.nan).dropna()
    if series.empty:
        return None, None, None
    median = series.median()
    mad = (series - median).abs().median()
    # Expected band (median ± 3*MAD*1.4826 ≈ 3σ)
    sigma = mad * 1.4826 if mad and not np.isnan(mad) else series.std(ddof=0)
    low = median - 3*sigma if sigma is not None else median*0.7
    high = median + 3*sigma if sigma is not None else median*1.3
    return median, low, high

def z_score(value, median, mad):
    if mad is None or mad==0 or np.isnan(mad):
        return 0.0
    sigma = mad * 1.4826
    if sigma==0 or np.isnan(sigma):
        return 0.0
    return (value - median) / sigma

def detect_anomalies(df, now_ts, metrics=('spend','ctr','cvr','cpa','roas'), debounce=False):
    alerts = []
    current = df[df['ts']==now_ts]
    if current.empty:
        return alerts
    for campaign_id, g in current.groupby('campaign_id'):
        row = g.iloc[0]
        for metric in metrics:
            val = row.get(metric, None)
            if val is None or pd.isna(val):
                continue
            median, low, high = seasonal_baseline(df[df['campaign_id']==campaign_id], metric, now_ts)
            if median is None:
                continue
            # approximate MAD from band
            mad = (high - median) / (3*1.4826) if high is not None else None
            # Trigger if outside band
            if (low is not None and val < low) or (high is not None and val > high):
                # Confidence scoring
                z = z_score(val, median, mad) if mad else 3.0
                severity = 'High' if abs(z)>=3.5 else ('Medium' if abs(z)>=3.0 else 'Low')
                conf = max(50, min(99, 70 + int(min(20, abs(z)*6))))
                alerts.append({
                    "campaign_id": campaign_id,
                    "metric": metric.upper(),
                    "ts": now_ts.isoformat(),
                    "actual": None if pd.isna(val) else float(val),
                    "expected_low": None if low is None else float(low),
                    "expected_high": None if high is None else float(high),
                    "z": float(z),
                    "severity": severity,
                    "confidence": conf
                })
    return alerts
