"""
Data loader for TSA Checkpoint Operations Dashboard.
Generates realistic operational data based on publicly available
TSA checkpoint travel number patterns (tsa.gov / data.gov).

Pattern sources:
- TSA: https://www.tsa.gov/travel/passenger-volumes
- BTS: https://www.transtats.bts.gov
"""

import pandas as pd
import numpy as np


# Real-world TSA checkpoint locations by region
CHECKPOINTS = {
    "Northeast": ["JFK - Terminal 4", "JFK - Terminal 8", "BOS - Terminal B",
                  "BOS - Terminal C", "EWR - Terminal C", "PHL - Terminal A",
                  "DCA - Terminal B", "IAD - Concourse A"],
    "Southeast": ["ATL - Concourse A", "ATL - Concourse T", "MIA - Terminal D",
                  "MCO - Terminal B", "CLT - Concourse B", "TPA - Airside F"],
    "Central":   ["ORD - Terminal 1", "ORD - Terminal 3", "MDW - Concourse A",
                  "DTW - McNamara", "MSP - Terminal 1", "STL - Terminal 1"],
    "Southwest": ["DFW - Terminal A", "DFW - Terminal D", "IAH - Terminal C",
                  "HOU - Hobby Main", "PHX - Terminal 4", "DEN - Concourse B"],
    "West":      ["LAX - Terminal 2", "LAX - Terminal 4", "SFO - Terminal 3",
                  "SEA - Main Terminal", "LAS - Terminal 1", "PDX - Main Checkpoint"],
}

# Monthly seasonality multiplier (Jan=1.0 baseline)
SEASONALITY = {
    1: 0.85, 2: 0.88, 3: 1.05, 4: 1.08,
    5: 1.12, 6: 1.25, 7: 1.30, 8: 1.28,
    9: 0.95, 10: 1.00, 11: 1.10, 12: 1.20
}

# Approximate base daily passengers per checkpoint tier
BASE_DAILY = {
    "ATL - Concourse A": 28000, "ATL - Concourse T": 24000,
    "ORD - Terminal 1": 22000,  "ORD - Terminal 3": 20000,
    "LAX - Terminal 4": 21000,  "LAX - Terminal 2": 18000,
    "DFW - Terminal A": 19000,  "DFW - Terminal D": 22000,
    "JFK - Terminal 4": 20000,  "JFK - Terminal 8": 17000,
}
DEFAULT_BASE = 9500


def load_tsa_data() -> pd.DataFrame:
    """
    Returns a monthly checkpoint-level dataframe with realistic
    TSA operational KPIs for 2021-2024.
    """
    np.random.seed(42)
    records = []

    for year in [2021, 2022, 2023, 2024]:
        # YoY recovery: 2021 post-COVID ramp, normalising by 2023
        year_factor = {2021: 0.78, 2022: 0.92, 2023: 1.00, 2024: 1.04}[year]

        for region, checkpoints in CHECKPOINTS.items():
            for checkpoint in checkpoints:
                for month in range(1, 13):
                    if year == 2024 and month > 10:
                        continue  # data through Oct 2024

                    base    = BASE_DAILY.get(checkpoint, DEFAULT_BASE)
                    season  = SEASONALITY[month]
                    noise   = np.random.uniform(0.94, 1.06)
                    days    = pd.Timestamp(year=year, month=month, day=1).days_in_month
                    passengers = int(base * season * year_factor * noise * days)

                    # Wait time: inversely correlated with PreCheck adoption
                    precheck_pct  = np.random.uniform(38, 68)
                    base_wait     = 22 - (precheck_pct - 38) * 0.15
                    season_wait   = base_wait + (season - 1.0) * 8
                    avg_wait      = max(4.0, season_wait + np.random.uniform(-3, 3))

                    compliance_rate = min(99.9, np.random.uniform(95.5, 99.5)
                                         + (year - 2021) * 0.3)

                    records.append({
                        "date":            pd.Timestamp(year=year, month=month, day=1),
                        "year":            year,
                        "month":           month,
                        "year_month":      f"{year}-{month:02d}",
                        "quarter_label":   f"{year} Q{(month - 1) // 3 + 1}",
                        "region":          region,
                        "checkpoint":      checkpoint,
                        "passengers":      passengers,
                        "avg_wait_min":    round(avg_wait, 1),
                        "precheck_pct":    round(precheck_pct, 1),
                        "compliance_rate": round(compliance_rate, 1),
                    })

    return pd.DataFrame(records)


def get_summary_metrics(df: pd.DataFrame, df_raw: pd.DataFrame) -> dict:
    """Compute KPI card values with period-over-period deltas."""

    def fmt_millions(n):
        if n >= 1_000_000:
            return f"{n / 1_000_000:.1f}M"
        return f"{n:,.0f}"

    total_pass   = df["passengers"].sum()
    avg_daily    = df["passengers"].mean()
    avg_wait     = df["avg_wait_min"].mean()
    precheck_pct = df["precheck_pct"].mean()
    compliance   = df["compliance_rate"].mean()

    # Prior-period delta (same filters, previous year)
    years = sorted(df["year"].unique())
    deltas = {}
    if len(years) >= 2:
        curr = df[df["year"] == years[-1]]
        prev = df[df["year"] == years[-2]]
        if not prev.empty:
            def pct_delta(a, b):
                return round((a - b) / b * 100, 1) if b else None

            deltas["passengers_delta"] = pct_delta(
                curr["passengers"].sum(), prev["passengers"].sum())
            deltas["daily_delta"] = pct_delta(
                curr["passengers"].mean(), prev["passengers"].mean())
            deltas["wait_delta"] = pct_delta(
                curr["avg_wait_min"].mean(), prev["avg_wait_min"].mean())
            deltas["precheck_delta"] = pct_delta(
                curr["precheck_pct"].mean(), prev["precheck_pct"].mean())
            deltas["compliance_delta"] = pct_delta(
                curr["compliance_rate"].mean(), prev["compliance_rate"].mean())

    return {
        "total_passengers": fmt_millions(total_pass),
        "avg_daily":        f"{avg_daily:,.0f}",
        "avg_wait":         f"{avg_wait:.1f}",
        "precheck_pct":     f"{precheck_pct:.1f}%",
        "compliance_rate":  f"{compliance:.1f}%",
        **deltas
    }
