from typing import List

# Simplified pH preference bands (common guidance). Real deployments should localize by cultivar.
PH_TO_CROPS = [
    (4.5, 5.5, ["Tea", "Blueberry", "Pineapple"]),
    (5.5, 6.0, ["Potato", "Sweet potato", "Cassava"]),
    (6.0, 6.5, ["Rice", "Maize", "Soybean", "Tomato", "Groundnut"]),
    (6.5, 7.0, ["Wheat", "Barley", "Sunflower", "Cotton", "Sugarcane"]),
    (7.0, 7.5, ["Sorghum", "Pearl millet", "Chickpea", "Mustard"]),
    (7.5, 8.5, ["Date palm", "Pomegranate", "Guava"],),
]

# Regional suggestions for Karnataka (illustrative)
REGIONAL_CROP_OVERRIDES = {
    "Karnataka": {
        "Rice",
        "Ragi",
        "Jowar",
        "Maize",
        "Tur (Pigeon pea)",
        "Groundnut",
        "Sunflower",
        "Sugarcane",
        "Cotton",
        "Arecanut",
        "Coconut",
        "Coffee",
    }
}


def recommend_crops_by_ph(ph_value: float, region: str = "Karnataka") -> List[str]:
    if not (3.5 <= ph_value <= 9.5):
        raise ValueError("pH value out of supported range (3.5-9.5)")

    candidates = set()
    for low, high, crops in PH_TO_CROPS:
        if low <= ph_value <= high:
            candidates.update(crops)

    # Blend with regional relevance
    region_set = REGIONAL_CROP_OVERRIDES.get(region, set())
    if region_set:
        # Prefer intersection; if empty, union
        intersection = candidates.intersection(region_set)
        if intersection:
            candidates = intersection
        else:
            candidates = candidates.union(region_set)

    return sorted(candidates)
