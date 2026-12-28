#!/usr/bin/env python3
"""VIDEO 11 — deterministic Gap receipt calculation from FRESH 2026-12-27 capture.

Inputs:
  live/capture-2026-12-27.json             (fresh read-only .69 capture, 19:42:53 EST)
  references/deepseek-pricing-2026-12-27.md (official rates fetched 2026-12-27)
  ep-4 power basis: 667 W bench-load / ~300 W idle at stated $0.15/kWh, GPUs-only.

Output: live/receipt-recompute-2026-12-27.json (formula + values). Calculations, NOT invoices.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
LIVE = PACK / "live"
snap = json.loads((LIVE / "capture-2026-12-27.json").read_text(encoding="utf-8"))

ts = snap["token_savings"]
base = ts["bands"]["base"]
peak = ts["bands"]["peak"]
since = ts["since_epoch"]
captured = snap["captured_at_epoch"]
elapsed_s = captured - since
hours = elapsed_s / 3600.0
days = elapsed_s / 86400.0

inp = base["input"]  # cache MISS (uncached)
cached = base["cached"]  # cache HIT
outp = base["output"]
reqs = base["requests"]
prompt_total = inp + cached

# Official DeepSeek pricing page fetched 2026-12-27 (deepseek-flash = V4.1-Flash-1214).
rates = {
    "off_peak": {"hit": 0.003, "miss": 0.15, "out": 0.60},
    "peak": {"hit": 0.006, "miss": 0.30, "out": 1.20},
}


def bill(r: dict[str, float]) -> dict[str, float]:
    hit_usd = cached / 1e6 * r["hit"]
    miss_usd = inp / 1e6 * r["miss"]
    out_usd = outp / 1e6 * r["out"]
    total = hit_usd + miss_usd + out_usd
    return {
        "hit_usd": round(hit_usd, 4),
        "miss_usd": round(miss_usd, 4),
        "output_usd": round(out_usd, 4),
        "total_usd": round(total, 4),
        "total_usd_2dp": round(total, 2),
    }


off = bill(rates["off_peak"])
pk = bill(rates["peak"])

# Live idle snapshot GPU watts only (column 5 of nvidia-smi rows captured 19:42:53 EST).
gpu_idle_w = 0.0
for row in snap.get("nvidia_smi_rows", []):
    parts = [p.strip() for p in row.split(",")]
    if len(parts) > 5:
        try:
            gpu_idle_w += float(parts[5])
        except ValueError:
            pass

power = {
    "idle_300w_usd": round(0.300 * hours * 0.15, 4),
    "bench_667w_usd": round(0.667 * hours * 0.15, 4),
    "idle_300w_usd_2dp": round(0.300 * hours * 0.15, 2),
    "bench_667w_usd_2dp": round(0.667 * hours * 0.15, 2),
    "live_idle_snapshot_w_gpus_only": round(gpu_idle_w, 2),
    "live_idle_snapshot_usd": round(gpu_idle_w / 1000.0 * hours * 0.15, 4),
    "live_idle_snapshot_usd_2dp": round(gpu_idle_w / 1000.0 * hours * 0.15, 2),
}

# Daily rows aggregated from fresh meter snapshot (partial final day at capture time).
daily = []
for day, rows in sorted(ts["daily_rows"].items()):
    req = prompt = cch = out = 0
    clients = []
    for client, vals in rows.items():
        p, c, o, r = vals  # [prompt, cached, output, requests]
        req += r
        prompt += p
        cch += c
        out += o
        clients.append(client.split("\t")[-1] or "web")
    daily.append(
        {
            "day": day,
            "requests": req,
            "prompt": prompt,
            "cached": cch,
            "uncached": prompt - cch,
            "cached_pct": round(100.0 * cch / prompt, 2) if prompt else 0.0,
            "output": out,
            "clients": clients,
        }
    )

peak_bands_nonzero = any(peak[k] for k in ("input", "cached", "output", "requests"))

calc = {
    "captured_at_host": snap["captured_at_host"],
    "since_epoch": since,
    "since_iso_utc": datetime.fromtimestamp(since, tz=UTC).isoformat(),
    "elapsed_days": round(days, 2),
    "elapsed_hours": round(hours, 1),
    "requests": reqs,
    "uncached_input_cache_miss": inp,
    "cached_input_cache_hit": cached,
    "prompt_total": prompt_total,
    "cached_pct": round(100.0 * cached / prompt_total, 2) if prompt_total else None,
    "output": outp,
    "avg_prompt_per_request": round(prompt_total / reqs, 1) if reqs else None,
    "avg_output_per_request": round(outp / reqs, 1) if reqs else None,
    "peak_bands_nonzero": peak_bands_nonzero,
    "peak_bands": peak,
    "rates_usd_per_mtok": rates,
    "api_bill_off_peak": off,
    "api_bill_peak": pk,
    "electricity": power,
    "power_basis": {
        "bench_w": 667,
        "idle_w": 300,
        "usd_per_kwh": 0.15,
        "source": "06-benchmarks/video-04/RESULTS.md / PROJECT-STATE changelog 32 (measured 8-card mixed rig, GPUs-only) + stated $0.15/kWh",
        "honesty": "GPUs-only; excludes host CPU/RAM/fans; rig shared; range not invoice; live idle snapshot is GPUs-only reading at capture",
    },
    "daily_aggregated": daily,
    "daily_sum_requests": sum(d["requests"] for d in daily),
    "daily_sum_prompt": sum(d["prompt"] for d in daily),
    "daily_sum_cached": sum(d["cached"] for d in daily),
    "daily_sum_output": sum(d["output"] for d in daily),
    "concurrency_local_slots": snap["props_sanitized"]["total_slots"],
    "concurrency_api_limit": 2500,
    "model_identity": {
        "local_load_name": snap["health"]["model"],
        "local_model_label": snap["health"]["model_label"],
        "engine_version": snap["health"]["version"],
        "official_model_id": "deepseek-flash",
        "official_model_version": "DeepSeek-V4.1-Flash-1214",
        "official_pricing_url": "https://api-docs.deepseek.com/quick_start/pricing",
        "official_rate_limit_url": "https://api-docs.deepseek.com/quick_start/rate_limit",
    },
    "api_throughput_published": False,
    "gap_summary": {
        "model_gap": 0,
        "same_checkpoint": True,
        "off_peak_api_usd": off["total_usd_2dp"],
        "peak_api_usd": pk["total_usd_2dp"],
        "idle_power_usd": power["idle_300w_usd_2dp"],
        "bench_power_usd": power["bench_667w_usd_2dp"],
        "live_idle_snapshot_w": power["live_idle_snapshot_w_gpus_only"],
        "live_idle_snapshot_usd": power["live_idle_snapshot_usd_2dp"],
        "concurrency_ratio": "3 local slots vs 2500 published API concurrency",
        "note": "Calculations, not invoices; local power range brackets the API bill; paid API tok/s not published.",
    },
    "captured_at_epoch": captured,
    "captured_at_iso_utc": datetime.fromtimestamp(captured, tz=UTC).isoformat(),
}

out_path = LIVE / "receipt-recompute-2026-12-27.json"
out_path.write_text(json.dumps(calc, indent=2), encoding="utf-8")
print(
    json.dumps(
        {
            k: calc[k]
            for k in (
                "captured_at_host",
                "elapsed_days",
                "elapsed_hours",
                "requests",
                "prompt_total",
                "cached_pct",
                "output",
                "api_bill_off_peak",
                "api_bill_peak",
                "electricity",
                "daily_sum_requests",
                "daily_sum_prompt",
                "daily_sum_cached",
                "daily_sum_output",
                "concurrency_local_slots",
                "gap_summary",
            )
        },
        indent=2,
    )
)
print("wrote", out_path)
