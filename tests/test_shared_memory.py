import json
import tempfile
import unittest
from pathlib import Path

from shared_memory.agents import AuditorAgent, IntakeAgent, PlannerAgent
from shared_memory.store import LocalStore


class SharedMemoryTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.store = LocalStore(Path(self.dir.name) / "memory.json")

    def tearDown(self):
        self.dir.cleanup()

    def test_planner_uses_facts_from_intake(self):
        IntakeAgent(self.store).note("shipping", "Orders ship within 2 days.")
        decision = PlannerAgent(self.store).decide("shipping")
        self.assertIn("Orders ship within 2 days.", decision)

    def test_planner_without_facts_asks_intake(self):
        decision = PlannerAgent(self.store).decide("warranty")
        self.assertIn("ask intake first", decision)

    def test_auditor_trace_covers_fact_and_decision(self):
        IntakeAgent(self.store).note("shipping", "Orders ship within 2 days.")
        PlannerAgent(self.store).decide("shipping")
        trace = AuditorAgent(self.store).trace("shipping")
        self.assertIn("intake fact", trace)
        self.assertIn("planner decision", trace)

    def test_store_survives_reopen(self):
        IntakeAgent(self.store).note("shipping", "Orders ship within 2 days.")
        reopened = LocalStore(Path(self.dir.name) / "memory.json")
        self.assertEqual(len(reopened.search("shipping")), 1)


if __name__ == "__main__":
    unittest.main()


class MekoStoreTest(unittest.TestCase):
    def test_put_and_search_use_meko_tools(self):
        from shared_memory.store import MekoStore
        calls = []
        saved = []

        def transport(body):
            calls.append(body)
            name = body["params"]["name"]
            args = body["params"]["arguments"]
            if name == "memory_add":
                saved.append({"text": args["text"]})
                return {"result": {"content": [{"type": "text", "text": "ok"}]}}
            payload = json.dumps({"memories": saved})
            return {"result": {"content": [{"type": "text", "text": payload}]}}

        store = MekoStore(api_key="test-key", datapack_id="dp-1",
                          transport=transport)
        IntakeAgent(store).note("shipping", "Orders ship within 2 days.")
        hits = store.search("shipping")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["kind"], "fact")
        add_args = calls[0]["params"]["arguments"]
        self.assertEqual(add_args["datapack_id"], "dp-1")
        self.assertEqual(add_args["agent_id"], "intake")
        self.assertEqual(calls[1]["params"]["name"], "memory_search")


class DedupeTest(unittest.TestCase):
    def test_rerun_does_not_duplicate_facts(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = LocalStore(Path(tmp) / "m.json")
            intake = IntakeAgent(store)
            planner = PlannerAgent(store)
            for _ in range(2):
                intake.note("refund policy", "Refunds over 50 dollars need manager approval.")
                decision = planner.decide("refund policy")
            self.assertEqual(decision.count("manager approval"), 1)
            self.assertEqual(len(store.records), 2)
