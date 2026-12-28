#!/usr/bin/env python3
"""VIDEO 11 — owner-run fixed API probe arm for a temp-config Maya server on LAN-TOOL-HOST.

RUN ONLY INSIDE THE OWNER-RUN BOOK (`owner-bench-ep11.sh`) while a temp variant server is up.
These are CONTROLLED A/B API PROBES under a temp config, separate from official `maya.py --bench`:
same prompts/settings both variants, greedy temperature 0, thinking off, 256 new tokens, single stream.

Stages:
  warm-up (not counted): short answer so the prompt/decode paths are warm;
  ordinary prose: 3 fixed prompts, 3 answers;
  code/structured: 3 fixed prompts, 3 answers;
  long-context repeat 64K and 256K: fixed calibrated prompt -> cold read + immediate cached repeat;
  nvidia-smi snapshots per GPU before/after stages;
  engine-log request summaries: exact `DSpark K of D` and all drafts `drafts K of D kept`.

Stores prompt specs + sha256 only (not prompt bodies); short answer head/tail only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import statistics
import subprocess
import time
import urllib.request
from pathlib import Path

MODEL = "dsv4-1214"
OVERHEAD_TOKENS = 4  # observed server chat-template overhead for a single user turn (VIDEO 10 & 2026-12-27 probes)

ORDINARY_PROMPTS = [
    "Write about 220 words of plain English narrative prose describing a rainy morning at a small mountain market town. Use ordinary sentences and paragraphs only; no lists, no code, no headings, no dialogue.",
    "Write about 220 words of plain English narrative prose describing a quiet railway station just before the last evening train. Use ordinary sentences and paragraphs only; no lists, no code, no headings, no dialogue.",
    "Write about 220 words of plain English narrative prose describing a village bakery on a cold winter afternoon. Use ordinary sentences and paragraphs only; no lists, no code, no headings, no dialogue.",
]

CODE_PROMPTS = [
    "Write a Python function that flattens a nested JSON dictionary into dotted keys, with type hints and a docstring.",
    "Write a SQL query that returns the top three departments by average salary from employees(department, salary), with a short explanation.",
    "Write a complete HTML page with a canvas that draws a bouncing ball animation in JavaScript.",
]

WARMUP_PROMPT = "Reply with the single word READY."

SUMMARY_QUESTION = (
    "In two plain-English paragraphs, summarize the article above. Do not use bullet points, "
    "headings, or code. Mention at least three concrete details from the text."
)

ARTICLE_PARAS = [
    "At the upper end of the valley, a stone railway station keeps a single platform beside the river. The stationmaster opens the ticket window at six, writes the first departure time in chalk, and checks that the signal lamp on the eastern post still burns green before the narrow-gauge train arrives from the quarry.",
    "A timber warehouse stands across the tracks with a slate roof and two loading doors. Porters stack crates of pine boards beside the weighing scale, note each bundle in a hardback ledger, and compare the figures against the wagon bill while the morning mist drains slowly off the hillside.",
    "In a shed behind the water tower, a mechanic repairs brass signal bells and worn brake rods. The workbench holds a vice, a tin of grease, and a row of numbered screws; most repairs take an afternoon, though a cracked casting can wait on the shelf until the foundry delivers a replacement.",
    "The station tea room serves workers, passengers, and the school groups that walk down from the village on Fridays. Steam from the urn fogs the window above the counter, and the keeper wipes the glass twice each morning before setting out cups, a loaf of dark bread, and a jar of plum preserve.",
    "A narrow footbridge crosses the river below the signal box. Hikers leave their bicycles against the stone wall and climb the path toward the ridge, pausing to watch the water turn silver where it passes over a low weir. On wet days the wooden handrail is slick, so the caretaker ties a warning rope across the south entrance.",
    "The valley weather office records temperature, rainfall, and wind every hour from a small booth above the orchard. Its paper charts feed a public board on the station wall, where the stationmaster marks whether the mountain road is open. When the barometer drops below a fixed line, the afternoon train carries fewer wagons and the freight crew delays loading.",
    "Every evening a lamp inspector walks the platform and the siding with a pocket notebook. Broken lamps are tagged in red and collected by the maintenance crew after sunrise; the route ends at the bridge beacon, where the keeper signs a slip confirming that the reflector still faces the curve.",
    "On Sundays the station closes early, and the waiting room becomes a meeting place for the valley choir. Chairs are arranged in two rows beside the stove, old timetables cover one wall, and the stationmaster locks the dispatch office before the last singers leave. The empty platform stays lit only by the single lamp over the ticket desk.",
]

SETTINGS = {
    "temperature": 0,
    "max_tokens": 256,
    "reasoning_effort": "none",
    "chat_template_kwargs": {"enable_thinking": False},
    "stream": False,
}

BASE = "http://127.0.0.1:8090"


def http_json(url: str, payload: dict | None = None, timeout: int = 300) -> dict:
    if payload is None:
        req = urllib.request.Request(url)
    else:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def tokenize_count(base: str, text: str, timeout: int = 300) -> int:
    return int(
        http_json(base + "/tokenize", {"content": text}, timeout=timeout)["count"]
    )


def tokenize_ids(base: str, text: str, timeout: int = 300) -> list[int]:
    return list(
        http_json(base + "/tokenize", {"content": text}, timeout=timeout)["tokens"]
    )


def detokenize(base: str, ids: list[int], timeout: int = 300) -> str:
    return http_json(base + "/detokenize", {"tokens": ids}, timeout=timeout)["content"]


def build_article_text(repeat: int) -> str:
    return "\n\n".join(ARTICLE_PARAS[i % len(ARTICLE_PARAS)] for i in range(repeat))


def make_cold_prompt(
    base: str,
    target_prompt_tokens: int,
    question: str,
    repeats: int,
    opening: str,
    tolerance: int = 12,
) -> tuple[str, dict]:
    target_content = target_prompt_tokens - OVERHEAD_TOKENS
    open_tokens = tokenize_count(base, opening) if opening else 0
    q_tokens = tokenize_count(base, question)
    article_text = build_article_text(repeats)
    ids = tokenize_ids(base, article_text, timeout=600)
    need_article = target_content - open_tokens - q_tokens - 2
    if need_article < 1 or len(ids) < need_article:
        raise RuntimeError(f"article too short/need={need_article} ids={len(ids)}")
    content = ""
    actual = None
    for _ in range(8):
        body = detokenize(base, ids[:need_article], timeout=600)
        content = (opening + "\n\n" if opening else "") + body + "\n\n" + question
        actual = tokenize_count(base, content, timeout=600)
        delta = target_content - actual
        if abs(delta) <= tolerance:
            break
        need_article += delta
        if need_article < 1:
            raise RuntimeError("need_article fell below 1 during calibration")
    if actual is None:
        raise RuntimeError("calibration failed")
    return content, {
        "requested_prompt_tokens": target_prompt_tokens,
        "tokenize_content_count": actual,
        "expected_prompt_n": actual + OVERHEAD_TOKENS,
        "opening_tokens": open_tokens,
        "question_tokens": q_tokens,
        "article_tokens_used": need_article,
        "chars": len(content),
        "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
    }


def chat(base: str, prompt: str, max_tokens: int = 256) -> dict:
    body = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
        "max_tokens": max_tokens,
        "reasoning_effort": "none",
        "chat_template_kwargs": {"enable_thinking": False},
        "stream": False,
    }
    req = urllib.request.Request(
        base + "/v1/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=1800) as resp:
            out = json.loads(resp.read().decode("utf-8"))
        elapsed = time.time() - t0
        t = out.get("timings", {}) or {}
        u = out.get("usage", {}) or {}
        choice = (out.get("choices") or [{}])[0]
        text = choice.get("message", {}).get("content", "") or ""
        return {
            "ok": True,
            "wall_s": round(elapsed, 3),
            "prompt_n": u.get("prompt_tokens", t.get("prompt_n")),
            "completion_n": u.get("completion_tokens", t.get("predicted_n")),
            "cached_tokens_usage": (u.get("prompt_tokens_details") or {}).get(
                "cached_tokens"
            ),
            "prompt_ms": t.get("prompt_ms"),
            "prompt_per_second": t.get("prompt_per_second"),
            "prompt_per_token_ms": t.get("prompt_per_token_ms"),
            "predicted_ms": t.get("predicted_ms"),
            "predicted_per_second": t.get("predicted_per_second"),
            "predicted_per_token_ms": t.get("predicted_per_token_ms"),
            "cache_n": t.get("cache_n"),
            "draft_n": t.get("draft_n"),
            "draft_n_accepted": t.get("draft_n_accepted"),
            "finish_reason": choice.get("finish_reason"),
            "content_head": text[:90].replace("\n", " "),
            "content_tail": text[-60:].replace("\n", " "),
            "content_len": len(text),
        }
    except Exception as e:  # noqa: BLE001
        return {
            "ok": False,
            "wall_s": round(time.time() - t0, 3),
            "error": repr(e)[:800],
        }


def pct(arr: list[float], p: float) -> float | None:
    if not arr:
        return None
    a = sorted(arr)
    return a[int(p * (len(a) - 1))]


def summarize_rows(rows: list[dict], key: str) -> dict:
    ok = [r for r in rows if r.get("ok") and r.get(key) is not None]
    vals = [float(r[key]) for r in ok]
    dk = sum(r.get("draft_n_accepted") or 0 for r in ok)
    dd = sum(r.get("draft_n") or 0 for r in ok)
    return {
        "n": len(rows),
        "ok": len(ok),
        "median": round(statistics.median(vals), 2) if vals else None,
        "min": round(min(vals), 2) if vals else None,
        "max": round(max(vals), 2) if vals else None,
        "p10": round(pct(vals, 0.10), 2) if vals else None,
        "p90": round(pct(vals, 0.90), 2) if vals else None,
        "draft_accepted": dk,
        "draft_drawn": dd,
        "draft_pct": round(100.0 * dk / dd, 2) if dd else None,
        "prompt_n_values": sorted(
            {r.get("prompt_n") for r in ok if r.get("prompt_n") is not None}
        ),
        "completion_n_values": sorted(
            {r.get("completion_n") for r in ok if r.get("completion_n") is not None}
        ),
        "values": [round(float(r[key]), 2) for r in ok],
    }


def nvidia_smi() -> list[dict]:
    try:
        rows = (
            subprocess.check_output(
                [
                    "nvidia-smi",
                    "--query-gpu=index,name,memory.total,memory.used,memory.free,power.draw,utilization.gpu",
                    "--format=csv,noheader,nounits",
                ],
                text=True,
                timeout=15,
            )
            .strip()
            .splitlines()
        )
        out = []
        for row in rows:
            f = [x.strip() for x in row.split(",")]
            if len(f) >= 7:
                out.append(
                    {
                        "index": int(f[0]),
                        "name": f[1],
                        "total_mib": int(float(f[2])),
                        "used_mib": int(float(f[3])),
                        "free_mib": int(float(f[4])),
                        "power_w": float(f[5]),
                        "util_pct": int(float(f[6])),
                    }
                )
        return out
    except Exception as e:  # noqa: BLE001
        return [{"error": repr(e)[:300]}]


REQ_RE = re.compile(
    r"maya ds4 serve: request (\d+): prompt (\d+) tokens = (\d+) reused \+ (\d+) read in (\d+) ms \(([0-9.]+) tok/s\), "
    r"(\d+) generated in (\d+) ms \(([0-9.]+) tok/s(?:, (\d+) conversations running)?; drafts (\d+) of (\d+) kept"
    r"(?:, DSpark (\d+) of (\d+))?(?:, lookup (\d+) of (\d+))?\)"
)


def parse_engine_log(path: Path) -> dict:
    if not path.exists():
        return {"path": str(path), "exists": False, "requests": 0}
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    rows = []
    unmatched = []
    for i, l in enumerate(lines):
        if "maya ds4 serve: request " in l:
            mm = REQ_RE.search(l)
            if mm:
                rows.append(
                    {
                        "req": int(mm.group(1)),
                        "prompt": int(mm.group(2)),
                        "reused": int(mm.group(3)),
                        "read": int(mm.group(4)),
                        "read_ms": int(mm.group(5)),
                        "pp": float(mm.group(6)),
                        "gen": int(mm.group(7)),
                        "gen_ms": int(mm.group(8)),
                        "tg": float(mm.group(9)),
                        "conversations": int(mm.group(10))
                        if mm.group(10) is not None
                        else None,
                        "kept": int(mm.group(11)),
                        "drawn": int(mm.group(12)),
                        "dspark_kept": int(mm.group(13))
                        if mm.group(13) is not None
                        else None,
                        "dspark_drawn": int(mm.group(14))
                        if mm.group(14) is not None
                        else None,
                        "lookup_kept": int(mm.group(15))
                        if mm.group(15) is not None
                        else None,
                        "lookup_drawn": int(mm.group(16))
                        if mm.group(16) is not None
                        else None,
                        "line_no": i + 1,
                        "raw": l[:340],
                    }
                )
            else:
                unmatched.append(l[:260])
    dsp = [r for r in rows if r["dspark_kept"] is not None]
    out = {
        "path": str(path),
        "exists": True,
        "line_count": len(lines),
        "requests": len(rows),
        "unmatched_samples": unmatched[:5],
        "dspark_pairs": len(dsp),
        "dspark_kept": sum(r["dspark_kept"] for r in dsp),
        "dspark_drawn": sum(r["dspark_drawn"] for r in dsp),
        "dspark_pct": round(
            100.0
            * sum(r["dspark_kept"] for r in dsp)
            / sum(r["dspark_drawn"] for r in dsp),
            2,
        )
        if dsp and sum(r["dspark_drawn"] for r in dsp)
        else None,
        "drafts_kept": sum(r["kept"] for r in rows),
        "drafts_drawn": sum(r["drawn"] for r in rows),
        "drafts_pct": round(
            100.0 * sum(r["kept"] for r in rows) / sum(r["drawn"] for r in rows), 2
        )
        if rows and sum(r["drawn"] for r in rows)
        else None,
        "rows": rows,
    }
    return out


def save(out: dict, out_path: Path) -> None:
    out["saved_at_local"] = time.strftime("%Y-%m-%d %H:%M:%S")
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("saved", out_path, flush=True)


def plan() -> None:
    print("VIDEO 11 owner-run API probe plan (no server contact):")
    print("  settings:", json.dumps(SETTINGS))
    print("  warm-up:", WARMUP_PROMPT)
    print("  ordinary prompts:", len(ORDINARY_PROMPTS))
    for i, p in enumerate(ORDINARY_PROMPTS, 1):
        print(f"    ordinary {i}: {p[:80]}")
    print("  code/structured prompts:", len(CODE_PROMPTS))
    for i, p in enumerate(CODE_PROMPTS, 1):
        print(f"    code {i}: {p[:80]}")
    print(
        "  long-context targets: 65536 and 262144 prompt tokens (cold read + immediate identical repeat)"
    )
    print(
        "  VRAM snapshots: nvidia-smi before / after warm-up / short classes / 64K / 256K / end"
    )
    print("  engine log exact fields: drafts kept/drawn, DSpark kept/drawn")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=["LIVE_DSPARK_ON", "DSPARK_OFF"])
    ap.add_argument("--out", type=Path)
    ap.add_argument("--engine-log", type=Path)
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--cold-start-s", type=float, default=None)
    ap.add_argument("--started-epoch", type=float, default=None)
    ap.add_argument(
        "--depth-only",
        action="store_true",
        help="run warm-up + long-context 64K/256K cases only",
    )
    ap.add_argument("--plan", action="store_true")
    args = ap.parse_args()
    if args.plan:
        plan()
        return
    if not args.variant or not args.out:
        ap.error("--variant and --out are required unless --plan")
    out_path = args.out
    base = args.base.rstrip("/")

    out = {
        "episode": "VIDEO 11",
        "stamp": "2026-12-27",
        "label": "CONTROLLED A/B API PROBE ARM on owner-run temp-config Maya server; greedy temp 0, thinking off, single stream; not official maya.py --bench",
        "variant": args.variant,
        "server_url": base,
        "model": MODEL,
        "settings": SETTINGS,
        "cold_start_s_owner_measured": args.cold_start_s,
        "started_epoch": args.started_epoch,
        "health_at_probe_start": None,
        "props_at_probe_start": None,
        "stages": {},
        "vram_snapshots": {},
        "engine_log": {},
    }
    try:
        out["health_at_probe_start"] = http_json(base + "/health", timeout=15)
        props = http_json(base + "/props", timeout=15)
        out["props_at_probe_start"] = {
            "total_slots": props.get("total_slots"),
            "model_alias": props.get("model_alias"),
            "n_ctx": props.get("default_generation_settings", {}).get("n_ctx"),
            "build_info": props.get("build_info"),
        }
    except Exception as e:  # noqa: BLE001
        out["start_meta_error"] = repr(e)[:500]
        save(out, out_path)
        raise SystemExit("probe server metadata unavailable: " + repr(e)[:500])
    out["vram_snapshots"]["before"] = nvidia_smi()

    # ---- warm-up (not counted) ----
    stage = {"started_local": time.strftime("%Y-%m-%d %H:%M:%S")}
    w = chat(base, WARMUP_PROMPT, max_tokens=32)
    w.update({"prompt_head": WARMUP_PROMPT[:80]})
    stage["warmup"] = w
    out["vram_snapshots"]["after_warmup"] = nvidia_smi()
    print(
        f"warmup: ok={w.get('ok')} TG={w.get('predicted_per_second')} completion={w.get('completion_n')} wall={w.get('wall_s')}",
        flush=True,
    )
    out["stages"]["warmup"] = stage

    if args.depth_only:
        print("depth-only mode: skipping ordinary/code probes", flush=True)
    else:
        # ---- ordinary prose: 3 prompts, 3 answers ----
        stage = {"started_local": time.strftime("%Y-%m-%d %H:%M:%S")}
        ordinary_rows = []
        for i, prompt in enumerate(ORDINARY_PROMPTS, start=1):
            r = chat(base, prompt, 256)
            r.update({"ordinary_id": i, "prompt_head": prompt[:70]})
            ordinary_rows.append(r)
            print(
                f"ordinary {i}: ok={r.get('ok')} TG={r.get('predicted_per_second')} draft={r.get('draft_n_accepted')}/{r.get('draft_n')} wall={r.get('wall_s')}",
                flush=True,
            )
        stage["rows"] = ordinary_rows
        stage["summary"] = summarize_rows(ordinary_rows, "predicted_per_second")
        stage["finished_local"] = time.strftime("%Y-%m-%d %H:%M:%S")
        out["stages"]["ordinary"] = stage
        out["vram_snapshots"]["after_ordinary"] = nvidia_smi()
        save(out, out_path)

        # ---- code/structured: 3 prompts, 3 answers ----
        stage = {"started_local": time.strftime("%Y-%m-%d %H:%M:%S")}
        code_rows = []
        for i, prompt in enumerate(CODE_PROMPTS, start=1):
            r = chat(base, prompt, 256)
            r.update({"code_id": i, "prompt_head": prompt[:70]})
            code_rows.append(r)
            print(
                f"code/structured {i}: ok={r.get('ok')} TG={r.get('predicted_per_second')} draft={r.get('draft_n_accepted')}/{r.get('draft_n')} wall={r.get('wall_s')}",
                flush=True,
            )
        stage["rows"] = code_rows
        stage["summary"] = summarize_rows(code_rows, "predicted_per_second")
        stage["finished_local"] = time.strftime("%Y-%m-%d %H:%M:%S")
        out["stages"]["code_structured"] = stage
        out["vram_snapshots"]["after_code_structured"] = nvidia_smi()
        save(out, out_path)

    # ---- long-context repeat: 64K then 256K ----
    stage = {"started_local": time.strftime("%Y-%m-%d %H:%M:%S"), "cases": {}}
    for label, target, repeats in (
        ("DEPTH_64K", 65536, 1100),
        ("DEPTH_256K", 262144, 4400),
    ):
        row = {"label": label, "target_prompt_tokens": target}
        try:
            opening = (
                f"Depth probe {label} variant {args.variant}. This opening line is unique to this probe "
                "so the first read is cold and does not reuse another prompt's prefix."
            )
            print(
                f"{label}: calibrating fixed prompt to ~{target} tokens ...", flush=True
            )
            content, spec = make_cold_prompt(
                base, target, SUMMARY_QUESTION, repeats, opening, tolerance=12
            )
            row["spec"] = spec
            print(
                f"{label}: expected prompt_n={spec['expected_prompt_n']} chars={spec['chars']} sha={spec['sha256'][:12]}",
                flush=True,
            )
            first = chat(base, content, 256)
            print(
                f"{label} cold: ok={first.get('ok')} prompt_n={first.get('prompt_n')} cached={first.get('cached_tokens_usage')} PP={first.get('prompt_per_second')} prompt_ms={first.get('prompt_ms')} TG={first.get('predicted_per_second')} draft={first.get('draft_n_accepted')}/{first.get('draft_n')} wall={first.get('wall_s')}",
                flush=True,
            )
            second = chat(base, content, 256)
            print(
                f"{label} repeat: ok={second.get('ok')} prompt_n={second.get('prompt_n')} cached={second.get('cached_tokens_usage')} PP={second.get('prompt_per_second')} prompt_ms={second.get('prompt_ms')} TG={second.get('predicted_per_second')} draft={second.get('draft_n_accepted')}/{second.get('draft_n')} wall={second.get('wall_s')}",
                flush=True,
            )
            row["cold"] = first
            row["repeat_cached"] = second
            out["vram_snapshots"][f"after_{label.lower()}"] = nvidia_smi()
        except Exception as e:  # noqa: BLE001
            row["error"] = repr(e)[:1000]
            print(f"{label}: ERROR {row['error']}", flush=True)
        stage["cases"][label] = row
        out["stages"]["long_context"] = stage
        save(out, out_path)
    stage["finished_local"] = time.strftime("%Y-%m-%d %H:%M:%S")
    out["vram_snapshots"]["end"] = nvidia_smi()

    # ---- engine log summaries (exact DSpark vs all drafts fields) ----
    eng = parse_engine_log(args.engine_log) if args.engine_log else {"exists": False}
    out["engine_log"] = eng
    save(out, out_path)


if __name__ == "__main__":
    main()
