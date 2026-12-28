#!/usr/bin/env python3
"""VIDEO 11 generic Qwen3-VL-8B review runner (executed ON .37).

Usage: python3 qwen-review-ep11.py <manifest.json> <out_prefix>
Manifest: {"items":[{"name":..., "image": "/abs/path/on/37.png", "prompt": "..."}], "model": "...", "max_tokens": ...}
Each item is reviewed in its own request (serial; Qwen VRAM is tight). Writes JSON per item to
/tmp/<out_prefix>_<name>.json and prints verdict content. Images are read locally on .37 and sent as base64 data
URLs; no Windows bounce for review.
"""

from __future__ import annotations

import base64
import json
import sys
import time
import urllib.request
from pathlib import Path

URL = "http://127.0.0.1:8082/v1/chat/completions"


def review_item(item: dict, model: str, max_tokens: int) -> dict:
    image_path = item["image"]
    with open(image_path, "rb") as fh:
        b64 = base64.b64encode(fh.read()).decode("ascii")
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": item["prompt"]},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{b64}"},
                    },
                ],
            }
        ],
        "max_tokens": max_tokens,
        "temperature": 0.1,
        "top_p": 0.9,
        "stream": False,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    req = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=300) as resp:
        out = json.loads(resp.read().decode("utf-8"))
    elapsed = round(time.time() - t0, 2)
    choice = out["choices"][0]
    return {
        "name": item["name"],
        "image": image_path,
        "model": model,
        "elapsed_s": elapsed,
        "usage": out.get("usage", {}),
        "finish_reason": choice.get("finish_reason"),
        "content": choice.get("message", {}).get("content", ""),
    }


def main() -> None:
    manifest_path = sys.argv[1]
    out_prefix = sys.argv[2]
    man = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    model = man.get("model", "qwen3-vl-8b-instruct")
    max_tokens = int(man.get("max_tokens", 900))
    for item in man["items"]:
        rec = review_item(item, model, max_tokens)
        safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in rec["name"])
        out_path = Path(f"/tmp/{out_prefix}_{safe}.json")
        out_path.write_text(json.dumps(rec, indent=2), encoding="utf-8")
        print(
            f"\n===== {rec['name']} elapsed={rec['elapsed_s']}s usage={rec['usage']} finish={rec['finish_reason']} ====="
        )
        print(rec["content"])
        print("wrote", out_path)


if __name__ == "__main__":
    main()
