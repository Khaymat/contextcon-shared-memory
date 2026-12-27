from datetime import datetime, timezone


def _record(agent, kind, topic, text):
    return {
        "agent": agent,
        "kind": kind,
        "topic": topic,
        "text": text,
        "at": datetime.now(timezone.utc).isoformat(),
    }


class IntakeAgent:
    name = "intake"

    def __init__(self, store):
        self.store = store

    def note(self, topic, text):
        return self.store.put(_record(self.name, "fact", topic, text))


class PlannerAgent:
    name = "planner"

    def __init__(self, store):
        self.store = store

    def decide(self, topic):
        facts = [r for r in self.store.search(topic) if r["kind"] == "fact"]
        if not facts:
            decision = f"No shared facts about {topic}; ask intake first."
        else:
            cited = "; ".join(dict.fromkeys(r["text"] for r in facts))
            decision = f"Plan for {topic} based on shared facts: {cited}"
        self.store.put(_record(self.name, "decision", topic, decision))
        return decision


class AuditorAgent:
    name = "auditor"

    def __init__(self, store):
        self.store = store

    def trace(self, topic):
        records = self.store.search(topic)
        lines = [f"{r['at']} {r['agent']} {r['kind']}: {r['text']}"
                 for r in records]
        return "\n".join(lines)
