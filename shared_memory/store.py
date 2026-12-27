import json
import os
import urllib.request
from pathlib import Path

MEKO_MCP_URL = "https://mcp.mekodata.ai/mcp"


class LocalStore:
    """JSON file store with the same shape the Meko datapack uses."""

    def __init__(self, path):
        self.path = Path(path)
        self.records = []
        if self.path.exists():
            self.records = json.loads(self.path.read_text())

    def put(self, record):
        key = (record["agent"], record["kind"], record["topic"],
               record["text"])
        for existing in self.records:
            if (existing["agent"], existing["kind"], existing["topic"],
                    existing["text"]) == key:
                return existing
        self.records.append(record)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.records, indent=2))
        return record

    def search(self, topic):
        needle = topic.lower()
        return [r for r in self.records if needle in r["topic"].lower()
                or needle in r["text"].lower()]


class MekoStore:
    """Meko datapack over its remote MCP server.

    Tool names and inputs follow the Meko MCP reference: memory_add takes
    text, agent_id, datapack_id and metadata; memory_search takes query,
    agent_id, datapack_id and limit. Records ride as JSON inside text so a
    search hit parses back into the same dict the local store returns.
    """

    def __init__(self, url=None, api_key=None, datapack_id=None, transport=None):
        self.url = url or os.environ.get("MEKO_MCP_URL", MEKO_MCP_URL)
        self.api_key = api_key or os.environ.get("MEKO_API_KEY", "")
        self.datapack_id = datapack_id or os.environ.get("MEKO_DATAPACK_ID", "")
        self.transport = transport or self._post
        if not self.api_key:
            raise ValueError("MEKO_API_KEY is not set")
        if not self.datapack_id:
            raise ValueError("MEKO_DATAPACK_ID is not set")

    def _post(self, body):
        request = urllib.request.Request(
            self.url, data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json",
                     "Accept": "application/json, text/event-stream",
                     "Authorization": f"Bearer {self.api_key}"})
        with urllib.request.urlopen(request, timeout=30) as response:
            raw = response.read().decode()
        for line in raw.splitlines():
            if line.startswith("data:"):
                return json.loads(line[5:].strip())
        return json.loads(raw)

    def _call(self, tool, arguments):
        reply = self.transport({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": tool, "arguments": arguments},
        })
        if "error" in reply:
            raise RuntimeError(f"{tool} failed: {reply['error']}")
        return reply.get("result", {})

    def put(self, record):
        self._call("memory_add", {
            "text": json.dumps(record),
            "agent_id": record["agent"],
            "datapack_id": self.datapack_id,
            "metadata": {"kind": record["kind"], "topic": record["topic"]},
        })
        return record

    def search(self, topic):
        result = self._call("memory_search", {
            "query": topic,
            "agent_id": "planner",
            "datapack_id": self.datapack_id,
            "limit": 50,
        })
        return [r for r in _records_from(result)
                if topic.lower() in r.get("topic", "").lower()
                or topic.lower() in r.get("text", "").lower()]


def _records_from(result):
    items = []
    for key in ("records", "memories", "results"):
        if isinstance(result.get(key), list):
            items = result[key]
            break
    if not items:
        for block in result.get("content", []):
            text = block.get("text", "") if isinstance(block, dict) else ""
            try:
                parsed = json.loads(text)
            except ValueError:
                continue
            if isinstance(parsed, list):
                items = parsed
                break
            if isinstance(parsed, dict):
                for key in ("records", "memories", "results"):
                    if isinstance(parsed.get(key), list):
                        items = parsed[key]
                        break
    records = []
    for item in items:
        if not isinstance(item, dict):
            continue
        text = item.get("text", "")
        try:
            record = json.loads(text)
        except (TypeError, ValueError):
            continue
        if isinstance(record, dict) and "kind" in record:
            records.append(record)
    return records


def open_store(path="memory.json"):
    if os.environ.get("MEKO_API_KEY"):
        return MekoStore()
    return LocalStore(path)
