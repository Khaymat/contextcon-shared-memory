from shared_memory.agents import AuditorAgent, IntakeAgent, PlannerAgent
from shared_memory.store import open_store


def main():
    store = open_store("demo-memory.json")
    intake = IntakeAgent(store)
    planner = PlannerAgent(store)
    auditor = AuditorAgent(store)

    intake.note("refund policy", "Refunds over 50 dollars need manager approval.")
    intake.note("refund policy", "The customer was charged twice on 12 December.")
    print(planner.decide("refund policy"))
    print(auditor.trace("refund policy"))


if __name__ == "__main__":
    main()
