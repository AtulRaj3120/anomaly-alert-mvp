# MEDIA.NET PRODUCT CASE SUBMISSION
**Topic:** Alerting System for Anomalies in Ad Campaign Performance  
**Applicant:** [Your Name]

## 1) Problem Understanding
Advertisers and AMs discover performance issues late (spend spikes, CTR/CVR drops, zero conversions). Manual monitoring doesn’t scale.

**Goal / North Star:** Detect and notify >80% of significant anomalies within 15 minutes with <10% false positives.

## 2) Key Assumptions
- Hourly metrics at campaign level: Impressions, Clicks, Spend, Conversions, CTR, CVR, CPA, ROAS.
- Seasonality by hour-of-day and day-of-week.
- Users: Advertisers / AMs; delivery channels: Email/Slack/Dashboard.

## 3) MVP Scope
**Detect**: Median+MAD seasonal baseline per metric & campaign; |z| ≥ 3 for 2 consecutive intervals; optional Poisson checks for counts.  
**Alert**: Payload includes metric, actual vs band, Δ%, severity, confidence; per-metric toggles; cooldown.  
**Investigate**: Sparkline (48h) with expected band; “What changed?”; 1–3 playbook fixes.

**Non-MVP**: Multivariate models, RCA, auto-mitigation, LLM summaries.

## 4) Success Metrics
Precision ≥90%, Recall ≥80%, p50 time-to-alert ≤15 mins, <1 alert/account/day, ≥35% alert→action CTR, ≥70% adoption in 1 month.

## 5) Risks & Mitigation
False positives → debounce & thresholds; latency → freshness checks; low volume → cohort baselines; holidays → calendar widening; alert fatigue → quiet hours & digest.

## 6) Rollout
P0 internal (50–100 campaigns) → P1 private beta (A/B thresholds) → P2 public beta (self-serve) → GA with Slack integration.

## 7) Architecture
Ingestion → Hourly aggregation → Baseline calc (Median+MAD) → Detector → Alert engine → Email/Slack/Dashboard.

## 8) Prototype Notes
This repo includes a Flask MVP using seeded data. It renders alerts for the latest hour and campaign charts with expected bands.
