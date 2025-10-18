import argparse
from app.irrigation.scheduler import compute_irrigation_schedule
from app.soil.recommendation import recommend_crops_by_ph
from app.warehouse.optimizer import optimize_storage_allocation


def main():
    parser = argparse.ArgumentParser(description="AI-powered agri toolkit: irrigation, soil, warehouse")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Irrigation subcommand
    irr = subparsers.add_parser("irrigation", help="ET-based irrigation schedule")
    irr.add_argument("--weather_csv", required=True, help="Path to weather history CSV")
    irr.add_argument("--crop_coefficient_csv", required=False, help="Path to crop Kc CSV", default=None)
    irr.add_argument("--area_acre", type=float, required=True, help="Field area in acres")
    irr.add_argument("--soil_water_holding_mm", type=float, required=False, default=150.0, help="Root zone available water (mm)")
    irr.add_argument("--efficiency", type=float, required=False, default=0.75, help="Irrigation application efficiency (0-1)")
    irr.add_argument("--forecast_today", action="store_true", help="Append naive forecast for today from history")
    irr.add_argument("--output", required=False, default=None, help="Output CSV path")

    # Soil subcommand
    soil = subparsers.add_parser("soil", help="Soil pH-based crop recommendations")
    soil.add_argument("--ph", type=float, required=True, help="Measured soil pH")
    soil.add_argument("--region", type=str, required=False, default="Karnataka", help="Region for crop list context")

    # Warehouse subcommand
    wh = subparsers.add_parser("warehouse", help="Warehouse allocation optimizer for Karnataka")
    wh.add_argument("--inventory_csv", required=True, help="CSV of crops and quantities (kg)")
    wh.add_argument("--warehouses_csv", required=True, help="CSV of warehouses with capacities (kg)")
    wh.add_argument("--priority", choices=["balance","min_cost"], default="balance", help="Optimization objective")
    wh.add_argument("--output", required=False, default=None, help="Output CSV path")

    args = parser.parse_args()

    if args.command == "irrigation":
        schedule_df = compute_irrigation_schedule(
            weather_csv=args.weather_csv,
            crop_coefficient_csv=args.crop_coefficient_csv,
            area_acre=args.area_acre,
            root_zone_available_water_mm=args.soil_water_holding_mm,
            irrigation_efficiency=args.efficiency,
            ,
            forecast_today=args.forecast_today,
        )
        if args.output:
            schedule_df.to_csv(args.output, index=False)
            print(f"Saved irrigation schedule to {args.output}")
        else:
            print(schedule_df.to_string(index=False))

    elif args.command == "soil":
        crops = recommend_crops_by_ph(args.ph, region=args.region)
        print("Recommended crops:")
        for c in crops:
            print(f"- {c}")

    elif args.command == "warehouse":
        allocation_df = optimize_storage_allocation(
            inventory_csv=args.inventory_csv,
            warehouses_csv=args.warehouses_csv,
            objective=args.priority,
        )
        if args.output:
            allocation_df.to_csv(args.output, index=False)
            print(f"Saved warehouse allocation to {args.output}")
        else:
            print(allocation_df.to_string(index=False))


if __name__ == "__main__":
    main()
