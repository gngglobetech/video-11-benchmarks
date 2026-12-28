# VIDEO 11 — OWNER RUNBOOK: DeepSeek DSpark ON vs OFF controlled window

**Status at preparation:** NOT executed by the agent. Agent work is read-only; scripts are prepared and
syntax-checked. The owner must run the window; OpenCode/Maya goes dark while `.69` is stopped. Fill `RESULTS.md`,
script `[MEASURE]` blocks, and cards only after results come back.

**Owner-approved scope (2026-12-27):** DeepSeek-V4.1-Flash-1214 **DSpark ON vs OFF only**; **no constrained-VRAM
spill probe**; **no Qwen4 pack-switch / MTP arm** (skipped, UNVERIFIED). **Title locked:** option 1.

**Maya live facts verified 2026-12-27 (preflight):** v1.2.43, dsv4-1214, 1,048,576 ctx, 3 slots, mcp_tools true;
live config `maya-dsv4-1214.json` md5 `03b4988f63d73c08ee92272df81ce5f5`; service `maya-ds4.service` enabled/active
with ExecStart `.venv/bin/python maya.py --config maya-dsv4-1214.json --port 8090 --mcp-config mcp-servers.json`;
live PIDs: 91725 maya.py / 91727 server.py / 91729 maya-ds4. The relaunch uses the systemd unit so MCP is restored
— **not** a bare `maya.py --yes ...` launch that would drop `--mcp-config`.

## What the window measures

Two temp-config variants; **same pack, same GPU map (0–7), same context, same `--parallel 3`, `--tp 2`,
`--dspark-conf 0.35`, `--prefill-chunk 2048`, `--cpu-threads 28`, same env**; **only `--dspark on` vs `--dspark off`**:

1. **LIVE_DSPARK_ON** — live args as-is (`--dspark on`).
2. **DSPARK_OFF** — same args with `--dspark off` (value-only delta; `--dspark-conf 0.35`/env kept identical).

**Engine nuance (disclose in results/script):** `--dspark off` turns off the DSpark drafter but prompt lookup
(`--suffix-draft`, default 3) stays on in both arms; the A/B isolates DSpark, not every speculative mechanism.
Engine request summaries report `lookup K of D` separately from `DSpark K of D`; probe/engine logs capture both.

Per variant:
- **Official `maya.py --bench`** (`--config <tempcfg> --bench-wait 5`): one engine load; 2K warm-up 32 tokens;
  **3 answers of 256 tokens** on official structured topics (CSV parser, photosynthesis, HTML canvas), greedy,
  thinking off; **PP @2K and 8K ×3 cold reads**; medians/min–max, drafting/acceptance line, wall phases. If the
  quiet check fails once (CPU load ≥2.0/GPU busy), the script waits 30 s and retries **once**. Outputs copied as
  `official-*-maya-bench.txt`, `official-*-engine.log`, `official-*r1.log`, per-attempt stdout log.
- **Fixed API probe arm** on a temp-config server (after official bench): warm-up then 3 ordinary prose prompts
  ×256 tokens, 3 code/structured prompts ×256 tokens, fixed calibrated **64K** and **256K** prompt cold read +
  immediate identical cached repeat, nvidia-smi per-GPU snapshots, engine-log request summaries with exact
  **`DSpark K of D`** and **all drafts `drafts K of D kept`** fields. Settings: greedy `temperature=0`,
  `max_tokens=256`, `reasoning_effort=none`, `chat_template_kwargs.enable_thinking=false`, stream off.
  Prompt specs + sha256s stored (prompt bodies not stored). Results: `probes-LIVE_DSPARK_ON.json`,
  `probes-DSPARK_OFF.json`, probe engine logs.

Total engine loads: 2 official bench + 2 probe servers + 1 live restore ≈ 4–5 min each at v1.2.43 plus probe wall;
**estimated downtime ~25–35 min**. Actual times in `SUMMARY.txt`/logs. Only temp configs are written; live config
is copied to backup and md5-verified unchanged. DS4 calibration/learned small files are backed up before stop;
the script restores changed calibration files before the live restart, then verifies config md5/slots/MCP/health.

## Owner command sequence (run from Windows Git Bash)

```bash
# 0) stage the two scripts and syntax-check on .69 (read-only staging)
scp 06-benchmarks/video-11-speculative-decoding/src/owner-bench-ep11.sh owner@LAN-TOOL-HOST:/tmp/owner-bench-ep11.sh
scp 06-benchmarks/video-11-speculative-decoding/src/owner-probe-ep11.py owner@LAN-TOOL-HOST:/tmp/owner-probe-ep11.py
ssh owner@LAN-TOOL-HOST 'bash -n /tmp/owner-bench-ep11.sh && python3 -m py_compile /tmp/owner-probe-ep11.py && bash /tmp/owner-bench-ep11.sh'   # dry plan, exit 2, no changes

# 1) real owner-run window (accept ~25-35 min downtime; OpenCode/Maya goes dark)
ssh owner@LAN-TOOL-HOST 'CONFIRM_STOP_MAYA=YES bash /tmp/owner-bench-ep11.sh'

# 2) copy results back to the package (read-only pull from .69)
scp -r owner@LAN-TOOL-HOST:/home/owner/bench-ep11-* 06-benchmarks/video-11-speculative-decoding/live/owner-bench/
```

The script refuses without `CONFIRM_STOP_MAYA=YES` (prints plan, exit 2). It checks that the probe script is in
`/tmp`; if missing it aborts **before** stopping.

## Safety design inside `owner-bench-ep11.sh`

1. Preflight requires health ok v1.2.43 / dsv4-1214 / 1,048,576 / mcp_tools true, slots 3, service active; records
   health/props/models/processes/config md5/service ExecStart, copies live config.
2. Backs up live config + DS4 pack small calibration/learned files + `data/expert-profile-ds4.bin`; writes md5
   manifest. Live config is never modified; only `bench-config-*.json` / `server-config-*.json` temp copies in the
   result dir (with temp `log` paths). Variant diff file records `--dspark` as the only flag difference.
3. Stops **only** `systemctl --user stop maya-ds4.service`, waits port 8090 closed + engine gone (SIGTERM only;
   anchored to this project/config/engine pattern if leftovers).
4. Official bench runs from `/home/owner/project-maya` with `.venv/bin/python`; quiet check is upstream's
   (`--bench-wait 5`); retry once only after 30 s if exit nonzero. Copies `maya-bench.txt`, `maya-bench.log`,
   `.bench-logs/this-r1.log`; removes only those transient root bench outputs before each attempt (never live
   config/logs).
5. Probe server launched with temp config via `maya.py --config <temp> --port 8090` (no `--mcp-config` needed for
   probes; health meta verified v1.2.43/dsv4-1214/1M); runs probe script; stops anchored temp server/engine; waits
   port closed + engine gone before next variant.
6. Restores calibration md5 from backup if any changed, checks live config md5 unchanged, then restarts the **exact
   live service**: `systemctl --user start maya-ds4.service` (ExecStart includes `--mcp-config mcp-servers.json`,
   StandardOutput append `maya-dsv4-1214-systemd.log`). Polls `/health` up to 420 s (~4 min load), then captures
   `/props`, `/models` and verifies: health ok v1.2.43, model dsv4-1214, ctx 1,048,576, **mcp_tools true**, slots
   **3**, model loaded, config md5 unchanged, service active, no temp probe process → `VERIFY PASS`.
7. `EXIT` trap with a restore guard: if any step fails after service stop, kills temp probe processes (only if live
   service is inactive), restores calibration/config check, starts `maya-ds4.service`, polls health up to 420 s;
   never intentionally leaves `.69` down. If health still fails, prints the exact retry command and rollback check:
   `systemctl --user start maya-ds4.service`; read-only rollback check `sh tools/rollback-v1.2.43.sh check`
   (do NOT run rollback `all` unless the owner decides).

## Acceptance after owner run

- `SUMMARY.txt` shows both variants official rc=0 and probe rc=0 + per-variant walls/cold starts, health-after,
  props-after (3 slots), config md5 before/after, `verify.json` checks all true / `VERIFY PASS`.
- Quote verbatim from:
  - `official-LIVE_DSPARK_ON-maya-bench.txt` / `official-DSPARK_OFF-maya-bench.txt`: decode medians/min–max,
    PP 2K/8K medians, drafting line, wall phases; parse their engine logs for DSpark/draft fields.
  - `probes-*.json`: ordinary, code/structured, long-context cold/repeat medians/min–max, acceptance, VRAM rows,
    cold start; engine_log summaries exact DSpark vs all drafts.
- If the window cannot run: keep official bench/A-B **UNVERIFIED**; no invented numbers.

## Rollback / restore notes

- Live config md5 must match `03b4988f63d73c08ee92272df81ce5f5`; if not, STOP and investigate (script aborts,
  never edits live config).
- Service unit file is unchanged (`~/.config/systemd/user/maya-ds4.service`); no pack switch; Qwen4 pack untouched.
- Existing v1.2.43 backup exists (`backups/pre-v1.2.43-20261226-113223`, `.last-backup-v1.2.43`); rollback
  `check` is read-only; do not rollback unless decided.
