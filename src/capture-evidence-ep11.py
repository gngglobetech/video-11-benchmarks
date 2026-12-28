#!/usr/bin/env python3
"""VIDEO 11 fresh read-only capture from LAN-TOOL-HOST (2026-12-27).

Safe: GET endpoints + read-only file/log reads only. No restart, no config change, no pack switch,
no token-savings reset, no /status call (that endpoint embeds the live session prompt text).

Captures:
  * health/models/props (sanitized), version/git/service unit, live config + md5, processes;
  * GPU map + nvidia-smi rows + compute apps, CPU/RAM/disk;
  * token-savings bands + daily rows (fresh) + raw snapshot;
  * current server log (maya-dsv4-1214-systemd.log) aggregates + stale old server log separately;
  * engine log request-summary segments with exact DSpark K of D vs all drafts K of D kept fields;
  * raw real request/done lines for typeset cards.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
LIVE = PACK / "live"
LIVE.mkdir(parents=True, exist_ok=True)

HOST = "owner@LAN-TOOL-HOST"
STAMP = "2026-12-27"

REMOTE = r"""
import datetime, json, os, re, statistics, subprocess, time, urllib.request

out = {}
out["captured_at_host"] = subprocess.check_output(["date", "+%F %T %Z"]).decode().strip()
out["captured_at_epoch"] = time.time()

def get_json(url):
    with urllib.request.urlopen(url, timeout=10) as r:
        return json.loads(r.read().decode())

def pct(arr, p):
    a = sorted(arr)
    if not a:
        return None
    return a[int(p * (len(a) - 1))]

out["health"] = get_json("http://127.0.0.1:8090/health")
out["models"] = get_json("http://127.0.0.1:8090/v1/models")
props = get_json("http://127.0.0.1:8090/props")
out["props_sanitized"] = {
    "total_slots": props.get("total_slots"),
    "model_alias": props.get("model_alias"),
    "n_ctx": props.get("default_generation_settings", {}).get("n_ctx"),
    "params": props.get("default_generation_settings", {}).get("params"),
    "modalities": props.get("modalities"),
    "is_sleeping": props.get("is_sleeping"),
    "model_path": props.get("model_path"),
    "build_info": props.get("build_info"),
}

root = "/home/owner/project-maya"
out["version_file"] = open(root + "/VERSION").read().strip()
out["git_describe"] = subprocess.check_output(["git", "describe", "--tags", "--always", "--dirty"], cwd=root, stderr=subprocess.DEVNULL).decode().strip()
out["git_rev"] = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=root, stderr=subprocess.DEVNULL).decode().strip()
out["git_subject"] = subprocess.check_output(["git", "log", "-1", "--format=%H %ci %s"], cwd=root, stderr=subprocess.DEVNULL).decode().strip()
try:
    out["git_tags_at_head"] = subprocess.check_output(["git", "tag", "--points-at", "HEAD"], cwd=root).decode().strip().splitlines()
except Exception as e:
    out["git_tags_at_head_error"] = repr(e)

unit = {}
for key in ("ActiveState", "SubState", "ExecMainPID", "ExecStart", "WorkingDirectory", "StandardOutput", "StandardError", "FragmentPath"):
    try:
        unit[key] = subprocess.check_output(["systemctl", "--user", "show", "maya-ds4.service", "-p", key, "--value"], stderr=subprocess.DEVNULL).decode().strip()
    except Exception as e:
        unit[key] = repr(e)
out["unit_maya_ds4"] = unit
for p, label in ((unit.get("FragmentPath"), "unit_file_text"),):
    try:
        out[label] = open(p).read()
    except Exception:
        out[label] = None

backups = []
bdir = root + "/backups"
if os.path.isdir(bdir):
    for name in sorted(os.listdir(bdir)):
        if name.startswith(("pre-v1.2.39-", "pre-v1.2.43-")):
            p = os.path.join(bdir, name)
            n = 0; sz = 0
            for dp, _, fs in os.walk(p):
                for f in fs:
                    try:
                        stt = os.stat(os.path.join(dp, f)); n += 1; sz += stt.st_size
                    except OSError:
                        pass
            backups.append({"name": name, "files": n, "bytes": sz})
out["backups_recent"] = backups

cfg_path = root + "/maya-dsv4-1214.json"
cfg_text = open(cfg_path).read()
out["config_text"] = cfg_text
try:
    out["config"] = json.loads(cfg_text)
except Exception as e:
    out["config_error"] = repr(e)
out["config_stat"] = subprocess.check_output(["stat", "-c", "%y %s", cfg_path]).decode().strip()
out["config_md5"] = subprocess.check_output(["md5sum", cfg_path]).decode().split()[0]
try:
    out["qwen4_config_md5"] = subprocess.check_output(["md5sum", root + "/maya-qwen4-fitq-4.0bpw.json"]).decode().split()[0]
except Exception:
    out["qwen4_config_md5"] = None
try:
    out["run_script_text"] = open(root + "/run-maya-dsv4-1214.sh").read()
except Exception as e:
    out["run_script_error"] = repr(e)

ps = subprocess.check_output(["ps", "-eo", "pid,ppid,lstart,etime,cmd"], text=True).splitlines()
out["processes"] = [l.strip() for l in ps if ("maya.py" in l or "maya-ds4" in l or "serve/server.py" in l) and "grep" not in l]

try:
    ns = subprocess.check_output(["nvidia-smi", "--query-gpu=index,name,memory.total,memory.used,memory.free,power.draw,utilization.gpu,temperature.gpu", "--format=csv,noheader,nounits"], text=True).strip().splitlines()
    out["nvidia_smi_rows"] = ns
except Exception as e:
    out["nvidia_smi_error"] = repr(e)
try:
    out["nvidia_smi_compute_apps"] = subprocess.check_output(["nvidia-smi", "--query-compute-apps=pid,process_name,used_memory", "--format=csv,noheader"], text=True).strip().splitlines()
except Exception as e:
    out["nvidia_smi_compute_apps_error"] = repr(e)

out["free_h"] = subprocess.check_output(["free", "-h"], text=True).strip()
out["host_summary"] = {
    "lscpu_selected": "\n".join(l.strip() for l in subprocess.check_output(["lscpu"], text=True).splitlines() if any(k in l for k in ["Model name:", "Socket(s)", "Thread(s) per core", "Core(s) per socket:", "NUMA nodes"])),
    "uptime": subprocess.check_output(["uptime"], text=True).strip(),
    "disk_root": subprocess.check_output(["df", "-h", "/"], text=True).splitlines()[-1].strip(),
    "swap": subprocess.check_output(["swapon", "--show"], text=True).strip(),
}

# ---- token-savings (read-only) ----
ts_path = root + "/token-savings.json"
ts = json.load(open(ts_path))
cfg_key = "maya-dsv4-1214.json"
m = ts.get("models", {}).get(cfg_key, {})
daily = {}
for d in sorted(ts.get("usage", {}).get("days", {}).keys()):
    rows = {k: v for k, v in ts["usage"]["days"][d].items() if "dsv4-1214" in k}
    if rows:
        daily[d] = rows
out["token_savings"] = {
    "cfg_key": cfg_key, "model": m.get("model"), "quant": m.get("quant"),
    "since_epoch": m.get("since"), "bands": m.get("bands"), "daily_rows": daily,
    "daily_row_count": len(daily), "prices": ts.get("prices"), "raw_bytes": os.path.getsize(ts_path),
}
out["token_savings_other_ds4_keys"] = sorted(k for k in ts.get("models", {}) if "ds4" in k or "dsv4" in k)

# ---- server logs: current systemd log + stale old server log ----
def parse_server_log(path, label):
    lines = open(path, errors="replace").read().splitlines()
    done_re = re.compile(r" done: ([0-9,]+) tokens in ([0-9,.]+) s \(([0-9.]+) tok/s\) \(([^)]*)\), expert cache ([0-9.]+)% hit")
    vals, toks, secs, hits, reasons = [], [], [], [], {}
    done_lines = 0; unmatched = []
    for l in lines:
        if " done: " in l and "tok/s" in l:
            done_lines += 1
            mm = done_re.search(l)
            if not mm:
                unmatched.append(l[:240]); continue
            t = int(mm.group(1).replace(",", "")); s = float(mm.group(2).replace(",", ""))
            vals.append(float(mm.group(3))); hits.append(float(mm.group(5)))
            toks.append(t); secs.append(s)
            reason = mm.group(4)
            reasons[reason] = reasons.get(reason, 0) + 1

    def pct(arr, p):
        a = sorted(arr)
        if not a: return None
        return a[int(p * (len(a) - 1))]

    starts = [int(x.group(1)) for l in lines for x in [re.search(r"still starting \((\d+) s\)", l)] if x]
    waits = [int(x.group(1)) for l in lines for x in [re.search(r"waited (\d+) s for the engine", l)] if x]
    warns = [int(x.group(1)) for l in lines for x in [re.search(r"waited for the engine for up to (\d+) s", l)] if x]
    ready_idx = [i for i, l in enumerate(lines) if l.startswith("ready:")]
    parallel_lines = [l.strip()[:200] for l in lines if "conversations at once" in l]
    loading_idx = [i for i, l in enumerate(lines) if "loading the model" in l]

    def nearest_stamp(lines_list, idx):
        for j in range(idx, -1, -1):
            mm2 = re.match(r"(\d{2}:\d{2}:\d{2}) \[maya\]", lines_list[j].strip())
            if mm2:
                return mm2.group(1)
        return None

    last_ready = ready_idx[-1] if ready_idx else None
    cur = lines[last_ready + 1:] if last_ready is not None else []
    cur_rows = []
    for l in cur:
        mm = done_re.search(l) if (" done: " in l and "tok/s" in l) else None
        if mm:
            cur_rows.append((float(mm.group(3)), int(mm.group(1).replace(",", "")), float(mm.group(2).replace(",", "")), float(mm.group(5)), mm.group(4)))
    cur_vals = [r[0] for r in cur_rows]
    cold_start_s = None
    if last_ready is not None:
        ready_stamp = nearest_stamp(lines, last_ready)
        # nearest loading block before the ready line
        prev_loads = [i for i in loading_idx if i < last_ready]
        load_stamp = nearest_stamp(lines, prev_loads[-1]) if prev_loads else None
        if ready_stamp and load_stamp:
            def hms_to_s(hms):
                h, m, s = [int(x) for x in hms.split(":")]
                return h * 3600 + m * 60 + s
            d = hms_to_s(ready_stamp) - hms_to_s(load_stamp)
            if d >= 0:
                cold_start_s = d
    return {
        "label": label, "path": path, "line_count": len(lines), "done_lines": done_lines, "parsed": len(vals),
        "unmatched_samples": unmatched[:5],
        "tokens_total": sum(toks), "decode_tok_s_median": round(statistics.median(vals), 2) if vals else None,
        "decode_p10": round(pct(vals, 0.10), 2) if vals else None,
        "decode_p90": round(pct(vals, 0.90), 2) if vals else None,
        "decode_min": round(min(vals), 2) if vals else None, "decode_max": round(max(vals), 2) if vals else None,
        "token_weighted_tok_s": round(sum(toks) / sum(secs), 2) if toks and sum(secs) else None,
        "median_answer_tokens": statistics.median(toks) if toks else None,
        "median_answer_seconds": statistics.median(secs) if secs else None,
        "cache_median_pct": statistics.median(hits) if hits else None,
        "cache_min_pct": min(hits) if hits else None, "cache_max_pct": max(hits) if hits else None,
        "reasons": reasons,
        "ready_count": len(ready_idx), "ready_lines": [lines[i][:200] for i in ready_idx],
        "loading_count": len(loading_idx),
        "parallel_lines": parallel_lines,
        "still_starting_max_s": max(starts) if starts else None,
        "still_starting_count": len(starts),
        "engine_wait_max_s": max(waits) if waits else None,
        "engine_wait_count": len(waits), "engine_waits_list": waits[-20:],
        "warning_wait_max_s": max(warns) if warns else None, "warning_wait_count": len(warns),
        "cancel_lines": [l[:220] for l in lines if "cancel=True" in l or "disconnect" in l.lower()][:5],
        "current_run_done_count": len(cur_rows),
        "current_run_decode_median": round(statistics.median(cur_vals), 2) if cur_vals else None,
        "current_run_decode_p10": round(pct(cur_vals, 0.10), 2) if cur_vals else None,
        "current_run_decode_p90": round(pct(cur_vals, 0.90), 2) if cur_vals else None,
        "current_run_tokens": sum(r[1] for r in cur_rows) if cur_rows else None,
        "cold_start_s_derived": cold_start_s,
        "raw_done_samples": [l[:240] for l in lines if " done: " in l and "tok/s" in l][-6:],
        "raw_startup_samples": lines[last_ready - 10:last_ready + 1] if last_ready is not None and last_ready >= 10 else [],
    }

out["server_log_current"] = parse_server_log("/home/owner/project-maya/maya-dsv4-1214-systemd.log", "current systemd user service log")
try:
    out["server_log_old"] = parse_server_log("/home/owner/dsv4-1214-server.log", "old server log (stale, pre-v1.2.43 service)")
except Exception as e:
    out["server_log_old_error"] = repr(e)

# ---- engine log request summaries ----
elog = root + "/maya-dsv4-1214.log"
elines = open(elog, errors="replace").read().splitlines()
load_starts = [i for i, l in enumerate(elines) if "loading the model" in l]
req_re = re.compile(
    r"maya ds4 serve: request (\d+): prompt (\d+) tokens = (\d+) reused \+ (\d+) read in (\d+) ms \(([0-9.]+) tok/s\), "
    r"(\d+) generated in (\d+) ms \(([0-9.]+) tok/s(?:, (\d+) conversations running)?; drafts (\d+) of (\d+) kept"
    r"(?:, DSpark (\d+) of (\d+))?(?:, lookup (\d+) of (\d+))?\)"
)
segments = []
for j, s in enumerate(load_starts):
    e = load_starts[j + 1] if j + 1 < len(load_starts) else len(elines)
    rows = []; unmatched_req = []
    for idx, l in enumerate(elines[s:e], start=s):
        if "maya ds4 serve: request " in l:
            mm = req_re.search(l)
            if mm:
                rows.append({
                    "req": int(mm.group(1)), "prompt": int(mm.group(2)), "reused": int(mm.group(3)),
                    "read": int(mm.group(4)), "read_ms": int(mm.group(5)), "pp": float(mm.group(6)),
                    "gen": int(mm.group(7)), "gen_ms": int(mm.group(8)), "tg": float(mm.group(9)),
                    "conversations": int(mm.group(10)) if mm.group(10) is not None else None,
                    "kept": int(mm.group(11)), "drawn": int(mm.group(12)),
                    "dspark_kept": int(mm.group(13)) if mm.group(13) is not None else None,
                    "dspark_drawn": int(mm.group(14)) if mm.group(14) is not None else None,
                    "lookup_kept": int(mm.group(15)) if mm.group(15) is not None else None,
                    "lookup_drawn": int(mm.group(16)) if mm.group(16) is not None else None,
                    "line_no": idx + 1, "raw": l[:320],
                })
            else:
                unmatched_req.append(l[:260])
    seg = {"segment": j + 1, "lines_start": s + 1, "lines_end": e, "request_summaries": len(rows),
           "unmatched_request_samples": unmatched_req[:3]}
    if rows:
        tp = sum(r["prompt"] for r in rows); tr = sum(r["reused"] for r in rows)
        tg = [r["tg"] for r in rows]; pp_big = [r["pp"] for r in rows if r["read"] > 500]
        dk = sum(r["kept"] for r in rows); dd = sum(r["drawn"] for r in rows)
        ds_rows = [r for r in rows if r["dspark_kept"] is not None]
        ds_k = sum(r["dspark_kept"] for r in ds_rows); ds_d = sum(r["dspark_drawn"] for r in ds_rows)
        lk_rows = [r for r in rows if r["lookup_kept"] is not None]
        lk_k = sum(r["lookup_kept"] for r in lk_rows); lk_d = sum(r["lookup_drawn"] for r in lk_rows)
        maxrow = max(rows, key=lambda r: r["prompt"])
        big = sorted([r for r in rows if r["prompt"] >= 100000], key=lambda r: r["prompt"], reverse=True)
        seg.update({
            "first_req_id": rows[0]["req"], "last_req_id": rows[-1]["req"],
            "prompt_total": tp, "reused_total": tr,
            "reuse_pct": round(100.0 * tr / tp, 2) if tp else None,
            "read_total": sum(r["read"] for r in rows),
            "generated_total": sum(r["gen"] for r in rows),
            "decode_median": round(statistics.median(tg), 2),
            "decode_p10": round(pct(tg, 0.10), 2), "decode_p90": round(pct(tg, 0.90), 2),
            "decode_min": round(min(tg), 2), "decode_max": round(max(tg), 2),
            "drafts_kept": dk, "drafts_drawn": dd,
            "draft_pct": round(100.0 * dk / dd, 2) if dd else None,
            "dspark_pairs": len(ds_rows), "dspark_kept": ds_k, "dspark_drawn": ds_d,
            "dspark_pct": round(100.0 * ds_k / ds_d, 2) if ds_d else None,
            "lookup_pairs": len(lk_rows), "lookup_kept": lk_k, "lookup_drawn": lk_d,
            "lookup_pct": round(100.0 * lk_k / lk_d, 2) if lk_d else None,
            "max_prompt": maxrow["prompt"], "max_prompt_req": maxrow["req"],
            "max_prompt_line": maxrow["raw"],
            "requests_ge_100k": len(big),
            "requests_ge_512k": sum(1 for r in rows if r["prompt"] >= 512000),
            "top_big_samples": big[:3],
            "last_request": rows[-1]["raw"],
            "last_request_id": rows[-1]["req"], "last_prompt": rows[-1]["prompt"],
            "last_generated": rows[-1]["gen"], "last_tg": rows[-1]["tg"],
            "pp_median_read_gt500": round(statistics.median(pp_big), 1) if pp_big else None,
            "pp_p10_read_gt500": round(pct(pp_big, 0.10), 1) if pp_big else None,
            "pp_p90_read_gt500": round(pct(pp_big, 0.90), 1) if pp_big else None,
            "sample_recent_big": [r["raw"] for r in big[-3:][::-1]],
        })
    segments.append(seg)

# aggregate over all segments and current segment
all_rows = [r for s in segments for r in []]  # not used; recompute below for summary fields
summary_segments = [s for s in segments if s.get("request_summaries")]
latest = summary_segments[-1] if summary_segments else None
out["engine_log"] = {
    "path": elog, "line_count": len(elines), "load_starts": len(load_starts),
    "segment_count": len(segments), "segments_with_summaries": len(summary_segments),
    "segments": segments,
    "latest_segment": latest,
    "raw_req_unmatched_total": sum(len(s["unmatched_request_samples"]) for s in segments),
}

print(json.dumps(out))
"""


def main() -> None:
    tmp = Path("C:/Users/owner/AppData/Local/Temp/opencode/ep11_capture_remote.py")
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(REMOTE, encoding="utf-8")
    cp = subprocess.run(
        ["scp", str(tmp), HOST + ":/tmp/ep11_capture.py"],
        capture_output=True,
        text=True,
        check=False,
    )
    if cp.returncode != 0:
        raise SystemExit("scp failed: " + cp.stderr[:500])
    probe = subprocess.run(
        ["ssh", HOST, "python3 /tmp/ep11_capture.py"],
        capture_output=True,
        text=True,
        check=False,
    )
    if probe.returncode != 0:
        raise SystemExit("remote probe failed: " + probe.stderr[:1200])
    snap = json.loads(probe.stdout)
    snap_path = LIVE / f"capture-{STAMP}.json"
    snap_path.write_text(json.dumps(snap, indent=2), encoding="utf-8")
    print(
        f"wrote {snap_path} ({snap_path.stat().st_size} B) capture_host_time={snap['captured_at_host']}"
    )

    ts = subprocess.run(
        ["ssh", HOST, "cat /home/owner/project-maya/token-savings.json"],
        capture_output=True,
        check=False,
    )
    if ts.returncode != 0 or not ts.stdout:
        raise SystemExit("token-savings copy failed")
    ts_path = LIVE / f"token-savings-snapshot-{STAMP}.json"
    ts_path.write_bytes(ts.stdout)
    print(f"wrote {ts_path} ({ts_path.stat().st_size} B)")

    b = snap["token_savings"]["bands"]["base"]
    prompt = b["input"] + b["cached"]
    sl = snap["server_log_current"]
    el = snap["engine_log"]["latest_segment"] or {}
    lines = [
        f"captured_at_host: {snap['captured_at_host']}",
        f"health: {snap['health'].get('version')} {snap['health'].get('model')} ctx={snap['health'].get('max_context')} mcp_tools={snap['health'].get('mcp_tools')}",
        f"props: slots={snap['props_sanitized'].get('total_slots')} alias={snap['props_sanitized'].get('model_alias')} ctx={snap['props_sanitized'].get('n_ctx')}",
        f"git: {snap['git_describe']} head={snap['git_rev']} {snap['git_subject']}",
        f"config_md5: {snap['config_md5']}",
        f"meter: requests={b['requests']} uncached={b['input']} cached={b['cached']} prompt={prompt} cached_pct={100 * b['cached'] / prompt if prompt else 0:.2f}% output={b['output']} days_rows={snap['token_savings']['daily_row_count']}",
        f"server_log_current: parsed={sl['parsed']} median={sl['decode_tok_s_median']} p10={sl['decode_p10']} p90={sl['decode_p90']} cache_median={sl['cache_median_pct']} cache_min={sl['cache_min_pct']} cold_start_s={sl['cold_start_s_derived']} max_wait={sl['engine_wait_max_s']} warns={sl['warning_wait_count']}",
        f"engine_latest_segment: segment={el.get('segment')} req={el.get('request_summaries')} reuse={el.get('reuse_pct')}% tg_med={el.get('decode_median')} drafts_all={el.get('drafts_kept')}/{el.get('drafts_drawn')} ({el.get('draft_pct')}%) dspark={el.get('dspark_kept')}/{el.get('dspark_drawn')} ({el.get('dspark_pct')}%) max_prompt={el.get('max_prompt')} req={el.get('max_prompt_req')}",
        f"gpus: {len(snap.get('nvidia_smi_rows', []))} rows; sample={snap.get('nvidia_smi_rows', [])[:2]}",
        f"engine segments with summaries: {snap['engine_log']['segments_with_summaries']} of {snap['engine_log']['segment_count']}; unmatched={snap['engine_log']['raw_req_unmatched_total']}",
    ]
    summary = "\n".join(lines) + "\n"
    (LIVE / f"capture-{STAMP}-summary.txt").write_text(summary, encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
