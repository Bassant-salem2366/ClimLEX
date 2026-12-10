WEIGHTS = {
    "rainfall": 0.40,
    "water_level": 0.35,
    "incident": 0.25,
}

def determine_category(score: float) -> str:
    if score >= 65:
        return "High"
    elif score >= 35:
        return "Medium"
    else:
        return "Low"


def clamp_score(value: float) -> float:
    return max(0.0, min(100.0, float(value)))


def calculate_risk(rainfall: float, water_level: float, incident: float):
    p = clamp_score(rainfall)
    w = clamp_score(water_level)
    i = clamp_score(incident)

    score = (
        p * WEIGHTS["rainfall"]
        + w * WEIGHTS["water_level"]
        + i * WEIGHTS["incident"]
    )
    category = determine_category(score)
    return round(score, 2), category

WATER_LEVEL_SCORES = {
    "none": 0.0,
    "low": 25.0,
    "moderate": 50.0,
    "medium": 50.0,
    "high": 80.0,
    "severe": 100.0,
}

ROAD_STATUS_SCORES = {
    "open": 0.0,
    "partially blocked": 65.0,
    "blocked": 95.0,
}


def normalize_rainfall(rainfall_mm_hr: float, max_mm_hr: float = 50.0) -> float:
    """Convert rainfall in mm/hour into a 0-100 score (50 mm/hr = 100)."""
    if rainfall_mm_hr <= 0:
        return 0.0
    raw_score = (float(rainfall_mm_hr) / max_mm_hr) * 100.0
    return round(clamp_score(raw_score), 2)


def normalize_water_level(water_level) -> float:
    """Convert a water level label ('Low', 'Moderate', 'High', 'Severe') or number to 0-100."""
    if isinstance(water_level, (int, float)):
        return round(clamp_score(water_level), 2)

    key = str(water_level).strip().lower()
    if key in WATER_LEVEL_SCORES:
        return WATER_LEVEL_SCORES[key]
    raise ValueError(f"Unknown water level: {water_level}")


def normalize_incident(road_status: str = "Open", citizen_report: str = "") -> float:
    """Combine road status and whether a citizen report was submitted into a 0-100 score."""
    status_key = str(road_status).strip().lower()
    base_score = ROAD_STATUS_SCORES.get(status_key, 20.0)

    has_report = bool(citizen_report and citizen_report.strip())
    report_bonus = 10.0 if has_report else 0.0

    return round(clamp_score(base_score + report_bonus), 2)


def assess_location_risk(scenario: dict) -> dict:
    """
    Agent 2 entry point: takes a raw scenario dict, normalizes the inputs,
    calculates the risk score, and returns structured results for Agent 3 & Agent 4.
    """
    p_score = normalize_rainfall(scenario.get("rainfall_mm_hr", 0.0))
    w_score = normalize_water_level(scenario.get("water_level_label", "Low"))
    i_score = normalize_incident(
        road_status=scenario.get("road_status", "Open"),
        citizen_report=scenario.get("citizen_report", ""),
    )

    total_score, category = calculate_risk(p_score, w_score, i_score)

    return {
        "location_id": scenario.get("location_id"),
        "risk_score": total_score,
        "category": category,
        "subscores": {
            "P_rainfall": p_score,
            "W_water_level": w_score,
            "I_incident": i_score,
        },
        "requires_human_approval": category == "High",
    }


def assess_multiple_locations(scenarios: list) -> list:
    """
    Scores multiple location scenarios and sorts them highest risk first
    so Agent 3 knows which area to prioritize.
    """
    results = [assess_location_risk(item) for item in scenarios]
    results.sort(key=lambda r: r["risk_score"], reverse=True)

    for rank, item in enumerate(results, start=1):
        item["priority_rank"] = rank
    return results


def validate_recommendations(risk_result: dict, plan: dict, road_status: str = "Open"):
    """
    Validates that the emergency plan matches the risk inputs and category.
    Returns (is_valid, list_of_issues).
    """
    issues = []
    category = risk_result.get("category")
    actions_text = " ".join(plan.get("actions", [])).lower()
    alt_routes = plan.get("alternative_routes", [])
    status_lower = str(road_status).strip().lower()

    if not plan.get("actions"):
        issues.append("Plan must include at least one recommended action.")

    if category == "High":
        if plan.get("priority") != "High":
            issues.append("High risk must map to High priority.")
        if not plan.get("human_approval_required", False):
            issues.append("High risk must require human approval before dispatch.")
        if "inspect" not in actions_text and "route" not in actions_text:
            issues.append("High risk actions should include inspection or route diversion.")

    elif category == "Medium":
        if plan.get("priority") not in ("Medium", "High"):
            issues.append("Medium risk should not be downgraded to Low priority.")

    elif category == "Low":
        if plan.get("priority") != "Low":
            issues.append("Low risk should map to Low priority routine monitoring.")

    if status_lower in ("partially blocked", "blocked") and not alt_routes:
        issues.append(f"Road status '{road_status}' requires at least one alternative route.")

    return len(issues) == 0, issues

