#!/usr/bin/env bash
# VIDEO 11 OWNER-ONLY controlled A/B window for LAN-TOOL-HOST (Project Maya v1.2.43, dsv4-1214).
# NOT executed by the agent. Requires explicit CONFIRM_STOP_MAYA=YES; otherwise prints plan and exits 2.
# Runs DSpark ON vs OFF with temp config copies only: official maya.py --bench + fixed API probes,
# then restores the exact live systemd service (with --mcp-config) and verifies health/MCP/slots/md5.
# Result dir: /home/owner/bench-ep11-<UTC timestamp>/
set -euo pipefail

ROOT="/home/owner/project-maya"
HOST="LAN-TOOL-HOST"
PORT="8090"
CFG_NAME="maya-dsv4-1214.json"
CFG="$ROOT/$CFG_NAME"
PY="$ROOT/.venv/bin/python"
SERVICE="maya-ds4.service"
PROBE_SRC="/tmp/owner-probe-ep11.py"
PACK_PATTERN="[p]roject-maya/build/maya-ds4 --serve --pack /home/owner/Maya-data/models/DeepSeek-V4.1-Flash-1214-Maya-GGUF/Maya-S/maya-ds4"
STAMP="$(date -u +%Y%m%d-%H%M%S)"
OUT="/home/owner/bench-ep11-$STAMP"
DOWN=0

plan() {
  cat <<EOF
VIDEO 11 owner controlled A/B plan (no changes made):
  host: $HOST  project: $ROOT  config: $CFG  service: $SERVICE
  result dir (when run): $OUT
  owner approval: DeepSeek DSpark ON vs OFF only; NO constrained-VRAM spill probe; NO Qwen4 pack switch.
  steps:
    1. preflight: /health, /props, /v1/models, live process tree, config md5, service ExecStart; require
       v1.2.43 + dsv4-1214 + 1,048,576 ctx + 3 slots + mcp_tools true; require $PROBE_SRC present.
    2. backup live config + DS4 calibration/learned small files; record md5s (live config is never modified).
    3. stop systemctl --user unit $SERVICE; wait port $PORT closed and engine gone; let CPU load settle.
    4. build temp config copies LIVE_DSPARK_ON / DSPARK_OFF: same args/env/GPU map, ONLY --dspark value differs.
    5. per variant: official maya.py --bench --config <temp> --bench-wait 5 (one quiet-check retry if needed),
       copy maya-bench.txt/log; then launch temp-config probe server on $PORT, wait health, run
       owner-probe-ep11.py (ordinary prose x3, code/structured x3, long-context 64K/256K cold+repeat,
       nvidia-smi VRAM snapshots, engine-log exact DSpark/all-draft fields), then stop the temp server.
    6. verify/restore live config+calibration md5; relaunch exact live form via systemctl --user start $SERVICE
       (ExecStart includes --mcp-config mcp-servers.json); poll /health up to 420 s; verify version/model/ctx/
       slots 3/mcp_tools true/models loaded/config md5/service active/no temp server.
    7. exit trap guarantees an attempted restore if any step fails after stop.
  estimated down time: ~25-35 min (2 official bench loads + 2 probe-server loads + live restore load).
  run: CONFIRM_STOP_MAYA=YES bash $0
EOF
}

if [ "${CONFIRM_STOP_MAYA:-}" != "YES" ]; then
  plan
  exit 2
fi

if [ ! -f "$CFG" ] || [ ! -x "$PY" ] || [ ! -f "$PROBE_SRC" ]; then
  echo "FAIL: missing $CFG, $PY, or $PROBE_SRC (copy owner-probe-ep11.py to /tmp first)" >&2
  exit 1
fi
mkdir -p "$OUT"
exec > >(tee -a "$OUT/run.log") 2>&1

health_json() { curl -sS --max-time 5 "http://127.0.0.1:$PORT/health" 2>/dev/null || true; }
port_up() { curl -sS --max-time 2 "http://127.0.0.1:$PORT/health" >/dev/null 2>&1; }

stop_temp_all() {
  for p in $(pgrep -f "[s]erve/server.py --engine maya --config $OUT/" || true); do
    if [ "$(readlink "/proc/$p/cwd" 2>/dev/null || true)" = "$ROOT" ]; then kill -TERM "$p" 2>/dev/null || true; fi
  done
  for p in $(pgrep -f "[m]aya.py --config $OUT/" || true); do
    if [ "$(readlink "/proc/$p/cwd" 2>/dev/null || true)" = "$ROOT" ]; then kill -TERM "$p" 2>/dev/null || true; fi
  done
  # Only kill a stray engine when the live systemd service is not active (do not disturb a restored live server).
  if ! systemctl --user is-active --quiet "$SERVICE"; then
    for p in $(pgrep -f "$PACK_PATTERN" || true); do
      if [ "$(readlink "/proc/$p/cwd" 2>/dev/null || true)" = "$ROOT" ]; then kill -TERM "$p" 2>/dev/null || true; fi
    done
    for _ in $(seq 1 40); do
      if ! port_up && ! pgrep -f "$PACK_PATTERN" >/dev/null 2>&1; then break; fi
      sleep 2
    done
  fi
}

restore_calibration_and_check_config() {
  [ -f "$OUT/backup/manifest.json" ] || return 0
  python3 - "$CFG" "$OUT" <<'PYREST'
import hashlib, json, shutil, sys
from pathlib import Path
cfg = Path(sys.argv[1]); out = Path(sys.argv[2])
man = json.loads((out / "backup" / "manifest.json").read_text())
def md5(p): return hashlib.md5(Path(p).read_bytes()).hexdigest()
if md5(cfg) != man["live_config"]["md5"]:
    print("FAIL: live config md5 changed unexpectedly:", md5(cfg), "expected", man["live_config"]["md5"])
    sys.exit(1)
restored = []
bad = []
for ent in man["calibration"]:
    orig = Path(ent["original"]); bk = out / ent["backup_rel"]
    now = md5(orig) if orig.exists() else None
    if now != ent["md5"]:
        shutil.copy2(bk, orig)
        back = md5(orig)
        restored.append({"original": str(orig), "was": now, "expected": ent["md5"], "after": back})
        if back != ent["md5"]:
            bad.append(str(orig))
print("live config md5 unchanged:", md5(cfg))
print("calibration restored files:", len(restored), restored[:5])
if bad:
    print("FAIL calibration md5 mismatch after restore:", bad)
    sys.exit(1)
(out / "backup" / "restore-report.json").write_text(json.dumps({"restored": restored, "config_md5": md5(cfg)}, indent=2))
PYREST
}

restore_guard() {
  echo "== RESTORE GUARD $(date '+%F %T %Z') =="
  stop_temp_all || true
  restore_calibration_and_check_config || true
  if ! systemctl --user is-active --quiet "$SERVICE"; then
    systemctl --user reset-failed "$SERVICE" 2>/dev/null || true
    systemctl --user start "$SERVICE" || true
  fi
  h=""
  for _ in $(seq 1 210); do
    h="$(health_json)"
    if printf '%s' "$h" | grep -q '"status": "ok"'; then break; fi
    sleep 2
  done
  echo "guard health: ${h:-UNVERIFIED}"
  if printf '%s' "$h" | grep -q '"status": "ok"'; then
    echo "restore guard: service reachable; verify MCP/slots after run"
  else
    echo "FAIL: restore guard did not reach health in 420 s; retry: systemctl --user start $SERVICE" >&2
  fi
}

on_exit() {
  rc=$?
  trap - EXIT
  if [ "$DOWN" -eq 1 ]; then restore_guard || true; fi
  exit "$rc"
}
trap on_exit EXIT

echo "== VIDEO 11 owner A/B window start $(date '+%F %T %Z') =="
echo "host: $(hostname)  uptime: $(uptime)"
cp -a "$PROBE_SRC" "$OUT/owner-probe-ep11.py"

echo "-- 1) preflight (read-only) --"
curl -sS --max-time 8 "http://127.0.0.1:$PORT/health" | tee "$OUT/health-before.json"; echo
curl -sS --max-time 8 "http://127.0.0.1:$PORT/props" | python3 -c 'import sys,json; d=json.load(sys.stdin); print(json.dumps({"slots":d.get("total_slots"),"ctx":d.get("default_generation_settings",{}).get("n_ctx"),"alias":d.get("model_alias")}))' | tee "$OUT/props-before.json"; echo
curl -sS --max-time 8 "http://127.0.0.1:$PORT/v1/models" > "$OUT/models-before.json"; cat "$OUT/models-before.json"; echo
ps -eo pid,ppid,lstart,etime,cmd | grep -E "maya.py|serve/server.py|maya-ds4" | grep -v grep | tee "$OUT/processes-before.txt" || true
md5sum "$CFG" | tee "$OUT/config-md5-before.txt"
cp -a "$CFG" "$OUT/live-config-copy.json"
git -C "$ROOT" describe --tags --always --dirty | tee "$OUT/git-describe.txt"
systemctl --user is-active "$SERVICE" | tee "$OUT/service-active-before.txt"
systemctl --user show "$SERVICE" -p ExecMainPID -p ExecStart --value > "$OUT/service-exec-before.txt" 2>&1 || true
cat "$OUT/service-exec-before.txt" | head -5
python3 - "$OUT" <<'PYPRE'
import json, sys
from pathlib import Path
out = Path(sys.argv[1])
h = json.loads((out / "health-before.json").read_text())
p = json.loads((out / "props-before.json").read_text())
checks = {
  "health_status_ok": h.get("status") == "ok",
  "version_1_2_43": h.get("version") == "1.2.43",
  "model_dsv4_1214": h.get("model") == "dsv4-1214",
  "ctx_1048576": h.get("max_context") == 1048576,
  "mcp_tools_true": h.get("mcp_tools") is True,
  "slots_3": p.get("slots") == 3,
}
(out / "preflight.json").write_text(json.dumps(checks, indent=2))
print("PREFLIGHT", checks)
if not all(checks.values()):
  print("FAIL preflight: unexpected live state; aborting before stop", file=sys.stderr)
  sys.exit(1)
PYPRE
if ! systemctl --user is-active --quiet "$SERVICE"; then echo "FAIL: $SERVICE is not active; aborting" >&2; exit 1; fi

echo "-- 2) backup live config + DS4 calibration/learned small files (md5 manifest) --"
python3 - "$CFG" "$ROOT" "$OUT" <<'PYBK'
import hashlib, json, shutil, sys
from pathlib import Path
cfg_path = Path(sys.argv[1]); root = Path(sys.argv[2]); out = Path(sys.argv[3])
cfg = json.loads(cfg_path.read_text())
args = cfg["args"]
packdir = Path(args[args.index("--pack") + 1])
bkdir = out / "backup" / "files"; bkdir.mkdir(parents=True, exist_ok=True)

def md5(p): return hashlib.md5(Path(p).read_bytes()).hexdigest()

cal = []
candidates = []
if packdir.is_dir():
    candidates += sorted(p for p in packdir.iterdir() if p.is_file() and p.stat().st_size <= 8 * 1024 * 1024)
for rel in ("data/expert-profile-ds4.bin", "data/glm-cpu-cal.txt"):
    p = root / rel
    if p.is_file() and p.stat().st_size <= 8 * 1024 * 1024:
        candidates.append(p)
seen = set()
for p in candidates:
    if p.resolve() in seen or p == cfg_path:
        continue
    seen.add(p.resolve())
    idx = len(cal)
    bk = bkdir / f"{idx:02d}-{p.name}"
    shutil.copy2(p, bk)
    cal.append({"original": str(p), "backup_rel": str(bk.relative_to(out)), "md5": md5(p), "bytes": p.stat().st_size})
for p in bkdir.iterdir():
    pass
live = {"path": str(cfg_path), "backup_rel": "live-config-copy.json", "md5": md5(cfg_path), "bytes": cfg_path.stat().st_size}
man = {"stamp": str(out.name), "pack_dir": str(packdir), "live_config": live, "calibration": cal}
(out / "backup" / "manifest.json").write_text(json.dumps(man, indent=2))
(out / "backup" / "md5-before.txt").write_text("\n".join(f"{e['md5']}  {e['original']}" for e in cal) + "\n")
print("backup files:", len(cal), "pack_dir:", packdir)
PYBK
cat "$OUT/backup/md5-before.txt"

echo "-- 3) stop live service (owner-approved) --"
DOWN=1
systemctl --user stop "$SERVICE"
for _ in $(seq 1 60); do
  if ! port_up && ! pgrep -f "[s]erve/server.py --engine maya --config $ROOT/$CFG_NAME --port $PORT" >/dev/null 2>&1; then break; fi
  sleep 2
done
# anchored cleanup of any leftover live-tree process tied to this config/engine
for pat in "[s]erve/server.py --engine maya --config $ROOT/$CFG_NAME --port $PORT" "[m]aya.py --config $ROOT/$CFG_NAME --port $PORT" "$PACK_PATTERN"; do
  for p in $(pgrep -f "$pat" || true); do
    if [ "$(readlink "/proc/$p/cwd" 2>/dev/null || true)" = "$ROOT" ]; then kill -TERM "$p" 2>/dev/null || true; fi
  done
done
for _ in $(seq 1 30); do
  if ! port_up && ! pgrep -f "$PACK_PATTERN" >/dev/null 2>&1; then break; fi
  sleep 2
done
if port_up || pgrep -f "$PACK_PATTERN" >/dev/null 2>&1; then
  echo "FAIL: port $PORT or engine still alive after stop; aborting before bench" >&2
  exit 1
fi
echo "server stopped; port $PORT closed; engine gone; GPU free"
uptime | tee "$OUT/uptime-after-stop.txt"

echo "-- 4) build temp config copies (live config untouched) --"
python3 - "$CFG" "$OUT" <<'PYCFG'
import copy, json, sys
from pathlib import Path
cfg = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[2])

def set_flag(args, flag, value):
    args = list(args)
    if flag in args[:-1]:
        i = args.index(flag); args[i + 1] = str(value)
    else:
        args += [flag, str(value)]
    return args

variants = {"LIVE_DSPARK_ON": "on", "DSPARK_OFF": "off"}
bench_arg_map, server_arg_map = {}, {}
for name, val in variants.items():
    b = copy.deepcopy(cfg); b["args"] = set_flag(cfg["args"], "--dspark", val)
    b["log"] = str(out / f"official-{name}-config-engine.log")
    (out / f"bench-config-{name}.json").write_text(json.dumps(b, indent=1))
    bench_arg_map[name] = b["args"]
    s = copy.deepcopy(cfg); s["args"] = set_flag(cfg["args"], "--dspark", val)
    s["log"] = str(out / f"probes-{name}-engine.log")
    s["port"] = 8090
    (out / f"server-config-{name}.json").write_text(json.dumps(s, indent=1))
    server_arg_map[name] = s["args"]
    print(name, "args:", s["args"])
diff = sorted(set(bench_arg_map["LIVE_DSPARK_ON"]) ^ set(bench_arg_map["DSPARK_OFF"]))
(out / "variant-config-diff.json").write_text(json.dumps({
  "only_flag_intended": "--dspark values differ",
  "args_on": bench_arg_map["LIVE_DSPARK_ON"], "args_off": bench_arg_map["DSPARK_OFF"],
  "env_on": cfg.get("env"), "env_off": cfg.get("env"),
  "same_gpu": cfg.get("gpu"),
}, indent=2))
print("bench arg diff tokens (should only be on/off):", diff)
PYCFG

echo "-- 5) official maya.py --bench and probe server per variant --"
: > "$OUT/SUMMARY.txt"
: > "$OUT/raw-status.txt"
for V in LIVE_DSPARK_ON DSPARK_OFF; do
  echo "=== VARIANT $V: official maya.py --bench ==="
  bench_rc=1; bench_wall=0; bench_cmd=""
  for attempt in 1 2; do
    rm -f "$ROOT/maya-bench.txt" "$ROOT/maya-bench.log"
    log="$OUT/official-$V-attempt$attempt.log"
    t0=$(date +%s)
    set +e
    ( cd "$ROOT" && "$PY" maya.py --bench --config "$OUT/bench-config-$V.json" --bench-wait 5 ) >"$log" 2>&1
    bench_rc=$?
    set -e
    t1=$(date +%s); bench_wall=$((t1 - t0))
    if [ -f "$ROOT/maya-bench.txt" ]; then cp "$ROOT/maya-bench.txt" "$OUT/official-$V-maya-bench.txt"; fi
    if [ -f "$ROOT/maya-bench.log" ]; then cp "$ROOT/maya-bench.log" "$OUT/official-$V-engine.log"; fi
    if [ -f "$ROOT/.bench-logs/this-r1.log" ]; then cp "$ROOT/.bench-logs/this-r1.log" "$OUT/official-$V-r1.log"; fi
    echo "official bench $V attempt=$attempt rc=$bench_rc wall=${bench_wall}s log=$log"
    if [ -f "$OUT/official-$V-maya-bench.txt" ]; then echo "--- official $V maya-bench.txt ---"; cat "$OUT/official-$V-maya-bench.txt"; fi
    if [ "$bench_rc" -eq 0 ]; then break; fi
    if [ "$attempt" -eq 1 ]; then
      echo "official bench attempt 1 failed (possible CPU-load quiet check); wait 30 s and retry once"
      sleep 30
    fi
  done
  echo "$V official_bench_rc=$bench_rc wall_s=$bench_wall" >> "$OUT/raw-status.txt"
  if [ "$bench_rc" -ne 0 ]; then
    echo "FAIL: official bench $V failed rc=$bench_rc after up to 2 attempts; restoring" >&2
    exit 1
  fi
  if port_up || pgrep -f "$PACK_PATTERN" >/dev/null 2>&1; then
    echo "FAIL: engine/port still active after official bench $V; aborting" >&2
    exit 1
  fi

  echo "=== VARIANT $V: temp-config probe server + fixed API probes ==="
  launch_epoch=$(date +%s)
  ( cd "$ROOT" && setsid nohup "$PY" maya.py --config "$OUT/server-config-$V.json" --port "$PORT" >"$OUT/probe-server-$V.log" 2>&1 < /dev/null & )
  ok=0; cold=""
  for _ in $(seq 1 210); do
    h="$(health_json)"
    if printf '%s' "$h" | grep -q '"status": "ok"'; then
      cold=$(( $(date +%s) - launch_epoch ))
      printf '%s' "$h" > "$OUT/probe-health-$V.json"
      ok=1; break
    fi
    sleep 2
  done
  if [ "$ok" -ne 1 ]; then
    echo "FAIL: temp probe server $V did not become healthy in 420 s" >&2
    exit 1
  fi
  echo "probe server $V ready: cold_start=${cold}s health=$(cat "$OUT/probe-health-$V.json")"
  python3 - "$V" "$OUT/probe-health-$V.json" <<'PYH'
import json, sys
h = json.loads(open(sys.argv[2]).read())
print("probe server meta:", sys.argv[1], h.get("version"), h.get("model"), h.get("max_context"))
if h.get("version") != "1.2.43" or h.get("model") != "dsv4-1214" or h.get("max_context") != 1048576:
    raise SystemExit("FAIL: temp probe server is not v1.2.43/dsv4-1214/1M ctx")
PYH
  set +e
  python3 "$OUT/owner-probe-ep11.py" --variant "$V" --out "$OUT/probes-$V.json" \
    --engine-log "$OUT/probes-$V-engine.log" --cold-start-s "$cold" --started-epoch "$launch_epoch" \
    | tee "$OUT/probes-$V-run.log"
  probe_rc=${PIPESTATUS[0]}
  set -e
  echo "$V probe_rc=$probe_rc probe_cold_s=$cold probe_json=$OUT/probes-$V.json" >> "$OUT/raw-status.txt"
  if [ "$probe_rc" -ne 0 ]; then
    echo "FAIL: probe script $V failed rc=$probe_rc" >&2
    exit 1
  fi
  # stop only the temp probe server/engine anchored to this result dir
  stop_temp_all
  if port_up || pgrep -f "$PACK_PATTERN" >/dev/null 2>&1; then
    echo "FAIL: temp probe server $V did not stop cleanly" >&2
    exit 1
  fi
  echo "temp probe server $V stopped; port closed; engine gone"
done

echo "-- 6) verify/restore calibration md5 and restore exact live service --"
restore_calibration_and_check_config
if systemctl --user is-active --quiet "$SERVICE"; then
  echo "FAIL: $SERVICE unexpectedly active before restore" >&2
  exit 1
fi
systemctl --user reset-failed "$SERVICE" 2>/dev/null || true
systemctl --user start "$SERVICE"
ok=0
for _ in $(seq 1 210); do
  h="$(health_json)"
  if printf '%s' "$h" | grep -q '"status": "ok"'; then
    echo "$h" > "$OUT/health-after.json"; ok=1; break
  fi
  sleep 2
done
if [ "$ok" -ne 1 ]; then
  echo "FAIL: live service did not become healthy within 420 s; retry: systemctl --user start $SERVICE" >&2
  exit 1
fi
echo "health-after: $(cat "$OUT/health-after.json")"
curl -sS --max-time 8 "http://127.0.0.1:$PORT/props" | python3 -c 'import sys,json; d=json.load(sys.stdin); print(json.dumps({"slots":d.get("total_slots"),"ctx":d.get("default_generation_settings",{}).get("n_ctx"),"alias":d.get("model_alias")}))' | tee "$OUT/props-after.json"
curl -sS --max-time 8 "http://127.0.0.1:$PORT/v1/models" > "$OUT/models-after.json"; cat "$OUT/models-after.json"; echo
md5sum "$CFG" > "$OUT/config-md5-after.txt"; cat "$OUT/config-md5-after.txt"
python3 - "$CFG" "$OUT" <<'PYVER'
import hashlib, json, subprocess, sys
from pathlib import Path
cfg = Path(sys.argv[1]); out = Path(sys.argv[2])
health = json.loads((out / "health-after.json").read_text())
props = json.loads((out / "props-after.json").read_text())
models = json.loads((out / "models-after.json").read_text())
man = json.loads((out / "backup" / "manifest.json").read_text())
def md5(p): return hashlib.md5(Path(p).read_bytes()).hexdigest()
loaded = any(m.get("id") == "dsv4-1214" for m in models.get("data", []))
active = subprocess.run(["systemctl", "--user", "is-active", "--quiet", "maya-ds4.service"], check=False).returncode == 0
# calibration is restored before restart (see restore-report.json); after restart the live engine itself may
# legitimately rewrite learned runtime files, so post-start verify checks config md5 only.
restore_report = json.loads((out / "backup" / "restore-report.json").read_text()) if (out / "backup" / "restore-report.json").exists() else None
ps = subprocess.check_output(["ps", "-eo", "cmd"], text=True)
temp_left = [l for l in ps.splitlines() if str(out) + "/server-config-" in l]
checks = {
  "health_status_ok": health.get("status") == "ok",
  "version_1_2_43": health.get("version") == "1.2.43",
  "model_dsv4_1214": health.get("model") == "dsv4-1214",
  "ctx_1048576": health.get("max_context") == 1048576,
  "mcp_tools_true": health.get("mcp_tools") is True,
  "slots_3": props.get("slots") == 3,
  "models_loaded_dsv4_1214": bool(loaded),
  "config_md5_unchanged": md5(cfg) == man["live_config"]["md5"],
  "calibration_restore_report_before_restart": restore_report is not None,
  "service_active": active,
  "no_temp_probe_process": not temp_left,
}
(out / "verify.json").write_text(json.dumps({"checks": checks, "restore_report": restore_report, "config_md5": md5(cfg)}, indent=2))
print(checks)
if not all(checks.values()):
  print("FAIL verify after restore", file=sys.stderr)
  sys.exit(1)
print("VERIFY PASS")
PYVER
DOWN=0

echo "-- 7) summary --"
{
  echo "VIDEO 11 owner window summary"
  echo "started stamp (UTC): $STAMP"
  echo "finished local: $(date '+%F %T %Z')"
  echo "health-after: $(cat "$OUT/health-after.json")"
  echo "props-after: $(cat "$OUT/props-after.json")"
  echo "config md5 before/after: $(cat "$OUT/config-md5-before.txt") / $(cat "$OUT/config-md5-after.txt")"
  echo "verify: $(cat "$OUT/verify.json" | tr '\n' ' ')"
  cat "$OUT/raw-status.txt"
} | tee "$OUT/SUMMARY.txt"
echo "== DONE $(date '+%F %T %Z') results: $OUT =="
echo "Copy back from Windows: scp -r owner@$HOST:$OUT <windows package>/live/owner-bench/"
