# AI Agri Toolkit (Karnataka)

AI-powered utilities for:
- Irrigation scheduling using evapotranspiration (ETo) and crop coefficient (Kc)
- Soil pH-based crop recommendations
- Warehouse allocation optimization across Karnataka

## Quick start

Prerequisites: Python 3.10+

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## CLI usage

```bash
python -m app.cli --help
```

### Irrigation (ET-based)

Input weather CSV must include columns `date`, and either `eto_mm` or temperature columns `tmin_c`, `tmax_c` (optional `tmean_c`), plus optional `rain_mm`.
Optional crop coefficient CSV has `date,kc`.

```bash
python -m app.cli irrigation \
  --weather_csv data/templates/weather_history_template.csv \
  --crop_coefficient_csv data/templates/crop_kc_template.csv \
  --area_acre 2.5 \
  --soil_water_holding_mm 150 \
  --efficiency 0.8 \
  --forecast_today
```

Output columns: `date, eto_mm, kc, etc_mm, rain_mm, net_irrigation_mm, gross_irrigation_mm, gross_irrigation_m3`.

### Soil pH crop recommendations

```bash
python -m app.cli soil --ph 6.7 --region Karnataka
```

### Warehouse allocation (Karnataka)

Inventory CSV: `crop,quantity_kg`
Warehouses CSV: `warehouse_id,district,capacity_kg,handling_cost_per_kg`

```bash
python -m app.cli warehouse \
  --inventory_csv data/templates/inventory_template.csv \
  --warehouses_csv data/templates/warehouses_karnataka_template.csv \
  --priority min_cost
```

## Data templates

- `data/templates/weather_history_template.csv`
- `data/templates/crop_kc_template.csv`
- `data/templates/inventory_template.csv`
- `data/templates/warehouses_karnataka_template.csv`

## Notes
- ETo estimation falls back to Hargreaves if only temperatures are provided.
- The `--forecast_today` option appends a naive forecast for today using a 7-day average.
- All volumes assume 1 mm over 1 m² equals 1 liter; conversions are handled internally.
