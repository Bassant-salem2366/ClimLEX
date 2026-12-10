from llm import ask_gemini
FIELD_LOCATION = "location"
FIELD_RAINFALL = "rainfall"
FIELD_WATER = "water_accumulation"
FIELD_INCIDENT = "incident_severity"
FIELD_SOURCE = "source"
FIELD_RELIABILITY = "reliability"
class Monitoringagent:
    name = "Environmental Monitoring Agent"
    def run(self, data):
        missing = []
        warnings = []
        for field in [FIELD_RAINFALL, FIELD_WATER, FIELD_INCIDENT]:
            if data.get(field) is None:
                missing.append(field)
        for field in [FIELD_RAINFALL, FIELD_WATER, FIELD_INCIDENT]:
            value = data.get(field)
            if value is not None and not (0 <= value <= 100):
                warnings.append(f"{field} out of range: {value}")
        if data.get(FIELD_SOURCE) == "simulated":
            warnings.append("Data is simulated, not a real measurement")
        if data.get(FIELD_RELIABILITY) == "low":
            warnings.append("Low reliability: results are uncertain")
        return {
            "location": data.get(FIELD_LOCATION),
            "inputs": data,
            "missing": missing,
            "warnings": warnings,
            "data_complete": len(missing) == 0
        }
# if __name__ == "__main__":
#     data = {
#         "location": "Sidi Gaber",
#         "rainfall": 90,
#         "water_accumulation": 85,
#         "incident_severity": 80,
#         "source": "simulated",
#         "reliability": "low",
#     }
#     print(Monitoringagent().run(data))
weights = {
    FIELD_RAINFALL: 0.40,
    FIELD_WATER: 0.35,
    FIELD_INCIDENT: 0.25,
}
low_max  = 34      
medium_max = 64   
def classify(score):
    if score <= low_max:
        return "Low"
    if score <= medium_max:
        return "Medium"
    return "High"
class Riskagent:
    name = "Risk Assessment Agent"
    def run(self, report):
        inputs = report["inputs"]
        total = 0.0
        weight_used = 0.0
        factors = {}
        for field, weight in weights.items():
            value = inputs.get(field)
            if value is None:
                continue
            cont = weight * value
            total += cont
            weight_used += weight
            factors[field] = round(cont, 2)
        if weight_used == 0:
            return {
                "location": report["location"],
                "score": None,
                "category": "Unknown",
                "factors": {},
                "uncertainty": ["No data available: cannot calculate risk"],
                "priority": "Needs data",
                "report": report,
            }
        score = round(total / weight_used, 2)
        uncertainty = []
        if report["missing"]:
            uncertainty.append(
                f"Missing {report['missing']}: score based on partial data"
            )
        if inputs.get(FIELD_RELIABILITY) == "low":
            uncertainty.append("Low data reliability")
        if inputs.get(FIELD_SOURCE) == "simulated":
            uncertainty.append("Simulated input, not a real measurement")

        category = classify(score)
        priority = {"High": "Urgent review", "Medium": "Monitor closely",
                    "Low": "Routine monitoring"}[category]
        return {
            "location": report["location"],
            "score": score,
            "category": category,
            "factors": factors,
            "uncertainty": uncertainty,
            "priority": priority,
            "report": report,
        }
class Planneragent:
    name = "Emergency Planning Agent"
    def run(self, risk):
        category = risk["category"]
        recs = []
        if category == "High":
            recs.append({"action": "Request urgent human inspection of the area",
                         "reason": "High estimated risk score"})
            recs.append({"action": "Notify the responsible municipal team for review",
                         "reason": "Possible drainage pressure"})
            recs.append({"action": "Check nearby road status before issuing any travel advice",
                         "reason": "No road data is available in this system"})
        elif category == "Medium":
            recs.append({"action": "Monitor the area closely and re-check readings",
                         "reason": "Moderate estimated risk"})
            recs.append({"action": "Prepare drainage inspection if conditions worsen",
                         "reason": "Risk may increase"})
        elif category == "Low":
            recs.append({"action": "Continue routine monitoring",
                         "reason": "Low estimated risk, no escalation needed"})
        else:
            recs.append({"action": "Collect missing data before any decision",
                         "reason": "Risk could not be calculated"})
        if risk["report"]["missing"]:
            recs.append({"action": "Human operator should verify the missing inputs on site",
                         "reason": "Incomplete data"})
        for r in recs:
            r["status"] = "pending_human_approval"
        return {"location": risk["location"], "recommendations": recs, "risk": risk}
class Communicationagent:
    name = "Communication Agent"
    def run(self, plan):
        risk = plan["risk"]
        loc = risk["location"]
        score = risk["score"]
        cat = risk["category"]
        score_text = "N/A" if score is None else f"{score}/100"
        template = (
            f"Location: {loc}\n"
            f"Estimated risk (illustrative, simulated model): {score_text} - {cat}\n"
            f"Recommended next step: {plan['recommendations'][0]['action']}\n"
            f"Note: this is a decision-support prototype. All actions need human approval"
        )
        if risk["uncertainty"]:
            template += "\nUncertainty: " + "; ".join(risk["uncertainty"])
        prompt = (
            "Rewrite the following flood-risk summary as a clear, calm, "
            "professional operator report in 3-4 sentences"
            "Do NOT change any numbers, do NOT add facts, roads, closures or "
            "evacuation advice. Keep the note that human approval is required\n\n"
            + template
        )
        ai_text = ask_gemini(prompt)
        used_ai = ai_text is not None
        return {
            "message": ai_text if used_ai else template,
            "template": template,
            "used_ai": used_ai,
            "plan": plan,
        }