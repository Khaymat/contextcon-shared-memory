# Demo video script, target 3 minutes

0:00 Problem. Three agents, one workflow, each starts empty. Show the
README first paragraph.

0:30 Code. Open shared_memory/agents.py. Intake writes facts, planner
searches and writes its decision back, auditor prints the trace. Open
shared_memory/store.py at MekoStore: memory_add and memory_search over
the Meko MCP server, keys from MEKO_API_KEY and MEKO_DATAPACK_ID.

1:30 Run. Delete demo-memory.json, run python3 demo.py. Point at the
plan citing both intake facts, then the trace lines with timestamps.

2:15 Rerun. Run python3 demo.py again. Same output, no duplicated
facts. The store keeps one copy of each record.

2:40 Tests. Run python3 -m unittest discover tests. Six tests pass,
including the fake-transport Meko test and the rerun dedupe test.

3:00 Close. With Meko keys set, the same three agents share a datapack
instead of a file, and a new session picks up where the last one left
off. That is the whole point: context that survives the session.
