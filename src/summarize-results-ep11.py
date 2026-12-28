#!/usr/bin/env python3
"""VIDEO 11 — assemble the measured controlled A/B + fresh D1/D3/Gap numbers into one summary JSON.

Reads owner-run outputs copied under live/owner-bench/ and the final read-only capture under live/.
Writes live/ab-summary-2026-12-27.json. Every value is traced to its file; no values are invented.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
LIVE = PACK / "live"
OB = LIVE / "owner-bench"
WINDOW1 = OB / "bench-ep11-20261228-013350"
DEPTH_ON = OB / "bench-ep11-depth-20261228-021949"
DEPTH_OFF = OB / "bench-ep11-depth-20261228-025028"

REQ_RE = re.compile(
    r"maya ds4 serve: request (\d+): prompt (\d+) tokens = (\d+) reused \+ (\d+) read in (\d+) ms \(([0-9.]+) tok/s\), "
    r"(\d+) generated in (\d+) ms \(([0-9.]+) tok/s(?:, (\d+) conversations running)?; drafts (\d+) of (\d+) kept"
    r"(?:, DSpark (\d+) of (\d+))?(?:, lookup (\d+) of (\d+))?\)"
)


def md5(path: Path) -> str:
    import hashlib

    return hashlib.md5(path.read_bytes()).hexdigest()


def parse_official_text(path: Path) -> dict:
    txt = path.read_text(encoding="utf-8", errors="replace")
    out = {"file": str(path), "raw_excerpt": txt.splitlines()[:12]}
    m = re.search(
        r"decode \(writing the answer\): median ([0-9.]+) \(([0-9.]+)-([0-9.]+)\) tokens/s over (\d+) answers of (\d+) tokens",
        txt,
    )
    if m:
        out["decode"] = {
            "median": float(m.group(1)),
            "min": float(m.group(2)),
            "max": float(m.group(3)),
            "n": int(m.group(4)),
            "tokens": int(m.group(5)),
        }
    for label, key in (("2K", "pp2k"), ("8K", "pp8k")):
        m = re.search(
            rf"prompt reading: {label} tokens, median ([0-9.]+) \(([0-9.]+)-([0-9.]+)\) tokens/s",
            txt,
        )
        if m:
            out[key] = {
                "median": float(m.group(1)),
                "min": float(m.group(2)),
                "max": float(m.group(3)),
                "n": 3,
                "tokens": int(label[:-1]) * 1024,
            }
    m = re.search(r"drafting: ([^\n]+)", txt)
    if m:
        out["drafting_line"] = m.group(1).strip()
    m = re.search(
        r"wall time: quiet check (\d+) s, load (\d+) s, warm-up (\d+) s, decode (\d+) s, prompts (\d+) s, stop (\d+) s \(total (\d+) s\); all (\d+) s",
        txt,
    )
    if m:
        out["wall"] = {
            "quiet_check_s": int(m.group(1)),
            "load_s": int(m.group(2)),
            "warmup_s": int(m.group(3)),
            "decode_s": int(m.group(4)),
            "prompts_s": int(m.group(5)),
            "stop_s": int(m.group(6)),
            "total_s": int(m.group(7)),
            "all_s": int(m.group(8)),
        }
    return out


def parse_official_engine_log(path: Path) -> dict:
    rows = []
    for line in path.read_text(errors="replace").splitlines():
        mm = REQ_RE.search(line)
        if mm:
            rows.append(
                {
                    "req": int(mm.group(1)),
                    "prompt": int(mm.group(2)),
                    "generated": int(mm.group(7)),
                    "tg": float(mm.group(9)),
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
                }
            )
    # decode rows are generated==256; warm-up is generated==32; prompt reads generated==1
    decode = [r for r in rows if r["generated"] == 256]
    all_keep = sum(r["kept"] for r in decode)
    all_drawn = sum(r["drawn"] for r in decode)
    ds_rows = [r for r in decode if r["dspark_kept"] is not None]
    ds_keep = sum(r["dspark_kept"] for r in ds_rows)
    ds_drawn = sum(r["dspark_drawn"] for r in ds_rows)
    lk_rows = [r for r in decode if r["lookup_kept"] is not None]
    lk_keep = sum(r["lookup_kept"] for r in lk_rows)
    lk_drawn = sum(r["lookup_drawn"] for r in lk_rows)
    return {
        "file": str(path),
        "request_rows": len(rows),
        "decode_rows": len(decode),
        "decode_draft_all_kept": all_keep,
        "decode_draft_all_drawn": all_drawn,
        "decode_draft_all_pct": round(100.0 * all_keep / all_drawn, 2)
        if all_drawn
        else None,
        "decode_dspark_kept": ds_keep,
        "decode_dspark_drawn": ds_drawn,
        "decode_dspark_pct": round(100.0 * ds_keep / ds_drawn, 2) if ds_drawn else None,
        "decode_lookup_kept": lk_keep,
        "decode_lookup_drawn": lk_drawn,
        "decode_lookup_pct": round(100.0 * lk_keep / lk_drawn, 2) if lk_drawn else None,
        "decode_rows_detail": decode,
        "prompt_read_rows": len([r for r in rows if r["generated"] == 1]),
        "warmup_rows": len([r for r in rows if r["generated"] == 32]),
    }


def probe_class(probes: dict, stage: str) -> dict:
    st = probes["stages"].get(stage, {})
    s = st.get("summary", {})
    return {
        "n_ok": s.get("ok"),
        "median": s.get("median"),
        "min": s.get("min"),
        "max": s.get("max"),
        "draft_accepted": s.get("draft_accepted"),
        "draft_drawn": s.get("draft_drawn"),
        "draft_pct": s.get("draft_pct"),
        "prompt_n_values": s.get("prompt_n_values"),
    }


def vram_sum(rows: list[dict], key: str) -> int | None:
    vals = [r[key] for r in rows if isinstance(r.get(key), (int, float))]
    return int(sum(vals)) if vals else None


def parse_vram_line(free_mib: int, used_mib: int) -> dict:
    return {"free_mib": free_mib, "used_mib": used_mib}


def main() -> None:
    # ---- official bench ----
    official_on_txt = parse_official_text(
        WINDOW1 / "official-LIVE_DSPARK_ON-maya-bench.txt"
    )
    official_off_txt = parse_official_text(
        WINDOW1 / "official-DSPARK_OFF-maya-bench.txt"
    )
    official_on_log = parse_official_engine_log(
        WINDOW1 / "official-LIVE_DSPARK_ON-engine.log"
    )
    official_off_log = parse_official_engine_log(
        WINDOW1 / "official-DSPARK_OFF-engine.log"
    )

    # official engine layout lines (free VRAM per GPU and reserved drafting scratch)
    def engine_layout(path: Path) -> dict:
        txt = path.read_text(errors="replace")
        free = {}
        for m in re.finditer(
            r"CUDA(\d+): (\d+) MiB of VRAM free with everything loaded \(([^)]*)\)", txt
        ):
            free[int(m.group(1))] = {"free_mib": int(m.group(2)), "note": m.group(3)}
        drafting_scratch = re.findall(
            r"CUDA\d+ reserves \d+ MiB for MTP drafting scratch", txt
        )
        vram_dev = []
        for m in re.finditer(
            r"VRAM dev=(\d+) .*?total=(\d+) free=(\d+) weights=(\d+) kv=(\d+) .*?drafter=(\d+)",
            txt,
        ):
            vram_dev.append(
                {
                    "gpu": int(m.group(1)),
                    "total_mib": round(int(m.group(2)) / 1048576, 1),
                    "free_mib": round(int(m.group(3)) / 1048576, 1),
                    "drafter_mib": round(int(m.group(6)) / 1048576, 1),
                }
            )
        return {
            "free_mib_by_gpu": free,
            "free_total_mib": sum(v["free_mib"] for v in free.values()),
            "drafting_scratch_lines": drafting_scratch,
            "vram_dev": vram_dev,
        }

    lay_on = engine_layout(WINDOW1 / "official-LIVE_DSPARK_ON-engine.log")
    lay_off = engine_layout(WINDOW1 / "official-DSPARK_OFF-engine.log")

    def delta(on_val: float | None, off_val: float | None) -> dict:
        if on_val is None or off_val is None or off_val == 0:
            return {
                "on": on_val,
                "off": off_val,
                "delta_pct_on_vs_off": None,
                "ratio_on_over_off": None,
            }
        d = 100.0 * (on_val - off_val) / off_val
        return {
            "on": on_val,
            "off": off_val,
            "delta_pct_on_vs_off": round(d, 2),
            "ratio_on_over_off": round(on_val / off_val, 2),
        }

    official = {
        "on": {**official_on_txt, **official_on_log},
        "off": {**official_off_txt, **official_off_log},
        "deltas": {
            "decode": delta(
                official_on_txt["decode"]["median"],
                official_off_txt["decode"]["median"],
            ),
            "pp2k": delta(
                official_on_txt["pp2k"]["median"], official_off_txt["pp2k"]["median"]
            ),
            "pp8k": delta(
                official_on_txt["pp8k"]["median"], official_off_txt["pp8k"]["median"]
            ),
        },
        "layout_on": lay_on,
        "layout_off": lay_off,
        "free_total_delta_mib_on_minus_off": lay_on["free_total_mib"]
        - lay_off["free_total_mib"],
    }

    # ---- short probes ----
    p_on = json.loads((WINDOW1 / "probes-LIVE_DSPARK_ON.json").read_text())
    p_off = json.loads((WINDOW1 / "probes-DSPARK_OFF.json").read_text())
    short = {
        "on": {
            "ordinary": probe_class(p_on, "ordinary"),
            "code_structured": probe_class(p_on, "code_structured"),
            "engine_log": {
                k: p_on["engine_log"].get(k)
                for k in (
                    "requests",
                    "dspark_kept",
                    "dspark_drawn",
                    "dspark_pct",
                    "drafts_kept",
                    "drafts_drawn",
                    "drafts_pct",
                )
            },
            "vram": {
                "before": {
                    "sum_used_mib": vram_sum(
                        p_on["vram_snapshots"]["before"], "used_mib"
                    ),
                    "sum_free_mib": vram_sum(
                        p_on["vram_snapshots"]["before"], "free_mib"
                    ),
                    "per_gpu": p_on["vram_snapshots"]["before"],
                },
                "end": {
                    "sum_used_mib": vram_sum(p_on["vram_snapshots"]["end"], "used_mib"),
                    "sum_free_mib": vram_sum(p_on["vram_snapshots"]["end"], "free_mib"),
                    "per_gpu": p_on["vram_snapshots"]["end"],
                },
            },
            "cold_start_s": p_on.get("cold_start_s_owner_measured"),
        },
        "off": {
            "ordinary": probe_class(p_off, "ordinary"),
            "code_structured": probe_class(p_off, "code_structured"),
            "engine_log": {
                k: p_off["engine_log"].get(k)
                for k in (
                    "requests",
                    "dspark_kept",
                    "dspark_drawn",
                    "dspark_pct",
                    "drafts_kept",
                    "drafts_drawn",
                    "drafts_pct",
                )
            },
            "vram": {
                "before": {
                    "sum_used_mib": vram_sum(
                        p_off["vram_snapshots"]["before"], "used_mib"
                    ),
                    "sum_free_mib": vram_sum(
                        p_off["vram_snapshots"]["before"], "free_mib"
                    ),
                    "per_gpu": p_off["vram_snapshots"]["before"],
                },
                "end": {
                    "sum_used_mib": vram_sum(
                        p_off["vram_snapshots"]["end"], "used_mib"
                    ),
                    "sum_free_mib": vram_sum(
                        p_off["vram_snapshots"]["end"], "free_mib"
                    ),
                    "per_gpu": p_off["vram_snapshots"]["end"],
                },
            },
            "cold_start_s": p_off.get("cold_start_s_owner_measured"),
        },
        "deltas": {
            "ordinary": delta(
                probe_class(p_on, "ordinary")["median"],
                probe_class(p_off, "ordinary")["median"],
            ),
            "code_structured": delta(
                probe_class(p_on, "code_structured")["median"],
                probe_class(p_off, "code_structured")["median"],
            ),
        },
    }

    # ---- depth probes ----
    depth_on_p = json.loads((DEPTH_ON / "probes-depth-LIVE_DSPARK_ON.json").read_text())
    depth_off_p = json.loads((DEPTH_OFF / "probes-depth-DSPARK_OFF.json").read_text())

    def depth_case(p: dict, label: str) -> dict:
        c = p["stages"]["long_context"]["cases"][label]
        cold, rep = c["cold"], c["repeat_cached"]
        return {
            "label": label,
            "expected_prompt_n": c["spec"]["expected_prompt_n"],
            "prompt_n_cold": cold.get("prompt_n"),
            "prompt_n_repeat": rep.get("prompt_n"),
            "spec_sha256": c["spec"]["sha256"],
            "cold_cached_tokens": cold.get("cached_tokens_usage"),
            "repeat_cached_tokens": rep.get("cached_tokens_usage"),
            "cold_prompt_ms": cold.get("prompt_ms"),
            "repeat_prompt_ms": rep.get("prompt_ms"),
            "cold_prompt_per_second": cold.get("prompt_per_second"),
            "repeat_prompt_per_second": rep.get("prompt_per_second"),
            "cold_predicted_ms": cold.get("predicted_ms"),
            "repeat_predicted_ms": rep.get("predicted_ms"),
            "cold_tg": cold.get("predicted_per_second"),
            "repeat_tg": rep.get("predicted_per_second"),
            "cold_draft_accepted": cold.get("draft_n_accepted"),
            "cold_draft_drawn": cold.get("draft_n"),
            "repeat_draft_accepted": rep.get("draft_n_accepted"),
            "repeat_draft_drawn": rep.get("draft_n"),
            "cold_wall_s": cold.get("wall_s"),
            "repeat_wall_s": rep.get("wall_s"),
        }

    depth = {}
    for label_short, label in (("64k", "DEPTH_64K"), ("256k", "DEPTH_256K")):
        on_c = depth_case(depth_on_p, label)
        off_c = depth_case(depth_off_p, label)
        depth[label_short] = {
            "on": on_c,
            "off": off_c,
            "deltas": {
                "cold_pp": delta(
                    on_c["cold_prompt_per_second"], off_c["cold_prompt_per_second"]
                ),
                "cold_tg": delta(on_c["cold_tg"], off_c["cold_tg"]),
                "repeat_tg": delta(on_c["repeat_tg"], off_c["repeat_tg"]),
                "repeat_read_ms": delta(
                    on_c["repeat_prompt_ms"], off_c["repeat_prompt_ms"]
                ),
            },
        }
    depth_engine = {
        "on": {
            k: depth_on_p["engine_log"].get(k)
            for k in (
                "requests",
                "dspark_kept",
                "dspark_drawn",
                "dspark_pct",
                "drafts_kept",
                "drafts_drawn",
                "drafts_pct",
            )
        },
        "off": {
            k: depth_off_p["engine_log"].get(k)
            for k in (
                "requests",
                "dspark_kept",
                "dspark_drawn",
                "dspark_pct",
                "drafts_kept",
                "drafts_drawn",
                "drafts_pct",
            )
        },
        "on_lookup": {
            "kept": depth_on_p["engine_log"].get("drafts_kept", 0)
            - depth_on_p["engine_log"].get("dspark_kept", 0),
            "drawn": depth_on_p["engine_log"].get("drafts_drawn", 0)
            - depth_on_p["engine_log"].get("dspark_drawn", 0),
        },
        "off_lookup": {
            "kept": depth_off_p["engine_log"].get("drafts_kept", 0)
            - depth_off_p["engine_log"].get("dspark_drawn", 0),
            "drawn": depth_off_p["engine_log"].get("drafts_drawn", 0)
            - depth_off_p["engine_log"].get("dspark_drawn", 0),
        },
    }
    depth_engine["on_lookup"]["pct"] = (
        round(
            100.0
            * depth_engine["on_lookup"]["kept"]
            / depth_engine["on_lookup"]["drawn"],
            2,
        )
        if depth_engine["on_lookup"]["drawn"]
        else None
    )
    depth_engine["off_lookup"]["pct"] = (
        round(
            100.0
            * depth_engine["off_lookup"]["kept"]
            / depth_engine["off_lookup"]["drawn"],
            2,
        )
        if depth_engine["off_lookup"]["drawn"]
        else None
    )
    depth_engine["on"]["cold_start_s"] = depth_on_p.get("cold_start_s_owner_measured")
    depth_engine["off"]["cold_start_s"] = depth_off_p.get("cold_start_s_owner_measured")

    depth_vram = {
        "on_after_depth": {
            "sum_used_mib": vram_sum(
                depth_on_p["vram_snapshots"]["after_depth_256k"], "used_mib"
            ),
            "sum_free_mib": vram_sum(
                depth_on_p["vram_snapshots"]["after_depth_256k"], "free_mib"
            ),
            "per_gpu": depth_on_p["vram_snapshots"]["after_depth_256k"],
        },
        "off_after_depth": {
            "sum_used_mib": vram_sum(
                depth_off_p["vram_snapshots"]["after_depth_256k"], "used_mib"
            ),
            "sum_free_mib": vram_sum(
                depth_off_p["vram_snapshots"]["after_depth_256k"], "free_mib"
            ),
            "per_gpu": depth_off_p["vram_snapshots"]["after_depth_256k"],
        },
    }
    depth_vram["used_delta_on_minus_off_mib"] = (
        depth_vram["on_after_depth"]["sum_used_mib"]
        - depth_vram["off_after_depth"]["sum_used_mib"]
    )

    # ---- fresh D1/D3 capture + Gap ----
    cap = json.loads((LIVE / "capture-2026-12-27.json").read_text())
    rec = json.loads((LIVE / "receipt-recompute-2026-12-27.json").read_text())
    prod_segs = [
        s
        for s in cap["engine_log"]["segments"]
        if s.get("request_summaries") and s["segment"] >= 20
    ]
    tot = lambda k: sum(s.get(k, 0) or 0 for s in prod_segs)
    prod = {
        "segments": [s["segment"] for s in prod_segs],
        "requests": tot("request_summaries"),
        "prompt_total": tot("prompt_total"),
        "reused_total": tot("reused_total"),
        "reuse_pct": round(100.0 * tot("reused_total") / tot("prompt_total"), 2),
        "drafts_kept": tot("drafts_kept"),
        "drafts_drawn": tot("drafts_drawn"),
        "draft_pct": round(100.0 * tot("drafts_kept") / tot("drafts_drawn"), 2),
        "dspark_kept": tot("dspark_kept"),
        "dspark_drawn": tot("dspark_drawn"),
        "dspark_pct": round(100.0 * tot("dspark_kept") / tot("dspark_drawn"), 2),
        "lookup_kept": tot("lookup_kept"),
        "lookup_drawn": tot("lookup_drawn"),
        "lookup_pct": round(100.0 * tot("lookup_kept") / tot("lookup_drawn"), 2),
        "requests_ge_100k": tot("requests_ge_100k"),
        "requests_ge_512k": tot("requests_ge_512k"),
        "max_prompt": cap["engine_log"]["latest_segment"]["max_prompt"],
        "max_prompt_req": cap["engine_log"]["latest_segment"]["max_prompt_req"],
        "max_prompt_line": cap["engine_log"]["latest_segment"]["max_prompt_line"],
    }
    server = cap["server_log_current"]
    ts = cap["token_savings"]
    base = ts["bands"]["base"]
    daily_final = []
    for day, rows in sorted(ts["daily_rows"].items()):
        req_sum = sum(v[3] for v in rows.values())
        prompt_sum = sum(v[0] for v in rows.values())
        cached_sum = sum(v[1] for v in rows.values())
        out_sum = sum(v[2] for v in rows.values())
        daily_final.append(
            {
                "day": day,
                "requests": req_sum,
                "prompt": prompt_sum,
                "cached": cached_sum,
                "output": out_sum,
                "cached_pct": round(100.0 * cached_sum / prompt_sum, 2)
                if prompt_sum
                else 0.0,
            }
        )
    d3 = {
        "captured_at_host": cap["captured_at_host"],
        "meter": {
            "requests": base["requests"],
            "prompt_total": base["input"] + base["cached"],
            "uncached": base["input"],
            "cached": base["cached"],
            "cached_pct": round(
                100.0 * base["cached"] / (base["input"] + base["cached"]), 2
            ),
            "output": base["output"],
            "elapsed_days": rec["elapsed_days"],
            "elapsed_hours": rec["elapsed_hours"],
            "daily_rows": daily_final,
        },
        "server_log": {
            "parsed": server["parsed"],
            "decode_median": server["decode_tok_s_median"],
            "decode_p10": server["decode_p10"],
            "decode_p90": server["decode_p90"],
            "cache_median_pct": server["cache_median_pct"],
            "cache_min_pct": server["cache_min_pct"],
            "cold_start_s": server["cold_start_s_derived"],
            "current_run_done_count": server["current_run_done_count"],
            "engine_wait_max_s": server["engine_wait_max_s"],
            "warning_wait_count": server["warning_wait_count"],
            "reasons": server["reasons"],
            "sample_done_latest": server["raw_done_samples"][-3:],
            "parallel_lines": server["parallel_lines"],
        },
        "engine_production_recent": prod,
        "old_server_log_stale": {
            "parsed": cap["server_log_old"].get("parsed"),
            "decode_median": cap["server_log_old"].get("decode_tok_s_median"),
            "engine_wait_max_s": cap["server_log_old"].get("engine_wait_max_s"),
            "warning_wait_max_s": cap["server_log_old"].get("warning_wait_max_s"),
            "warning_wait_count": cap["server_log_old"].get("warning_wait_count"),
            "note": "old /home/owner/dsv4-1214-server.log stale Dec-26 output; kept separately, not current",
        },
        "gap": rec,
    }

    summary = {
        "episode": "VIDEO 11",
        "stamp": "2026-12-27",
        "label": "controlled DeepSeek-V4.1-Flash-1214 DSpark ON vs OFF owner-run A/B (fits-VRAM case) + fixed API probes + fresh read-only production capture",
        "owner_windows": {
            "window1_dir": str(WINDOW1.relative_to(PACK)),
            "window1_raw_status": (WINDOW1 / "raw-status.txt")
            .read_text()
            .strip()
            .splitlines(),
            "window1_note": "official bench + ordinary/code probes rc=0; 64K/256K probes failed on short article corpus; restore-check path bug fixed; guard restored live service healthy and config md5 unchanged",
            "depth_on_dir": str(DEPTH_ON.relative_to(PACK)),
            "depth_on_note": "LIVE ON 64K/256K probes rc=0; OFF server launch failed because port 8090 was still bound after temp server stop; guard restored live service healthy",
            "depth_off_dir": str(DEPTH_OFF.relative_to(PACK)),
            "depth_off_raw_status": (DEPTH_OFF / "raw-status.txt")
            .read_text()
            .strip()
            .splitlines(),
            "depth_off_verify": json.loads((DEPTH_OFF / "verify.json").read_text()),
            "probe_script_fixes": [
                "article repeats 1100/4400",
                "--depth-only",
                "restore backup_rel path",
                "wait temp server process + TCP port release before next launch",
            ],
        },
        "official_bench": official,
        "api_probes_short": short,
        "api_probes_depth": {
            "cases": depth,
            "engine_log": depth_engine,
            "vram": depth_vram,
        },
        "d3_real_use": d3,
        "config": {
            "live_config_md5_final": cap["config_md5"],
            "expected_md5": "03b4988f63d73c08ee92272df81ce5f5",
            "health_final": cap["health"],
            "props_final": cap["props_sanitized"],
            "service_unit": cap["unit_maya_ds4"],
        },
    }
    out_path = LIVE / "ab-summary-2026-12-27.json"
    out_path.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("wrote", out_path)
    print(
        "official decode ON/OFF/delta:",
        official["deltas"]["decode"]["on"],
        official["deltas"]["decode"]["off"],
        official["deltas"]["decode"]["delta_pct_on_vs_off"],
    )
    print(
        "official decode DSpark counts ON:",
        official_on_log["decode_dspark_kept"],
        "/",
        official_on_log["decode_dspark_drawn"],
        official_on_log["decode_dspark_pct"],
    )
    print(
        "official decode drafts counts ON:",
        official_on_log["decode_draft_all_kept"],
        "/",
        official_on_log["decode_draft_all_drawn"],
        official_on_log["decode_draft_all_pct"],
    )
    print(
        "official decode drafts counts OFF:",
        official_off_log["decode_draft_all_kept"],
        "/",
        official_off_log["decode_draft_all_drawn"],
        official_off_log["decode_draft_all_pct"],
        "dspark",
        official_off_log["decode_dspark_kept"],
        "/",
        official_off_log["decode_dspark_drawn"],
    )
    print("short ordinary delta:", short["deltas"]["ordinary"])
    print("short code delta:", short["deltas"]["code_structured"])
    print("depth64 deltas:", depth["64k"]["deltas"])
    print("depth256 deltas:", depth["256k"]["deltas"])
    print(
        "prod recent DSpark:",
        prod["dspark_kept"],
        "/",
        prod["dspark_drawn"],
        prod["dspark_pct"],
        "all",
        prod["draft_pct"],
        "lookup",
        prod["lookup_pct"],
    )
    print(
        "vram used delta short:",
        short["on"]["vram"]["end"]["sum_used_mib"]
        - short["off"]["vram"]["end"]["sum_used_mib"],
        "mib; depth delta:",
        depth_vram["used_delta_on_minus_off_mib"],
        "mib; official free delta:",
        official["free_total_delta_mib_on_minus_off"],
        "mib",
    )


if __name__ == "__main__":
    main()
