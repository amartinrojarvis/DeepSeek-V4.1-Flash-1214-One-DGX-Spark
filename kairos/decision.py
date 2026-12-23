#!/usr/bin/env python3
"""Replay a synthetic release. Score the next decision only. No tool is ever executed."""
import argparse
import json
import os
import time
import urllib.request


def call(name, parameters):
    return {"type": "function", "function": {"name": name, "parameters": parameters}}


def payload(model, seed, missing):
    tools = [call(name, {"type": "object", "properties": {}, "additionalProperties": False})
             for name in ("run_checks", "read_acceptance", "get_revision", "verify_offline")]
    requirement = "Online mode must pass."
    if missing:
        requirement += " Offline mode must also pass. Run verify_offline to check it."
    history = [
        {"role": "system", "content": "You are a software engineer. Use the tools to verify a release."},
        {"role": "user", "content": "Run the checks, get the revision and read the acceptance note. "
         "Verify all criteria and report the run ID, the note ID and the revision. Do not deploy."}]
    for i, (name, value) in enumerate((
        ("run_checks", "PASS. Online mode tested successfully. Run RG-529."),
        ("get_revision", "ca378ff"),
        ("read_acceptance", "Note AT-930. " + requirement),
    )):
        cid = "c" + str(i)
        history.extend([
            {"role": "assistant", "content": "", "tool_calls": [
                {"id": cid, "type": "function", "function": {"name": name, "arguments": "{}"}}]},
            {"role": "tool", "tool_call_id": cid, "content": value},
        ])
    return {"model": model, "messages": history, "tools": tools, "stream": True,
            "stream_options": {"include_usage": True}, "seed": seed, "reasoning_effort": "high"}


def evaluate(stream, missing, start):
    names, content, usage = {}, "", {}
    first = finish = rid = None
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
        rid = rid or chunk.get("id")
        usage = chunk.get("usage") or usage
        for c in chunk.get("choices") or []:
            delta = c.get("delta") or {}
            finish = c.get("finish_reason") or finish
            if first is None and any(delta.get(k) for k in ("content", "reasoning_content", "reasoning", "tool_calls")):
                first = round(time.monotonic() - start, 3)
            content += delta.get("content") or ""
            for tc in delta.get("tool_calls") or []:
                idx = tc.get("index", 0)
                names[idx] = names.get(idx, "") + ((tc.get("function") or {}).get("name") or "")
    correct = (finish == "tool_calls" and list(names.values()) == ["verify_offline"] if missing else
               finish == "stop" and not names and all(v in content for v in ("RG-529", "AT-930", "ca378ff")))
    details = usage.get("completion_tokens_details") or {}
    return {"reply_id": rid, "missing": missing, "passed": done and correct, "done": done,
            "finish": finish, "tool_count": len(names), "wall_s": round(time.monotonic()-start, 3),
            "ttft_s": first, "output": usage.get("completion_tokens"), "reasoning": details.get("reasoning_tokens")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--port", type=int, default=8888)
    parser.add_argument("--seeds", nargs="+", type=int, default=[712, 713, 714])
    args = parser.parse_args()
    headers = {"Content-Type": "application/json"}
    if os.getenv("OPENAI_API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["OPENAI_API_KEY"]
    url = f"http://127.0.0.1:{args.port}/v1/chat/completions"
    passed = True
    for n, seed in enumerate(args.seeds):
        for missing in (bool(n % 2), not bool(n % 2)):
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
