# Shared memory agents

Three agents share one memory. Intake records facts, the planner decides
from those facts and writes the decision back, and the auditor prints the
trace of who wrote what. A fresh planner session reads the same store, so
nothing has to be pasted into its prompt.

## Run

```bash
python3 demo.py
python3 -m unittest discover tests
```

## Meko

Set `MEKO_API_KEY` and `MEKO_DATAPACK_ID` and the same code writes to a
Meko datapack through https://mcp.mekodata.ai/mcp (memory_add and
memory_search) instead of the local JSON file. The local store exists so
the demo and tests run with no account. Signup at mekodata.ai provisions a
default datapack and an API token; the datapack UUID is in the dashboard
URL at cloud.mekodata.ai/datapacks/<uuid>.

## Status

Built for ContextCon: Remember Everything (Yugabyte, HackerEarth).
Submissions close 17 January 2027, 11:59 PM PT. Still needed before
submitting: a HackerEarth registration, a Meko account to verify the
endpoint calls against the live service, a public repository, and a demo
video under 5 minutes.
