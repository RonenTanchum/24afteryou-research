"""Local transport checks. No login, network, Unity or device calls."""
import base64
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

if __package__:
    from . import transport
else:
    import transport


def schema():
    item = {"required": ["id", "name", "arguments_json"],
            "properties": {"name": {"enum": ["read_file", "submit_action"]}}}
    return {"properties": {"tool_calls": {"items": item}}}


def response(name, points=(), arguments="{}"):
    return {"text": "", "tool_calls": [{"id": "call", "name": name,
            "waypoints": list(points), "arguments_json": arguments}]}


class TransportTests(unittest.TestCase):
    def test_round_trip_preserves_each_number_and_order(self):
        original = schema()
        adapted, typed = transport.typed_schema(original)
        self.assertTrue(typed)
        self.assertEqual(original, schema())
        item = adapted["properties"]["tool_calls"]["items"]
        self.assertEqual(item["properties"]["name"]["enum"],
                         ["read_file", "MoveFlange", "SubmitPainting"])
        # Synthetic serialization sentinels. No motion is executed.
        points = [{"position_m": [0, -0.0, 0.123456789], "orientation_xyzw": [0, 1, 0, 0],
                   "duration_s": duration} for duration in (0.25, 0.10)]
        raw = transport.pack(response("MoveFlange", points), typed)
        call, = json.loads(raw)["tool_calls"]
        self.assertEqual(call["name"], "submit_action")
        self.assertNotIn("waypoints", call)
        envelope = json.loads(call["arguments_json"])
        self.assertEqual(envelope["format"], "tool_call")
        action = json.loads(envelope["content"])
        self.assertEqual(action["name"], "MoveFlange")
        self.assertEqual(json.loads(action["arguments"]["waypointsJson"]), {"waypoints": points})

    def test_submission_and_non_motion(self):
        raw = transport.pack(response("SubmitPainting"), True)
        envelope = json.loads(json.loads(raw)["tool_calls"][0]["arguments_json"])
        self.assertEqual(json.loads(envelope["content"]), {"name": "SubmitPainting", "arguments": {}})
        raw = transport.pack(response("read_file", arguments='{"page":2}'), True)
        self.assertEqual(json.loads(raw)["tool_calls"][0]["arguments_json"], '{"page":2}')
        with self.assertRaises(json.JSONDecodeError):
            transport.pack(response("read_file", arguments="{"), True)

    def test_summary_has_no_action_tool(self):
        summary = schema()
        del summary["properties"]["tool_calls"]["items"]["properties"]["name"]["enum"]
        self.assertEqual(transport.typed_schema(summary), (summary, False))
        msg = {"text": "example", "tool_calls": []}
        self.assertEqual(json.loads(transport.pack(msg, False)), msg)

    def test_offline_cli_packet(self):
        def fake_run(cmd, *, cwd, input, env, **kwargs):
            self.assertIn('forced_login_method="chatgpt"', cmd)
            self.assertNotIn("OPENAI_API_KEY", env)
            self.assertIn("--ephemeral", cmd)
            self.assertIn("--ignore-user-config", cmd)
            self.assertEqual(input, "question\n[Attached image 1 in input order]\n" + transport.FORMAT)
            self.assertEqual((cwd / "frame001.png").read_bytes(), data)
            self.assertEqual(json.loads((cwd / "schema.json").read_text()),
                             transport.typed_schema(schema())[0])
            events = [{"type": "item.completed", "item": {
                "type": "agent_message", "text": json.dumps(response("SubmitPainting"))}},
                {"type": "turn.completed", "usage": {"input_tokens": 2, "output_tokens": 3}}]
            return SimpleNamespace(stdout="\n".join(map(json.dumps, events)))

        data = (Path(__file__).parent / "target.png").read_bytes()
        packet = [{"text": "question"}, {"url": "data:image/png;base64," + base64.b64encode(data).decode()}]
        with patch.object(transport.shutil, "which", return_value="mock"), \
                patch.object(transport.subprocess, "run", side_effect=fake_run):
            raw, usage = transport.one_request(packet, schema())
        self.assertEqual(usage["total_tokens"], 5)
        self.assertEqual(json.loads(raw)["tool_calls"][0]["name"], "submit_action")


if __name__ == "__main__":
    unittest.main()
