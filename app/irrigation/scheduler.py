from __future__ import annotations
import math
from datetime import date, timedelta
import pandas as pd
from typing import Optional

# Reference: FAO-56 Penman-Monteith ETo approximation can be complex; for simplicity
# here we assume weather_csv includes a column 'eto_mm' (reference ET in mm/day).
# If not provided, we can approximate ETo using temperature-based Hargreaves.

def hargreaves_eto(tmin_c: float, tmax_c: float, tmean_c: float, extraterrestrial_radiation_mj: float) -> float:
    return 0.0023 * (tmean_c + 17.8) * math.sqrt(max(tmax_c - tmin_c, 0.0)) * extraterrestrial_radiation_mj


def compute_irrigation_schedule(
    weather_csv: str,
    crop_coefficient_csv: Optional[str],
    area_acre: float,
    root_zone_available_water_mm: float = 150.0,
    irrigation_efficiency: float = 0.75,
    forecast_today: bool = False,
) -> pd.DataFrame:
    """
    Compute daily irrigation requirement based on ETo, Kc and rainfall.

    Inputs:
    - weather_csv: CSV with columns: date, tmin_c, tmax_c, tmean_c (optional), eto_mm (optional), rain_mm
    - crop_coefficient_csv: CSV with columns: date, kc (crop coefficient)
    - area_acre: field size in acres (1 acre = 4046.86 m^2)
    - root_zone_available_water_mm: total available water in the root zone (mm)
    - irrigation_efficiency: application efficiency (fraction)

    Output DataFrame columns: date, eto_mm, kc, etc_mm, rain_mm, net_irrigation_mm, gross_irrigation_mm, gross_irrigation_m3
    """
    df = pd.read_csv(weather_csv, parse_dates=["date"])

    if "eto_mm" not in df.columns:
        if {"tmin_c", "tmax_c"}.issubset(df.columns):
            if "tmean_c" not in df.columns:
                df["tmean_c"] = (df["tmin_c"] + df["tmax_c"]) / 2.0
            # Assume constant extraterrestrial radiation proxy (rough estimate) if not available
            ra = 20.0  # MJ/m^2/day placeholder typical value
            df["eto_mm"] = df.apply(lambda r: hargreaves_eto(r.tmin_c, r.tmax_c, r.tmean_c, ra), axis=1)
        else:
            raise ValueError("weather_csv must include either eto_mm or temperature columns for ETo estimation")

    if crop_coefficient_csv:
        kc_df = pd.read_csv(crop_coefficient_csv, parse_dates=["date"])
        df = df.merge(kc_df, on="date", how="left")
    if "kc" not in df.columns:
        df["kc"] = 1.0  # default if not provided

    if "rain_mm" not in df.columns:
        df["rain_mm"] = 0.0

    # Optionally extend to today with a naive forecast (7-day moving average)
    if forecast_today:
        df = _extend_to_today_with_naive_forecast(df)

    df["etc_mm"] = df["eto_mm"] * df["kc"]

    # Net irrigation to refill root-zone depletion beyond rainfall
    # Simplified: irrigation needed = max(etc - rain, 0), capped by available water
    df["net_irrigation_mm"] = (df["etc_mm"] - df["rain_mm"]).clip(lower=0.0, upper=root_zone_available_water_mm)

    # Adjust for application efficiency
    df["gross_irrigation_mm"] = df["net_irrigation_mm"] / max(irrigation_efficiency, 1e-6)

    # Convert depth (mm) over area to volume (m3)
    area_m2 = area_acre * 4046.86
    df["gross_irrigation_m3"] = df["gross_irrigation_mm"] * 0.001 * area_m2

    out_cols = [
        "date",
        "eto_mm",
        "kc",
        "etc_mm",
        "rain_mm",
        "net_irrigation_mm",
        "gross_irrigation_mm",
        "gross_irrigation_m3",
    ]
    return df[out_cols].sort_values("date").reset_index(drop=True)


def _extend_to_today_with_naive_forecast(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    df = df.sort_values("date").reset_index(drop=True)
    last_dt = pd.to_datetime(df["date"].max()).date()
    today = date.today()
    if last_dt >= today:
        return df

    # Use last 7 days to compute simple averages
    window = df.tail(7)
    avg_cols = {}
    for col in ["eto_mm", "rain_mm", "tmin_c", "tmax_c", "tmean_c", "kc"]:
        if col in window.columns:
            try:
                avg_cols[col] = float(window[col].astype(float).mean())
            except Exception:
                continue

    # Construct forecast row for today
    new_row = {c: avg_cols.get(c, None) for c in df.columns}
    new_row["date"] = pd.Timestamp(today)
    # Ensure required columns exist
    if new_row.get("kc") is None:
        new_row["kc"] = 1.0
    if new_row.get("eto_mm") is None:
        # If eto is still missing, fallback using temperatures if available
        if all(col in avg_cols for col in ("tmin_c", "tmax_c")):
            tmin = avg_cols["tmin_c"]
            tmax = avg_cols["tmax_c"]
            tmean = avg_cols.get("tmean_c", (tmin + tmax) / 2.0)
            ra = 20.0
            new_row["eto_mm"] = hargreaves_eto(tmin, tmax, tmean, ra)
        else:
            new_row["eto_mm"] = 5.0  # conservative default
    if new_row.get("rain_mm") is None:
        new_row["rain_mm"] = avg_cols.get("rain_mm", 0.0)

    extended = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    return extended
