# VIDEO 11 — BENCH-PLAN (fresh, written 2026-12-27)

**Episode:** speculative decoding on Tesla V100 — **DeepSeek-V4.1-Flash-1214 DSpark ON vs OFF**
on the 8× Tesla V100 rig (3×32 GB + 5×16 GB = 176 GB VRAM; dual Xeon E5-2680 v4, 56 threads;
503 GiB RAM) running **Project Maya v1.2.43** on `.69`.
**Fresh episode:** no VIDEO 9 or VIDEO 10 script/VO/cards/thumbnails/timeline/capture numbers are reused.
VIDEO 10 is published; VIDEO 8 is parked at review gate; VIDEO 9 is rejected/archived; nothing else in flight.

**Owner decisions at kickoff (2026-12-27):**
1. Owner-run Maya window: **DeepSeek DSpark ON vs OFF only** (approved). The optional **Qwen4-35B-A3B FITQ-4.0bpw
   MTP ON vs OFF arm was declined** (needs a separate pack-switch window). It is NOT tested in this episode and
   stays **UNVERIFIED**; no MTP result is claimed. X's Qwen/engine drafter marketing claims remain external sources.
2. **No constrained-VRAM spill probe** (default NO approved). We do not attempt to reproduce servasyy_ai's 64 GB
   spill result; the boundary is compared honestly against that dated external A/B and our own fits-VRAM measurement.
3. **No other production task in flight**; proceed.
4. **Title locked from 3 options:** **"Does Speculative Decoding Really Speed Up Tesla V100? I Tested Both Ways"**
   (option 1; 72 chars). Written to `TITLE-OPTIONS.md` before thumbnails/script. Title is not baked into the render.

## Live preflight (read-only, verified 2026-12-27 ~19:30 EST; re-pulled by D1)

- `.69` `/health`: `status ok`, Maya **v1.2.43**, model **dsv4-1214** ("DeepSeek V4.1 1214 · Maya-S"),
  `max_context 1048576`, text+image, **3 slots** (`/props total_slots 3`), **mcp_tools true**,
  default temperature 1.0/top_p 1.0/reasoning high.
- Git: HEAD `a47693dba72018486d0ead05cc4243b8ca73ea85` "Release v1.2.43" (2026-12-26); `git describe`
  **v1.2.43-dirty** (custom uncommitted patches in maya.py/server.py/q4_serve.cpp/strata_vision.cpp; live health 1.2.43).
- Live config `maya-dsv4-1214.json` md5 **03b4988f63d73c08ee92272df81ce5f5**: args
  `--pack .../DeepSeek-V4.1-Flash-1214-Maya-GGUF/Maya-S/maya-ds4 --max-context 1048576 --tp 2 --dspark on
  --cpu-threads 28 --parallel 3 --ablate .../DeepSeek-V4.1-Flash-1214-refusal-direction.gguf --ablate-default off
  --dspark-conf 0.35 --prefill-chunk 2048`; env `DS4_TP_GGUF_UNEVEN=1`, `DS4_ENGRAM_RAM=1`,
  `MAYA_DS4_ENGRAM_PIN_THREADS=16`, `MAYA_DS4_DSPARK_CUM=0.35`, `DS4_DSPARK_SAMPLE=1`; GPUs **[0,1,2,3,4,5,6,7]**.
- Service: systemd user unit **`maya-ds4.service`** active/enabled. ExecStart exactly
  `.venv/bin/python maya.py --config maya-dsv4-1214.json --port 8090 --mcp-config mcp-servers.json`
  (MCP restored); StandardOutput append `maya-dsv4-1214-systemd.log`. Run script `run-maya-dsv4-1214.sh`
  also passes `--mcp-config mcp-servers.json`. Current live PIDs 91725 (maya.py) / 91727 (server.py) / 91729
  (maya-ds4) started 14:45:21 Dec 27. **The relaunch must keep `--mcp-config` / the systemd unit** — never use
  a bare `maya.py` launch that drops MCP (the known v1.2.43 maintenance bug).
- GPU map: 0–2 **Tesla V100-PCIE-32GB** (32,768 MiB each); 3–7 **Tesla V100-PCIE-16GB** (16,384 MiB each);
  0–7 = 180,224 MiB = 176 GiB = 176 GB nominal (`3×32 + 5×16`). Idle-loaded snapshot: 32 GB cards
  31,980/32,052/32,032 MiB used; 16 GB cards 15,142/15,520/15,558/15,180/14,066 MiB used; 39–46 W each, 0% util.
- Host: 2× Xeon E5-2680 v4, 2 sockets × 14 cores × 2 threads = 56 threads; RAM 503 GiB total / 326 GiB available;
  swap 0; root disk 51% used, 5.4 T free; uptime 5h47; load average 6.85/3.50/2.67 (our OpenCode session runs on
  this server; it goes dark while the window stops Maya, so the machine becomes quiet).
- Token meter `token-savings.json` model key `maya-dsv4-1214.json` (since epoch `1797479579.6127422`, Dec 16
  install night), base bands (preflight preview, capture re-pulls final): 31,392,974 uncached input /
  697,715,698 cached input / 3,159,928 output / 2,791 requests; peak bands zero. Daily `dsv4-1214` rows exist for
  Dec 16, 17, 19, 20, 21, 22, 23, 24, 26, 27 (fresh D1 recomputes totals/percentages; values drift daily).
- Logs: **current server log = `/home/owner/project-maya/maya-dsv4-1214-systemd.log`** (8690+ lines, 279
  `done:` lines at preflight; old `/home/owner/dsv4-1214-server.log` is stale Dec-26 output — capture both,
  mark current). Engine log `/home/owner/project-maya/maya-dsv4-1214.log` (105,894 lines, 20 load segments;
  latest segment request 261; request summaries include exact fields
  `drafts K of D kept` and `DSpark K of D` and optionally `lookup ...`). Server log shows restart load
  `still starting (260 s)` -> ready ~14:49:46 and `3 conversations at once (--parallel)`.
- **Do NOT call `/status` in captures**: it embeds the current session's prompt tail (OpenCode traffic on the same
  server); only sanitized numeric fields from logs/health/models/props are stored.
- Flag semantics verified in `docs/FLAGS.md`/`docs/QWEN4.md`: DeepSeek family exposes `--dspark on|off|none`
  (DeepSeek-only DSpark drafting; `docs/FLAGS.md` line 298/342 and Drafting table line 56). Qwen4 exposes
  `--drafting auto|on|off|mtp|...` — `off` disables drafting; `on|mtp` enables MTP; with `--parallel > 1`,
  `auto` leaves drafting off unless explicitly chosen (docs/QWEN4.md 142/268–276). These Qwen semantics are
  recorded but **not benchmarked** because the owner declined the Qwen arm.

**Safety / boundaries:** Agent work is read-only SSH/HTTP/log capture; **no engine stop/start, no config edit,
no pack switch, no `/api/savings/reset`, no second engine/server/pack, no GPU load on `.69` from the agent**.
All engine control is owner-run via the prepared runbook (`OWNER-RUNBOOK.md`, `src/owner-bench-ep11.sh`,
`src/owner-probe-ep11.py`). `.37` is the ComfyUI + Qwen reviewer host; `.64`/`.182` untouched; never paste secrets;
media not committed. The agent goes dark while Maya is down.

---

## D1 — Fresh read-only capture on `.69`

**Goal:** brand-new snapshot dated 2026-12-27, zero VIDEO 10 numbers carried forward. Run
`src/capture-evidence-ep11.py` (GET/log reads only) → `live/capture-2026-12-27.json`,
`live/token-savings-snapshot-2026-12-27.json`, `live/capture-2026-12-27-summary.txt`.

Capture fields:
1. health `/health`, `/v1/models`, `/props` sanitized (slots, ctx, alias, params — omit giant chat template);
2. git describe/HEAD/tag/subject + service unit facts (`systemctl --user show maya-ds4.service` read-only) +
   process tree (maya.py/server.py/maya-ds4 PIDs, cmdlines, cwds);
3. live config JSON/text + md5 (`maya-dsv4-1214.json`), run script text, config stat, env, GPU list;
4. GPU map + `nvidia-smi --query-gpu=index,name,memory.total,memory.used,memory.free,power.draw,utilization.gpu,temperature.gpu`
   rows, compute-apps list, CPU topology, RAM, swap, disk;
5. token meter: `maya-dsv4-1214.json` model record (since, base+peak bands, prices), all daily `dsv4-1214` rows
   aggregated (requests/prompt/cached/uncached/output/cached %), raw file copy;
6. server log (`maya-dsv4-1214-systemd.log` current; old `dsv4-1214-server.log` separately marked stale):
   parsed `done:` lines → decode median/p10/p90/min/max, token-weighted tok/s, median answer tokens/seconds,
   expert-cache hit median/min/max, finish reasons, ready count/timestamps, `still starting` max/current run,
   `conversations at once (--parallel)` lines, engine wait max/count/warn wait max/count/place values,
   canceled/disconnect lines, current-run (after last `ready:`) subset, raw latest done + startup samples,
   cold-start estimate from ready/start timestamps;
7. engine log request-summary segments split on `loading the model`: per segment requests, prompt total,
   reused total/reuse %, read tokens, generated tokens, decode TG median/p10/p90/min/max, **all drafts kept/drawn
   and acceptance %**, **DSpark kept/drawn and acceptance % (exact `DSpark K of D` field; distinguish from all
   drafts `drafts K of D kept`)**, lookup counts if present, prompt-read speed (`pp` read >500 median/p10/p90),
   max prompt + request id, requests ≥100K / ≥512K, recent big samples, verbatim request lines for cards;
8. no restart, no config change, no meter reset, no `/status` prompt capture.

**Aggregates must be labelled "read-only production logs"**, not a controlled A/B; our own OpenCode session
traffic is included in real-use numbers (disclose; no queue contamination claim).

## D2 — Controlled A/B via OWNER-RUNBOOK (DeepSeek DSpark ON vs OFF)

**Gold standard + fixed probes, owner-driven, agent dark.** `OWNER-RUNBOOK.md` + scripts do:
1. Preflight and backups: health/version/model/slots/MCP; md5 live config; copy live config and DS4 calibration/
   learned small files to result dir; verify config md5 stays `03b4988f...`.
2. Stop ONLY `maya-ds4.service` (systemctl --user stop, SIGTERM; wait port 8090 closed, engine gone). **Never**
   start a second server or modify the live config; variants are temp JSON copies under the result dir.
3. Two variants, same pack/GPU map/context/parallel/args/env **except `--dspark`**:
   - **LIVE_DSPARK_ON** — exact live args (`--dspark on`, `--dspark-conf 0.35`, `--prefill-chunk 2048`,
     `--tp 2`, `--parallel 3`, `--cpu-threads 28`, env unchanged);
   - **DSPARK_OFF** — same args with `--dspark off` (value-only delta; keep `--dspark-conf` env/arg identical as
     inert config; no other change). **Engine nuance to disclose:** `--dspark off` disables the DSpark drafter,
     but DeepSeek's prompt lookup (`--suffix-draft`, default 3) remains enabled in both arms (docs/SETTINGS.md
     1114; `src/ds4/ds4_main.cpp` sets `o.lookup = suffix_draft > 0`). The A/B therefore isolates **DSpark**,
     not all speculative mechanisms; both arms' engine summaries report `lookup K of D` separately from `DSpark K of D`.
   Each temp config redirects `log` to the result dir so live engine logs are untouched.
4. **Official `maya.py --bench`** per variant:
   `.venv/bin/python maya.py --bench --config <tempcfg> --bench-wait 5` from `/home/owner/project-maya`.
   It runs one engine session: load → 2K warm-up (32 tokens) → **3 answers of 256 tokens on official structured
   topics** (greedy, `temperature=0`, thinking off; topics CSV parser, photosynthesis, HTML canvas) → **PP @2K
   and 8K ×3 cold reads** (different doc openings, no prefix reuse) → medians/min–max, drafting choice + acceptance,
   wall phases. Quiet check: GPU in use / CPU load ≥2.0 refuses; if the first attempt fails on quietness, wait and
   retry **once** (`--bench-wait` lets it wait up to 5 min). Record rc, wall time, `maya-bench.txt`,
   `maya-bench.log`, `.bench-logs/this-r1.log`, quiet/load evidence. Copy outputs per variant; do not overwrite live
   results with temp data (root `maya-bench.txt` copied out; live config untouched).
5. **Fixed API probe classes** per variant after official bench: launch temp config server on 8090
   (`maya.py --config <tempcfg> --port 8090`; log to result dir; health ok; slots 3; ~4 min cold start), run
   `owner-probe-ep11.py` (greedy `temperature=0`, `chat_template_kwargs enable_thinking=false`,
   `reasoning_effort="none"`, `max_tokens=256`, stream false — same both variants; record request bodies/settings):
   - **ordinary prose**: 3 fixed prompts, 3 answers/variant (256 tokens each);
   - **code/structured**: 3 fixed prompts (Python CSV parser, HTML canvas, SQL/JSON spec-style task), 3 answers/variant;
   - **long-context repeat 64K and 256K**: one fixed calibrated prompt per size (via `/tokenize` + `/detokenize`,
     target ~65,536 / ~262,144 prompt tokens; unique opening so cold) → cold read + immediate identical repeat
     (cached prefix reuse; record prompt_n, cached tokens, read ms, PP, TG, acceptance, wall);
   - store raw timings (`prompt_ms`, `predicted_ms`, `prompt_per_second`, `predicted_per_second`, `cache_n`,
     `draft_n`, `draft_n_accepted`), completion/prompt tokens, finish reason, short content head/tail, sha256s
     (not full prompt bodies);
   - snapshot `nvidia-smi` per GPU (memory used/free, power, util) before/at end; record variant server cold-start
     wall (launch→health), engine log path, server log; parse temp engine log request summaries for **all drafts
     kept/drawn** and **DSpark kept/drawn** exact fields; no `/status` prompt capture.
6. Stop temp probe server anchored to the temp config (SIGTERM, wait port closed/engine gone) before next variant.
7. **Restore exact live service**: `systemctl --user start maya-ds4.service` (ExecStart includes `--mcp-config`),
   poll `/health` up to 360 s, verify `status ok`, `version 1.2.43`, `model dsv4-1214`, `max_context 1048576`,
   `mcp_tools true`, `/props total_slots 3`, `/v1/models` loaded, live config md5 unchanged, service active,
   no second engine. Exit trap guarantees an attempted restore if any step fails; never leaves `.69` down.
8. Results under `/home/owner/bench-ep11-<UTC stamp>/`: `SUMMARY.txt`, `health-before/after.json`,
   `props-before/after.json`, `models-after.json`, `verify.json`, backup config/calibration/checksum files,
   `bench-config-*.json`, `server-config-*.json`, `*.log`, `official-*-maya-bench.txt`, `official-*-engine.log`,
   `probes-*.json`, `probes-*-engine.log`, `summary.json`. Copy back via scp to package `live/owner-bench/`.

**Runbook command sequence** (owner only; agent does not run it):
```bash
scp 06-benchmarks/video-11-speculative-decoding/src/owner-bench-ep11.sh owner@LAN-TOOL-HOST:/tmp/owner-bench-ep11.sh
scp 06-benchmarks/video-11-speculative-decoding/src/owner-probe-ep11.py owner@LAN-TOOL-HOST:/tmp/owner-probe-ep11.py
ssh owner@LAN-TOOL-HOST 'bash -n /tmp/owner-bench-ep11.sh && bash /tmp/owner-bench-ep11.sh'         # dry plan, exit 2
ssh owner@LAN-TOOL-HOST 'CONFIRM_STOP_MAYA=YES bash /tmp/owner-bench-ep11.sh'                        # real window
scp -r owner@LAN-TOOL-HOST:/home/owner/bench-ep11-* 06-benchmarks/video-11-speculative-decoding/live/owner-bench/
```
Estimated down time ~25–35 min (2 official bench loads + 2 probe-server loads + final live restore load, each
engine load ~4 min at v1.2.43; probe long-context adds wall). Actual times recorded. If owner cannot run this
window, live A/B stays **UNVERIFIED**; no A/B numbers are invented.

**Measurement outputs to report (fresh, 2026-12-27):**
- Decode tok/s: structured (official 3 answers; median/min–max per variant), ordinary prose (3), code/structured (3);
- PP @2K and 8K cold (official 3 each; median/min–max per variant);
- Long-context 64K/256K: cold PP tok/s, read time, cached repeat read ms/tokens, decode tok/s, acceptance;
- DSpark acceptance/drafts: official bench drafting line + engine log exact DSpark kept/drawn and all drafts
  kept/drawn; API probe timings `draft_n_accepted/draft_n` + engine log DSpark; delta ON vs OFF;
- Draft window/behavior (`dspark-conf 0.35`; engine draft-window facts in layout line if printed; state exact
  observed setting, don't invent window size);
- VRAM per GPU per variant (nvidia-smi memory used/free; compare ON vs OFF — DSpark draft tower footprint),
  cold start load seconds, wall times per phase;
- Medians + spreads for all 3-answer classes; ON/OFF absolute and % deltas; same prompts/settings.

## D3 — Real-use log audit (fresh)

Re-pull at capture time (D1; after owner run optionally capture again if new traffic), no VIDEO 10 numbers:
- Meter bands + daily rows since Dec-16 install; requests, uncached/cached prompt, cached %, output, per-day rows;
- Server log: decode median/p10/p90, expert-cache hit, cold start, queue waits, canceled disconnect, max prompt;
- Engine summaries: reuse %, decode median/p10/p90, **DSpark kept/drawn vs all drafts kept/drawn exact fields**,
  DSpark acceptance vs all-draft acceptance, lookup counts if present, prompt-read rates, max prompt, sample
  verbatim request line, current-run vs earlier segments;
- Separate `maya-dsv4-1214-systemd.log` (current) from old `dsv4-1214-server.log`; disclose shared-rig/OpenCode
  traffic; labels "read-only production logs".

## D4 — Limits / boundary

- Fits-VRAM case: pack fits in 176 GiB VRAM across 8 cards (expert cache 99.5–100% in logs); DSpark tower
  adds VRAM — measure GPU memory difference ON vs OFF and report spare room.
- X's 64 GB spill case (servasyy_ai 2026-11-02, external source): forcing `--dspark on` when experts spill VRAM
  cut decode 20.7→17.0 tok/s (−18%), prefill −12%, wasted 7.5 GB VRAM; verify phase moves 3.3× expert bytes over
  PCIe 3.0/host RAM; PR #4366 0 gain on Volta (20.7 vs 21.1). **Not reproduced**; our rig fits. Boundary condition:
  speculative verify pays only if acceptance gain exceeds draft tower + verification overhead; when experts spill,
  verifying multiple drafted tokens re-fetches spilled expert bytes, turning a speedup into a slowdown. Show X's
  mechanism as external claim, our own mechanism/acceptance/VRAM as measured. No constrained-VRAM probe (owner NO).
- Slots: 3 live slots vs 1; each extra slot takes context VRAM from expert cache (docs/FLAGS.md 130); 3 slots live
  today (verified `/props`), historical 2 slots not current.
- Context: 1M max context (1,048,576); engram RAM settings (`DS4_ENGRAM_RAM=1`, `MAYA_DS4_ENGRAM_PIN_THREADS=16`);
  cold prefill 64K/256K; long-context repeat cache behavior.
- Qwen4-35B-A3B FITQ-4.0bpw: config/pack present (2×32GB, 30.2 GB incl 10.6 GB n-gram table in RAM, Q8_0 MTP
  drafter, 1M ctx, --parallel 4, --drafting auto); MTP arm **not approved/not run** → UNVERIFIED; docs semantics
  recorded; no claims.
- API limits: paid APIs do not publish tok/s; local 3 slots vs DeepSeek published 2,500 concurrency (re-verify).

## D5 — The Gap receipt

- Re-fetch official DeepSeek pricing (api-docs.deepseek.com, 2026-12-27) and save full content:
  verify `deepseek-flash` is served by DeepSeek-V4.1-Flash-1214 (same checkpoint → **model gap 0**); cache-hit/
  miss/output rates off-peak vs peak, 2x peak multiplier, context, concurrency 2,500; secondary cross-check.
- Compute fresh D1 token bands at official rates (off-peak + peak) with formula shown in
  `src/recalc-gap-ep11.py` → `live/receipt-recompute-2026-12-27.json`. Calculations, not invoices.
- Electricity: ep-4 measured 667 W bench-load / ~300 W idle at stated $0.15/kWh, GPUs-only honesty note; use fresh
  capture elapsed hours; report live idle snapshot GPU watts → sensitivity range. Rig shared; not an invoice.
- Paid APIs don't publish tok/s → speed claim UNVERIFIED; the test changes local throughput and speed per watt/
  token cost, not model quality. If A/B measured, compute ON/OFF local power-per-token sensitivity from measured
  decode ratios (clearly hypotheticals/labels, not measured wall power during bench; or avoid if overreach).
- State whether Gap moved since last episode: same checkpoint/model gap 0, local power vs API bill likely similar;
  report fresh numbers and verdict honestly. Qwen4 pricing not needed because Qwen arm skipped; if referenced,
  re-verify official Alibaba Model Studio rates first (research had $0.06/$0.36/$0.003 per 1M; Qwen4-Max secondary).

## Deliverables & gate

- Package `06-benchmarks/video-11-speculative-decoding/`: BENCH-PLAN.md, TITLE-OPTIONS.md, OWNER-RUNBOOK.md,
  RESULTS.md, RESEARCH.md, live/, src/, tests/, references/, qc/, README.md, QC-ep11-v1.md, verify.sh.
- Fresh `04-thumbnails/ep11/`: 3 MOSS-Image scenes on `.37` + PIL headlines 1280×720 concepts + 640×360 previews;
  Qwen-first uncropped scene review then final review; no old scenes/concepts. One idea, ≤4 words, no unmeasured
  result baked in; staged FINAL = recommended concept pending owner at gate.
- Fresh `01-scripts/2026-12-27-speculative-decoding-on-tesla-v100-on-vs-off.md`: ~1,800–2,100 words, 9 chapters
  + the Gap, [MEASURE]/[SOURCE] filled after owner window; installation/workflow ≤45 s; method disclosure; raw A/B
  table; boundary condition; honest caveats; verdict; no unmeasured result baked in.
- Fresh `04-broll/ep11/cards/`: 1920×1080 typeset charts/log cards from actual capture; overflow+overlap audit 0;
  Qwen/vision QC; no old cards/reused clips, no AI terminal/code screens.
- Fresh `03-audio/final-ep11/`: Kokoro `am_michael` chunks, speeds 1.0–1.15 max, 135–155 wpm, no chapter sped up;
  Whisper round-trip sample checks + respelling fixes (e.g. "D-spark", "V-one-hundred", "DeepSeek").
- Measured Whisper-snapped timeline `live/timeline-ep11.json` + SRT; render
  `05-exports/video-11-draft-v1.mp4` 1920×1080@30 H.264/AAC 48 kHz stereo.
- Step-8 yt-dossier QC hard gate (id e.g. `ep11v1local0`): Whisper round-trip vs script, ≤16 frames, captions,
  dossier cold-read, audio levels/clipping, SRT coverage, fresh 1080p frame-sheet Qwen review; fix/re-run.
- Stop at REVIEW GATE: no upload/social kit/repo without owner approval. `.37` ComfyUI/Qwen per comfyui-flow.
