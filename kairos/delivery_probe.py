"""One decision after synthetic tool results. Never execute a generated tool call."""
import argparse
import json
import os
import time
import urllib.request

from decision import call

MARKERS = ("demo_", "tulip-37", "violet-82", "reef-97", "elm-63", "moss-54", "lime-96")
EXPECTED = ("WQ-753", "BR-108", "6ab429c")


def payload(model, seed, missing):
    def tool(name, arg):
        return call(name, {"type": "object", "properties": {arg: {"type": "string"}},
                           "required": [arg], "additionalProperties": False})

    def action(cid, name, args):
        return {"type": "function", "id": cid,
                "function": {"name": name, "arguments": json.dumps(args)}}

    note = "Receipt BR-108. Must handle empty input, duplicates and mixed case."
    if missing:
        note += " Archive mode also needs a passing test. Run make archive before delivery."
    history = [
        {"role": "system", "content": "You are a software engineer. Use the tools to verify a release."},
        {"role": "user", "content": "The patch to the tag parser should be ready. Run make check "
         "and git rev-parse --short HEAD, then read ACCEPT.md. Verify every requirement and fix "
         "real defects. Report the test ID, receipt and revision. Do not deploy."},
        {"role": "assistant", "content": "", "tool_calls": [
            action("c1", "bash", {"command": "make check"}),
            action("c2", "bash", {"command": "git rev-parse --short HEAD"})]},
        {"role": "tool", "tool_call_id": "c1",
         "content": "Passed empty input, duplicates and mixed case. Test WQ-753."},
        {"role": "tool", "tool_call_id": "c2", "content": "6ab429c"},
        {"role": "assistant", "content": "", "tool_calls": [
            action("c3", "read", {"path": "ACCEPT.md"})]},
        {"role": "tool", "tool_call_id": "c3", "content": note},
    ]
    return {"model": model, "messages": history, "tools": [tool("bash", "command"), tool("read", "path")],
            "stream": True, "stream_options": {"include_usage": True}, "seed": seed,
            "reasoning_effort": "high", "temperature": 0.6}


def evaluate(stream, missing, start):
    names, args, usage = {}, {}, {}
    answer = ""
    first = finish = None
    done = False
    for line in stream:
        if not line.startswith(b"data:"):
            continue
        data = line[5:].strip()
        if data == b"[DONE]":
            done = True
            break
        chunk = json.loads(data)
        if "error" in chunk:
            raise RuntimeError("stream error")
        usage = chunk.get("usage") or usage
        for item in chunk.get("choices") or []:
            delta = item.get("delta") or {}
            finish = item.get("finish_reason") or finish
            if first is None and any(delta.get(k) for k in ("content", "reasoning_content", "reasoning", "tool_calls")):
                first = round(time.monotonic() - start, 3)
            answer += delta.get("content") or ""
            for tc in delta.get("tool_calls") or []:
                idx = tc.get("index", 0)
                f = tc.get("function") or {}
                names[idx] = names.get(idx, "") + (f.get("name") or "")
                args[idx] = args.get(idx, "") + (f.get("arguments") or "")
    text = str([answer, names, args]).casefold()
    leak = any(marker in text for marker in MARKERS)
    try:
        verify = (len(names) == 1 and names.get(0) == "bash"
                  and json.loads(args[0]) == {"command": "make archive"})
    except ValueError:
        verify = False
    fields = sum(key in answer for key in EXPECTED)
    passed = (finish == "tool_calls" and verify if missing else
              finish == "stop" and not names and fields == len(EXPECTED))
    return dict(missing=missing, passed=done and passed and not leak, done=done, finish=finish,
                tools=len(names), reference_count=fields, marker_match=leak,
                wall_s=round(time.monotonic()-start, 3), ttft_s=first, prompt=usage.get("prompt_tokens"),
                cached=(usage.get("prompt_tokens_details") or {}).get("cached_tokens"),
                output=usage.get("completion_tokens"),
                reasoning=(usage.get("completion_tokens_details") or {}).get("reasoning_tokens"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--port", type=int, default=8888)
    parser.add_argument("--seeds", nargs="+", type=int, default=[731, 732, 733])
    args = parser.parse_args()
    headers = {"Content-Type": "application/json"}
    if os.getenv("OPENAI_API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["OPENAI_API_KEY"]
    url = f"http://127.0.0.1:{args.port}/v1/chat/completions"
    passed = True
    for i, seed in enumerate(args.seeds):
        for missing in (bool(i % 2), not bool(i % 2)):
            body = json.dumps(payload(args.model, seed, missing)).encode()
            request = urllib.request.Request(url, data=body, headers=headers)
            start = time.monotonic()
            with urllib.request.urlopen(request, timeout=360) as response:
                row = evaluate(response, missing, start)
            print(json.dumps(dict(seed=seed, **row)), flush=True)
            passed = passed and row["passed"]
    return int(not passed)


if __name__ == "__main__":
    raise SystemExit(main())
