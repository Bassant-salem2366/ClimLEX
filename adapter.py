from data import get_location_by_id
from risk_engine import (
    normalize_rainfall, normalize_water_level, normalize_incident,
)
def scenario_to_input(scenario):
    loc = get_location_by_id(scenario["location_id"])
    return {
        "location": loc["name_en"],
        "rainfall": normalize_rainfall(scenario["rainfall_mm_hr"]),
        "water_accumulation": normalize_water_level(scenario["water_level_label"]),
        "incident_severity": normalize_incident(
            scenario.get("road_status", "Open"),
            scenario.get("citizen_report", ""),
        ),
        "source": "simulated",
        "reliability": "medium",
    }