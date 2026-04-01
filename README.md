# TSA Checkpoint Operations: KPI Dashboard

A government operations analytics dashboard tracking passenger throughput, wait times, compliance rates, and staffing efficiency across 30 TSA checkpoints nationwide (2021-2024).

**Live Demo:** [tsa-kpi-dashboard.streamlit.app](#)

---

![Dashboard Preview](https://img.shields.io/badge/Status-Live-brightgreen) ![Python](https://img.shields.io/badge/Python-3.10+-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-1.32-red)

---

## Overview

Built to demonstrate government operations BI reporting, directly modeled on the kind of multi-agency KPI dashboards built for state and federal transportation programs. Covers the full analytics workflow from raw data aggregation through executive-level reporting.

---

## Features

- **Executive KPI Cards:** Total passengers screened, avg daily throughput, avg wait time, TSA PreCheck utilization, and compliance rate with year-over-year deltas
- **Throughput Trend:** Monthly and quarterly toggle with multi-year line chart overlay
- **US Checkpoint Map:** Bubble map across 30 real TSA checkpoints, sized by volume and colored by wait time
- **Checkpoint Rankings:** Horizontal bar chart of top 15 checkpoints by passenger volume
- **Wait Time Distribution:** Donut chart bucketing checkpoints by avg wait band
- **Regional Performance Table:** Aggregated KPI summary across 5 US regions with sortable columns
- **Dynamic Filters:** Filter by fiscal year, region, and individual checkpoint
- **Data Export:** One-click CSV and Excel report download

---

## Data Model

Star schema with 3 tables:

```
Dim_Checkpoint (30 checkpoints, 5 regions)
       |
Fact_CheckpointMonthly (1,380 rows, 2021-2024)
       |
Dim_Date (46 months)
```

Operational patterns modeled on publicly available [TSA Checkpoint Travel Numbers](https://www.tsa.gov/travel/passenger-volumes) from data.gov.

---

## Tech Stack

| Layer | Tool |
|-------|------|
| Dashboard | Streamlit |
| Visualization | Plotly |
| Data Processing | Pandas, NumPy |
| Export | openpyxl |
| Hosting | Streamlit Community Cloud |

---

## Run Locally

```bash
git clone https://github.com/manasapuellela/tsa-kpi-dashboard.git
cd tsa-kpi-dashboard
pip install -r requirements.txt
streamlit run app.py
```

Opens at `http://localhost:8501`

---

## Deploy (Streamlit Community Cloud)

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub account
4. Select this repo → `app.py` → Deploy

---

## Project Structure

```
tsa-kpi-dashboard/
├── app.py                  # Main dashboard
├── data/
│   ├── loader.py           # Data generation and KPI metrics
│   └── __init__.py
├── requirements.txt
└── README.md
```

---

Built by **Manasa P** | [github.com/manasapuellela](https://github.com/manasapuellela)
