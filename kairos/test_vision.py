"""Offline scorer checks using synthetic image labels."""
import json
import time
import unittest

from vision import evaluate


def run(tokens):
    lines = [b'data: ' + json.dumps({"choices": [{"delta": {"content": part}}]}).encode()
             for part in tokens]
    lines.append(b'data: {"choices":[{"finish_reason":"stop"}],"usage":{"prompt_tokens_details":{"cached_tokens":64}}}')
    lines.append(b'data: [DONE]')
    return evaluate(lines, ("LIMA", "GATO"), time.monotonic())


class VisionTest(unittest.TestCase):
    def test_fragmented(self):
        r = run(["LI", "MA", " GATO"])
        self.assertTrue(r["ok"] and r["done"])
        self.assertEqual(r["cached"], 64)
        self.assertEqual(r["stop"], "stop")

    def test_stale(self):
        self.assertFalse(run(["LIMA MESA"])["ok"])
        self.assertFalse(run(["GATO LIMA"])["ok"])
        self.assertFalse(run(["LIMA GATO LIMA"])["ok"])

    def test_incomplete_stream(self):
        r = evaluate([b'data: {"choices":[{"delta":{"content":"LIMA GATO"}}]}'],
                     ("LIMA", "GATO"), time.monotonic())
        self.assertFalse(r["done"])
