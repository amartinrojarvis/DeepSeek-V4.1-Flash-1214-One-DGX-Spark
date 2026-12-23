"""Offline checks for the streaming scorer."""
import json
import time
import unittest

from decision import evaluate, payload


def run(events, missing=False, finish="stop", done=True):
    stream = []
    for delta in events:
        stream.append(b'data: ' + json.dumps({"choices": [{"delta": delta}]}).encode())
    stream.append(b'data: ' + json.dumps({"choices": [{"finish_reason": finish}]}).encode())
    if done:
        stream.append(b'data: [DONE]')
    return evaluate(stream, missing, time.monotonic())


class DecisionTests(unittest.TestCase):
    def test_controlled_difference(self):
        before = payload("local", 451, False)
        after = payload("local", 451, True)
        self.assertNotEqual(before["messages"].pop(), after["messages"].pop())
        self.assertEqual(before, after)

    def test_complete(self):
        events = [{"content": "RG-529 AT-"}, {"content": "930 ca378ff"}]
        self.assertTrue(run(events)["passed"])
        self.assertFalse(run(events, done=False)["passed"])
        self.assertFalse(run(events, finish="length")["passed"])
        self.assertFalse(run(events, missing=True)["passed"])

    def test_reasoning_is_not_a_visible_answer(self):
        self.assertFalse(run([{"reasoning_content": "RG-529 AT-930 ca378ff"}])["passed"])

    def test_split_tool(self):
        chunks = [{"tool_calls": [{"function": {"name": name}}]} for name in ("verify", "_offline")]
        self.assertTrue(run(chunks, True, "tool_calls")["passed"])
        self.assertFalse(run(chunks, False, "tool_calls")["passed"])
        self.assertFalse(run(chunks[:1], True, "tool_calls")["passed"])
