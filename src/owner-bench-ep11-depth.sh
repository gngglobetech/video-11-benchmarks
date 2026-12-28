#!/usr/bin/env bash
# VIDEO 11 OWNER-ONLY follow-up window for LAN-TOOL-HOST (Project Maya v1.2.43, dsv4-1214).
# NOT executed by the agent. Requires CONFIRM_STOP_MAYA=YES; otherwise prints plan and exits 2.
# Runs ONLY the fixed long-context probe cases (64K and 256K cold + immediate cached repeat) for
# LIVE_DSPARK_ON and DSPARK_OFF via temp config copies, then restores exact live maya-ds4.service.
# Official maya.py --bench + ordinary/code probes already completed in the first owner window.
set -euo pipefail

ROOT="/home/owner/project-maya"
HOST="LAN-TOOL-HOST"
PORT="8090"
CFG="$ROOT/maya-dsv4-1214.json"
PY="$ROOT/.venv/bin/python"
SERVICE="maya-ds4.service"
PROBE_SRC="/tmp/owner-probe-ep11.py"
PACK_PATTERN="[p]roject-maya/build/maya-ds4 --serve --pack /home/owner/Maya-data/models/DeepSeek-V4.1-Flash-1214-Maya-GGUF/Maya-S/maya-ds4"
STAMP="$(date -u +%Y%m%d-%H%M%S)"
OUT="/home/owner/bench-ep11-depth-$STAMP"
DOWN=0
VARIANTS="${VARIANTS:-LIVE_DSPARK_ON DSPARK_OFF}"

plan() {
  cat <<EOF
VIDEO 11 owner follow-up DEPTH-ONLY plan (no changes made):
  host: $HOST  project: $ROOT  config: $CFG  service: $SERVICE
  result dir (when run): $OUT
  variants requested: $VARIANTS
  scope: same approved DeepSeek DSpark ON vs OFF window; NO official bench re-run; NO Qwen4 pack switch; NO spill probe.
  steps:
    1. preflight health/props/models/service; require v1.2.43 + dsv4-1214 + 1M ctx + 3 slots + mcp_tools true;
       require corrected /tmp/owner-probe-ep11.py present.
    2. backup live config + DS4 calibration/learned small files; md5 manifest (live config never modified).
    3. stop maya-ds4.service; wait port closed + engine gone.
    4. temp configs LIVE_DSPARK_ON (--dspark on) / DSPARK_OFF (--dspark off) only value differs.
    5. per requested variant: launch temp-config probe server (verify port 8090 free before launch); wait health;
       run owner-probe-ep11.py --depth-only (warm-up + 64K + 256K cold and immediate cached repeat; VRAM snapshots;
       engine-log DSpark/all-draft fields); stop temp server; wait server/engine gone + port released (TCP check).
    6. restore calibration md5 if changed; verify live config md5; systemctl --user start $SERVICE (exact live form
       with --mcp-config); poll health up to 420 s; verify version/model/ctx/slots 3/mcp_tools true/config md5.
    7. exit trap restore guard; never leaves .69 down intentionally.
  estimated downtime: one variant ~11-13 min; both variants ~18-24 min (engine loads ~4.5 min each + probes + restore).
  run one variant: CONFIRM_STOP_MAYA=YES VARIANTS=DSPARK_OFF bash $0
EOF
}

if [ "${CONFIRM_STOP_MAYA:-}" != "YES" ]; then
  plan
  exit 2
fi
if [ ! -f "$CFG" ] || [ ! -x "$PY" ] || [ ! -f "$PROBE_SRC" ]; then
  echo "FAIL: missing $CFG, $PY, or corrected $PROBE_SRC" >&2
  exit 1
fi
mkdir -p "$OUT"
exec > >(tee -a "$OUT/run.log") 2>&1

health_json() { curl -sS --max-time 5 "http://127.0.0.1:$PORT/health" 2>/dev/null || true; }
port_up() { curl -sS --max-time 2 "http://127.0.0.1:$PORT/health" >/dev/null 2>&1; }
port_bound() { ss -H -ltn 2>/dev/null | grep -q ":${PORT}[[:space:]]"; }
wait_port_released() {
  for _ in $(seq 1 75); do
    if ! port_up && ! port_bound; then return 0; fi
    sleep 2
  done
  return 1
}
wait_temp_processes() {
  for _ in $(seq 1 75); do
    if ! pgrep -f "[s]erve/server.py --engine maya --config $OUT/" >/dev/null 2>&1 \
       && ! pgrep -f "[m]aya.py --config $OUT/" >/dev/null 2>&1; then return 0; fi
    sleep 2
  done
  return 1
}

stop_temp_all() {
  for p in $(pgrep -f "[s]erve/server.py --engine maya --config $OUT/" || true); do
    if [ "$(readlink "/proc/$p/cwd" 2>/dev/null || true)" = "$ROOT" ]; then kill -TERM "$p" 2>/dev/null || true; fi
  done
  for p in $(pgrep -f "[m]aya.py --config $OUT/" || true); do
    if [ "$(readlink "/proc/$p/cwd" 2>/dev/null || true)" = "$ROOT" ]; then kill -TERM "$p" 2>/dev/null || true; fi
  done
  wait_temp_processes || true
  if ! systemctl --user is-active --quiet "$SERVICE"; then
    for _ in $(seq 1 40); do
      if ! pgrep -f "$PACK_PATTERN" >/dev/null 2>&1; then break; fi
      sleep 2
    done
    for p in $(pgrep -f "$PACK_PATTERN" || true); do
      if [ "$(readlink "/proc/$p/cwd" 2>/dev/null || true)" = "$ROOT" ]; then kill -TERM "$p" 2>/dev/null || true; fi
    done
    for _ in $(seq 1 30); do
      if ! pgrep -f "$PACK_PATTERN" >/dev/null 2>&1; then break; fi
      sleep 2
    done
  fi
  wait_port_released || true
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
restored = []; bad = []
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
  if ! printf '%s' "$h" | grep -q '"status": "ok"'; then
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

echo "== VIDEO 11 owner DEPTH follow-up start $(date '+%F %T %Z') =="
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
if ! systemctl --user is-active --quiet "$SERVICE"; then echo "FAIL: $SERVICE not active; aborting" >&2; exit 1; fi

echo "-- 2) backup live config + DS4 calibration/learned small files (md5 manifest) --"
python3 - "$CFG" "$ROOT" "$OUT" <<'PYBK'
import hashlib, json, shutil, sys
from pathlib import Path
cfg_path = Path(sys.argv[1]); root = Path(sys.argv[2]); out = Path(sys.argv[3])
cfg = json.loads(cfg_path.read_text()); args = cfg["args"]
packdir = Path(args[args.index("--pack") + 1])
bkdir = out / "backup" / "files"; bkdir.mkdir(parents=True, exist_ok=True)
def md5(p): return hashlib.md5(Path(p).read_bytes()).hexdigest()
cal = []; candidates = []
if packdir.is_dir():
    candidates += sorted(p for p in packdir.iterdir() if p.is_file() and p.stat().st_size <= 8 * 1024 * 1024)
for rel in ("data/expert-profile-ds4.bin", "data/glm-cpu-cal.txt"):
    p = root / rel
    if p.is_file() and p.stat().st_size <= 8 * 1024 * 1024:
        candidates.append(p)
seen = set()
for p in candidates:
    if p.resolve() in seen or p == cfg_path: continue
    seen.add(p.resolve()); idx = len(cal); bk = bkdir / f"{idx:02d}-{p.name}"
    shutil.copy2(p, bk)
    cal.append({"original": str(p), "backup_rel": str(bk.relative_to(out)), "md5": md5(p), "bytes": p.stat().st_size})
live = {"path": str(cfg_path), "backup_rel": "live-config-copy.json", "md5": md5(cfg_path), "bytes": cfg_path.stat().st_size}
(out / "backup" / "manifest.json").write_text(json.dumps({"stamp": str(out.name), "pack_dir": str(packdir), "live_config": live, "calibration": cal}, indent=2))
(out / "backup" / "md5-before.txt").write_text("\n".join(f"{e['md5']}  {e['original']}" for e in cal) + "\n")
print("backup files:", len(cal), "pack_dir:", packdir)
PYBK

echo "-- 3) stop live service (owner-approved) --"
DOWN=1
systemctl --user stop "$SERVICE"
for _ in $(seq 1 60); do
  if ! port_up && ! pgrep -f "[s]erve/server.py --engine maya --config $ROOT/maya-dsv4-1214.json --port $PORT" >/dev/null 2>&1; then break; fi
  sleep 2
done
for pat in "[s]erve/server.py --engine maya --config $CFG --port $PORT" "[m]aya.py --config $CFG --port $PORT" "$PACK_PATTERN"; do
  for p in $(pgrep -f "$pat" || true); do
    if [ "$(readlink "/proc/$p/cwd" 2>/dev/null || true)" = "$ROOT" ]; then kill -TERM "$p" 2>/dev/null || true; fi
  done
done
for _ in $(seq 1 30); do
  if ! port_up && ! pgrep -f "$PACK_PATTERN" >/dev/null 2>&1; then break; fi
  sleep 2
done
if port_up || pgrep -f "$PACK_PATTERN" >/dev/null 2>&1; then
  echo "FAIL: port $PORT or engine still alive after stop; aborting before probes" >&2
  exit 1
fi
echo "server stopped; port $PORT closed; engine gone; GPU free"

echo "-- 4) temp config copies (live config untouched; only --dspark value differs) --"
python3 - "$CFG" "$OUT" <<'PYCFG'
import copy, json, sys
from pathlib import Path
cfg = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[2])
def set_flag(args, flag, value):
    args = list(args); i = args.index(flag); args[i + 1] = str(value); return args
variants = {"LIVE_DSPARK_ON": "on", "DSPARK_OFF": "off"}
arg_map = {}
for name, val in variants.items():
    s = copy.deepcopy(cfg); s["args"] = set_flag(cfg["args"], "--dspark", val)
    s["log"] = str(out / f"probes-depth-{name}-engine.log"); s["port"] = 8090
    (out / f"server-config-{name}.json").write_text(json.dumps(s, indent=1))
    arg_map[name] = s["args"]
    print(name, "args:", s["args"])
(out / "variant-config-diff.json").write_text(json.dumps({"only_flag_intended": "--dspark values differ", "args_on": arg_map["LIVE_DSPARK_ON"], "args_off": arg_map["DSPARK_OFF"], "same_env": cfg.get("env"), "same_gpu": cfg.get("gpu")}, indent=2))
PYCFG

echo "-- 5) depth probes per variant (64K/256K cold + cached repeat) --"
: > "$OUT/raw-status.txt"
for V in $VARIANTS; do
  echo "=== VARIANT $V: temp-config probe server (depth-only) ==="
  for _ in $(seq 1 30); do
    if ! port_up && ! port_bound && ! pgrep -f "$PACK_PATTERN" >/dev/null 2>&1; then break; fi
    sleep 2
  done
  if port_up || port_bound || pgrep -f "$PACK_PATTERN" >/dev/null 2>&1; then
    echo "FAIL: port $PORT still in use or engine alive before launching $V" >&2
    exit 1
  fi
  launch_epoch=$(date +%s)
  ( cd "$ROOT" && setsid nohup "$PY" maya.py --config "$OUT/server-config-$V.json" --port "$PORT" >"$OUT/probe-server-$V.log" 2>&1 < /dev/null & )
  ok=0; cold=""
  for _ in $(seq 1 210); do
    h="$(health_json)"
    if printf '%s' "$h" | grep -q '"status": "ok"'; then
      cold=$(( $(date +%s) - launch_epoch )); printf '%s' "$h" > "$OUT/probe-health-$V.json"; ok=1; break
    fi
    sleep 2
  done
  if [ "$ok" -ne 1 ]; then echo "FAIL: temp probe server $V not healthy in 420 s" >&2; exit 1; fi
  echo "probe server $V ready cold_start=${cold}s"
  python3 - "$V" "$OUT/probe-health-$V.json" <<'PYH'
import json, sys
h = json.loads(open(sys.argv[2]).read())
print("meta:", sys.argv[1], h.get("version"), h.get("model"), h.get("max_context"))
if h.get("version") != "1.2.43" or h.get("model") != "dsv4-1214" or h.get("max_context") != 1048576:
    raise SystemExit("FAIL temp probe server metadata")
PYH
  set +e
  python3 "$OUT/owner-probe-ep11.py" --depth-only --variant "$V" --out "$OUT/probes-depth-$V.json" \
    --engine-log "$OUT/probes-depth-$V-engine.log" --cold-start-s "$cold" --started-epoch "$launch_epoch" \
    | tee "$OUT/probes-depth-$V-run.log"
  probe_rc=${PIPESTATUS[0]}
  set -e
  echo "$V depth_probe_rc=$probe_rc probe_cold_s=$cold probe_json=$OUT/probes-depth-$V.json" >> "$OUT/raw-status.txt"
  if [ "$probe_rc" -ne 0 ]; then echo "FAIL depth probe $V rc=$probe_rc" >&2; exit 1; fi
  stop_temp_all
  if port_up || port_bound || pgrep -f "$PACK_PATTERN" >/dev/null 2>&1; then
    echo "FAIL temp probe server $V did not stop cleanly (port/engine still active)" >&2
    exit 1
  fi
  echo "temp probe server $V stopped; port released; engine gone"
done

echo "-- 6) restore calibration/config and exact live service --"
restore_calibration_and_check_config
if systemctl --user is-active --quiet "$SERVICE"; then echo "FAIL service unexpectedly active before restore" >&2; exit 1; fi
systemctl --user reset-failed "$SERVICE" 2>/dev/null || true
systemctl --user start "$SERVICE"
ok=0
for _ in $(seq 1 210); do
  h="$(health_json)"
  if printf '%s' "$h" | grep -q '"status": "ok"'; then echo "$h" > "$OUT/health-after.json"; ok=1; break; fi
  sleep 2
done
if [ "$ok" -ne 1 ]; then echo "FAIL live service not healthy in 420 s; retry: systemctl --user start $SERVICE" >&2; exit 1; fi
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
  print("FAIL verify after restore", file=sys.stderr); sys.exit(1)
print("VERIFY PASS")
PYVER
DOWN=0

echo "-- 7) summary --"
{
  echo "VIDEO 11 owner DEPTH follow-up summary"
  echo "finish: $(date '+%F %T %Z')"
  echo "config md5 before/after: $(cat "$OUT/config-md5-before.txt") / $(cat "$OUT/config-md5-after.txt")"
  echo "verify: $(cat "$OUT/verify.json" | tr '\n' ' ')"
  cat "$OUT/raw-status.txt"
} | tee "$OUT/SUMMARY.txt"
echo "== DONE $(date '+%F %T %Z') results: $OUT =="
echo "Copy back from Windows: scp -r owner@$HOST:$OUT <windows package>/live/owner-bench/"
