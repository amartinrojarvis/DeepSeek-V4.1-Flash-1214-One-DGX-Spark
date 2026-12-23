#!/usr/bin/env python3
"""Check visual isolation, prefix reuse and streaming. Uses synthetic text fixtures only."""
import argparse
import base64
import io
import json
import os
import re
import time
import urllib.request

from PIL import Image, ImageDraw, ImageFont


def screen(word, font):
    image = Image.new("RGB", (480, 192), "white")
    ImageDraw.Draw(image).text((240, 96), word, font=font, fill="#0a0a18", anchor="mm")
    png = io.BytesIO()
    image.save(png, format="PNG")
    url = "data:image/png;base64," + base64.b64encode(png.getvalue()).decode()
    return {"type": "image_url", "image_url": {"url": url}}


def payload(model, words, font):
    parts = [screen(word, font) for word in words]
    pad = "".join(f"Registro {i} validado, entrega completa, sin imagen adicional.\n" for i in range(280))
    parts.append({"type": "text", "text": pad + "\nPrueba 534. Read the two images at the beginning of my "
                  "message. Return only the two words, in order, separated by a space."})
    return {"model": model, "messages": [{"role": "user", "content": parts}],
            "reasoning_effort": "none", "temperature": 0, "max_tokens": 96,
            "stream": True, "stream_options": {"include_usage": True}}


def evaluate(stream, words, start):
    text = ""
    done = False
    finish = first = reply = None
    usage = {}
    for raw in stream:
        if not raw.startswith(b"data:"):
            continue
        if raw[5:].strip() == b"[DONE]":
            done = True
            break
        chunk = json.loads(raw[5:])
        if "error" in chunk:
            raise RuntimeError("stream error")
        reply = reply or chunk.get("id")
        usage = chunk.get("usage") or usage
        for choice in chunk.get("choices") or []:
            delta = choice.get("delta") or {}
            finish = choice.get("finish_reason") or finish
            if delta.get("content"):
                if first is None:
                    first = round(time.monotonic() - start, 3)
                text += delta["content"]
    return {"reply_id": reply, "ok": re.findall("[A-Z]+", text.upper()) == list(words),
            "stop": finish, "done": done, "elapsed": round(time.monotonic() - start, 3),
            "ttft": first, "prompt": usage.get("prompt_tokens"),
            "cached": (usage.get("prompt_tokens_details") or {}).get("cached_tokens"),
            "out": usage.get("completion_tokens")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--port", type=int, default=8888)
    parser.add_argument("--font", default="DejaVuSans-Bold.ttf")
    args = parser.parse_args()
    font = ImageFont.truetype(args.font, 80)
    headers = {"Content-Type": "application/json"}
    if os.getenv("OPENAI_API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["OPENAI_API_KEY"]
    url = f"http://127.0.0.1:{args.port}/v1/chat/completions"
    pairs = [("LIMA", "GATO"), ("LIMA", "GATO"), ("LIMA", "MESA"),
             ("MESA", "LIMA"), ("MESA", "LIMA")]
    passed = True
    for i, words in enumerate(pairs):
        data = json.dumps(payload(args.model, words, font)).encode()
        request = urllib.request.Request(url, data=data, headers=headers)
        start = time.monotonic()
        with urllib.request.urlopen(request, timeout=360) as response:
            row = evaluate(response, words, start)
        print(json.dumps(dict(case=i, **row)), flush=True)
        passed = passed and row["ok"] and row["done"] and row["stop"] == "stop"
        if i in (1, 4):
            passed = passed and (row["cached"] or 0) > 0
    return int(not passed)


if __name__ == "__main__":
    raise SystemExit(main())
