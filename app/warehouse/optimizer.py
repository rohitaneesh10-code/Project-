import pandas as pd
from typing import Literal


def optimize_storage_allocation(
    inventory_csv: str,
    warehouses_csv: str,
    objective: Literal["balance", "min_cost"] = "balance",
) -> pd.DataFrame:
    """
    Allocate crop inventory across Karnataka warehouses.

    inventory_csv columns: crop, quantity_kg
    warehouses_csv columns: warehouse_id, district, capacity_kg, handling_cost_per_kg(optional)

    objective:
      - 'balance': spread load proportional to capacities
      - 'min_cost': fill lowest handling cost first
    """
    inv = pd.read_csv(inventory_csv)
    wh = pd.read_csv(warehouses_csv)

    if "handling_cost_per_kg" not in wh.columns:
        wh["handling_cost_per_kg"] = 0.0

    # Expand rows for allocation per crop
    allocations = []
    for _, inv_row in inv.iterrows():
        crop = inv_row["crop"]
        qty_remaining = float(inv_row["quantity_kg"])
        wh_sorted = wh.copy()
        if objective == "min_cost":
            wh_sorted = wh_sorted.sort_values(["handling_cost_per_kg", "capacity_kg"], ascending=[True, False])
        else:
            # balance: allocate proportional to remaining capacity
            wh_sorted = wh_sorted.sort_values("capacity_kg", ascending=False)

        for _, wh_row in wh_sorted.iterrows():
            if qty_remaining <= 0:
                break
            capacity_available = max(float(wh_row["capacity_kg"]) - 0.0, 0.0)
            if capacity_available <= 0:
                continue
            allocated = min(qty_remaining, capacity_available)
            allocations.append({
                "crop": crop,
                "warehouse_id": wh_row["warehouse_id"],
                "district": wh_row.get("district", ""),
                "allocated_kg": allocated,
                "handling_cost_per_kg": wh_row["handling_cost_per_kg"],
            })
            qty_remaining -= allocated

        if qty_remaining > 0:
            allocations.append({
                "crop": crop,
                "warehouse_id": "UNALLOCATED",
                "district": "",
                "allocated_kg": qty_remaining,
                "handling_cost_per_kg": 0.0,
            })

    return pd.DataFrame(allocations)
