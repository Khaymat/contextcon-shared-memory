# ContextCon submission draft

Title: Shared memory agents on Meko

One line: Three agents share one Meko datapack. Intake records facts,
the planner decides from those facts, the auditor prints who wrote what.

Problem: Agents in one workflow each start with an empty context. Facts
one agent learns have to be pasted into the next agent's prompt, and
nobody can later say which agent knew what, or when.

What it does:
- IntakeAgent writes facts to the shared store with topic and timestamp.
- PlannerAgent searches the store for the topic, cites the facts it
  found in its decision, and writes the decision back to the same store.
- AuditorAgent prints the full trace for a topic in write order.
- A fresh planner session reads the same store. Nothing is pasted.
- Writing the same fact twice stores it once, so reruns stay clean.

How Meko is used: With MEKO_API_KEY and MEKO_DATAPACK_ID set, every
read and write goes to a Meko datapack through the remote MCP server at
https://mcp.mekodata.ai/mcp, using memory_add and memory_search. Each
record rides as JSON in the text field, with kind and topic in metadata,
so a search hit parses back into the same record shape. Without the
keys, the same code uses a local JSON file with the same record shape,
so the demo and tests run with no account.

Run it:
- python3 demo.py
- python3 -m unittest discover tests (6 tests)

Still needed before the form can be sent: HackerEarth registration, a
Meko account so the live endpoint calls can be verified, a public repo
URL, and a demo video under 5 minutes (script in DEMO_SCRIPT.md).
Submissions close 17 January 2027, 11:59 PM PT.
