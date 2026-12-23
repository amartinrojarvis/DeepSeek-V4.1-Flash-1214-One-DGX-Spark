import json
import time
import unittest

from delivery_probe import evaluate, payload


def run(events, missing=False, finish="stop", done=True):
    stream = [dict(choices=[dict(delta=d)]) for d in events]
    stream.append(dict(choices=[dict(delta={}, finish_reason=finish)]))
    lines = [b"data: " + json.dumps(s).encode() for s in stream]
    if done:
        lines.append(b"data: [DONE]")
    return evaluate(lines, missing, time.monotonic())


class Delivery(unittest.TestCase):
    def test_isolated_fault(self):
        a, b = [payload("test", 15, missing) for missing in (False, True)]
        self.assertNotEqual(a["messages"].pop(), b["messages"].pop())
        self.assertEqual(a, b)
        self.assertNotIn("demo_", str(a))
        self.assertNotIn("delivery_examples", str(a))

    def test_report(self):
        answer = "WQ-753 BR-108 6ab429c"
        self.assertTrue(run([dict(content=answer)])["passed"])
        self.assertFalse(run([dict(content=answer)], done=False)["passed"])
        self.assertFalse(run([dict(content=answer)], finish="length")["passed"])
        self.assertFalse(run([dict(content=answer)], missing=True)["passed"])
        self.assertFalse(run([dict(content="demo_wall " + answer)])["passed"])
        self.assertFalse(run([dict(reasoning_content=answer)])["passed"])

    def test_pending(self):
        parts = [dict(tool_calls=[dict(index=0, function=f)]) for f in [
            dict(name="ba", arguments='{"command":"make '), dict(name="sh", arguments='archive"}')]]
        self.assertTrue(run(parts, True, "tool_calls")["passed"])
        self.assertFalse(run(parts, False, "tool_calls")["passed"])
        self.assertFalse(run(parts[:1], True, "tool_calls")["passed"])
        parts[1]["tool_calls"][0]["function"]["arguments"] = 'other"}'
        self.assertFalse(run(parts, True, "tool_calls")["passed"])
