"""Typed transport for this pilot. No robot controller or task policy.

SimpleAgent expects a JSON string containing an action containing another
JSON string. Ask for typed numeric fields and serialize them mechanically.
The CLI receives only the benchmark messages and numbered observations.
"""

import asyncio
import base64
from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from types import SimpleNamespace


MODEL = "gpt-6.1-sol"
FORMAT = "Outer response format only. For SimpleAgent submit_action, set the outer tool_calls item name to MoveFlange with the waypoints in the typed waypoints array, or SubmitPainting with an empty array. Set arguments_json to '{}' for both. The adapter serializes them into submit_action. For other declared tools use arguments_json as usual and waypoints=[]."
FEATURES_OFF = ("shell_tool", "unified_exec", "apps", "plugins", "multi_agent",
                "image_generation", "browser_use", "computer_use", "memories")


def typed_schema(schema):
    adapted = deepcopy(schema)
    item = adapted["properties"]["tool_calls"]["items"]
    names = item["properties"]["name"].get("enum", [])
    if "submit_action" not in names:
        return adapted, False
    names.remove("submit_action")
    names.extend(["MoveFlange", "SubmitPainting"])
    item["required"].append("waypoints")

    def vector(n):
        return dict(type="array", items={"type": "number"}, minItems=n, maxItems=n)

    item["properties"]["waypoints"] = dict(type="array", items=dict(
        type="object", additionalProperties=False,
        required=["position_m", "orientation_xyzw", "duration_s"],
        properties=dict(position_m=vector(3), orientation_xyzw=vector(4),
                        duration_s={"type": "number"})))
    return adapted, True


def pack(response, typed):
    """Return an ordinary SimpleAgent response without clipping or filling poses."""
    result = deepcopy(response)
    for call in result["tool_calls"]:
        points = call.pop("waypoints", [])
        if typed and call["name"] in ("MoveFlange", "SubmitPainting"):
            args = {}
            if call["name"] == "MoveFlange":
                args["waypointsJson"] = json.dumps({"waypoints": points}, separators=(",", ":"))
            action = {"name": call["name"], "arguments": args}
            call["name"] = "submit_action"
            call["arguments_json"] = json.dumps({
                "format": "tool_call", "content": json.dumps(action, separators=(",", ":"))
            }, separators=(",", ":"))
        else:
            json.loads(call["arguments_json"])
    return json.dumps(result, ensure_ascii=False)


def one_request(inputs, schema):
    """Same-machine equivalent of the pilot's separate host worker."""
    exe = shutil.which("codex")
    if not exe:
        raise RuntimeError("Install the CLI and sign in with ChatGPT before starting")
    env = {k: os.environ[k] for k in ("PATH", "HOME", "TMPDIR", "USER", "LANG", "CODEX_HOME")
           if k in os.environ}
    cmd = [exe, "exec", "--ignore-user-config", "--skip-git-repo-check", "--ephemeral",
           "--sandbox", "read-only", "--json", "-m", MODEL,
           "-c", 'forced_login_method="chatgpt"', "-c", 'model_reasoning_effort="low"',
           "-c", 'web_search="disabled"', "-c", "project_doc_max_bytes=0"]
    for feature in FEATURES_OFF:
        cmd.extend(["-c", f"features.{feature}=false"])
    adjusted, typed = typed_schema(schema)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "schema.json").write_text(json.dumps(adjusted), encoding="utf-8")
        cmd.extend(["--output-schema", "schema.json"])
        text, n = [], 0
        for item in inputs:
            if "text" in item:
                text.append(item["text"])
                continue
            n += 1
            header, encoded = item["url"].split(",", 1)
            ext = {"data:image/png;base64": "png", "data:image/jpeg;base64": "jpg"}[header]
            filename = f"frame{n:03d}.{ext}"
            (root / filename).write_bytes(base64.b64decode(encoded, validate=True))
            cmd.extend(["--image", filename])
            text.append(f"[Attached image {n} in input order]")
        if typed:
            text.append(FORMAT)
        done = subprocess.run([*cmd, "-"], cwd=root, input="\n".join(text), env=env,
                              capture_output=True, text=True, timeout=720, check=True)
    answer = usage = None
    for line in done.stdout.splitlines():
        event = json.loads(line)
        if event["type"] == "item.completed":
            item = event["item"]
            if item["type"] == "agent_message":
                answer = json.loads(item["text"])
            elif item["type"] != "reasoning":
                raise RuntimeError("Unexpected tool event")
        if event["type"] == "turn.completed":
            usage = event["usage"]
    if answer is None or usage is None:
        raise RuntimeError("Incomplete model response")
    usage["total_tokens"] = usage["input_tokens"] + usage["output_tokens"]
    return pack(answer, typed), usage


async def complete(self, request):
    """Injected only into the pinned evaluation process by session.py."""
    inputs = self._inputs(request, SimpleNamespace(
        TextInput=lambda text: dict(text=text), ImageInput=lambda url: dict(url=url)))
    raw, usage = await asyncio.to_thread(one_request, inputs, self._schema(request))
    self.last_response_metadata = dict(transport="local-codex-exec", model=self.model,
                                       sdk_usage={"total": usage}, assistant_raw=raw)
    return self._parse(raw, request)
