from agents import Monitoringagent, Riskagent, Planneragent, Communicationagent
def run_pipeline(data):
    log = []
    try:
        monitoring = Monitoringagent().run(data)
        log.append("Monitoring Agent: completed")
        risk = Riskagent().run(monitoring)
        log.append("Risk Agent: completed")
        plan = Planneragent().run(risk)
        log.append("Planner Agent: completed")
        comms = Communicationagent().run(plan)
        log.append("Communication Agent: completed")
        return {"status": "ok", "monitoring": monitoring, "risk": risk,
                "plan": plan, "comms": comms, "log": log}
    except Exception as e:
        log.append(f"Pipeline failed: {e}")
        return {"status": "error", "log": log}
if __name__ == "__main__":
    from adapter import scenario_to_input
    from climateguard.data import get_sample_scenarios
    for key, scenario in get_sample_scenarios().items():
        result = run_pipeline(scenario_to_input(scenario))
        if result["status"] == "ok":
            print(key,":", result["risk"]["score"], result["risk"]["category"],
                  "| Used AI:", result["comms"]["used_ai"])
        else:
            print(key, ": ERROR", result["log"])