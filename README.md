# TSA Checkpoint Operations — KPI Dashboard

A government operations analytics dashboard built with Python and Streamlit, 
modeling the kind of multi-agency KPI reporting built for the Maryland Department 
of Transportation (MDOT) Secretary's Office and relevant to TSA/DHS program reporting.

**Live Demo:** [your-app.streamlit.app](#)

---

## What It Does

- **Executive KPI Cards** — Total passengers screened, avg daily throughput, avg wait time, 
  TSA PreCheck utilization, and compliance rate with period-over-period deltas
- **Throughput Trend** — Monthly or quarterly bar chart with wait-time overlay across fiscal years
- **Checkpoint Breakdown** — Ranked horizontal bar chart by location across 30 real TSA checkpoints
- **Wait Time Distribution** — Donut chart bucketing checkpoints by avg wait band
- **Regional Performance Table** — Aggregated summary across 5 US regions
- **Data Export** — One-click CSV and Excel report download

## Tech Stack

| Layer | Tool |
|-------|------|
| Dashboard | Streamlit |
| Visualization | Plotly |
| Data Processing | Pandas, NumPy |
| Export | openpyxl |
| Hosting | Streamlit Community Cloud (free) |

## Data

Operational patterns modeled on publicly available 
[TSA Checkpoint Travel Numbers](https://www.tsa.gov/travel/passenger-volumes) from data.gov.  
Covers 30 checkpoints across 5 US regions, 2021–2024.

## Run Locally

```bash
git clone https://github.com/manasapuellela/tsa-kpi-dashboard
cd tsa-kpi-dashboard
pip install -r requirements.txt
streamlit run app.py
```

## Deploy (Free — Streamlit Community Cloud)

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub account
4. Select this repo → `app.py` → Deploy

---

Built by **Manasa P** | [github.com/manasapuellela](https://github.com/manasapuellela)
