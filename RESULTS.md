# VIDEO 11 — RESULTS (speculative decoding on Tesla V100; DeepSeek DSpark ON vs OFF)

Date: 2026-12-27/28 (owner-run controlled window finished 2026-12-27 22:03 EST; QC/render completed 2026-12-28)
Status: **STEP-8 QC PASSED — AT OWNER REVIEW GATE. NO upload, social kit, repo, or publish folder.**

## Scope locked by owner (2026-12-27 kickoff answers)

- **DeepSeek DSpark ON vs OFF only** on one pack, one rig, same prompts/settings.
- **No constrained-VRAM spill probe** (X's −18% spill case stays external boundary evidence).
- **No Qwen4 MTP / pack-switch arm** → MTP ON/OFF stays **UNVERIFIED**.
- Locked title option 1: **“Does Speculative Decoding Really Speed Up Tesla V100? I Tested Both Ways”** (72 chars; NOT baked into render).
- VIDEO 8/9/10 untouched; no VIDEO 9/10 assets reused. VIDEO 10 is published; VIDEO 8 parked; VIDEO 9 rejected.

## Live engine/lab facts (verified read-only before/after owner windows)

- Project Maya **v1.2.43**, model **dsv4-1214** (DeepSeek-V4.1-Flash-1214 Maya-S), **1,048,576** context, **3 slots**, `mcp_tools: true`.
- Service `maya-ds4.service` active; ExecStart includes `--mcp-config /home/owner/project-maya/mcp-servers.json`; live config md5 **03b4988f63d73c08ee92272df81ce5f5** unchanged before/after windows.
- Lab: **8 Tesla V100s = 3×32 GB + 5×16 GB = 176 GiB**, 56 CPU threads (2× Xeon E5-2680 v4), 503 GiB RAM on `.69` host. All 8 GPUs belong to Project Maya; agent never restarted/reconfigured/reset meter.
- Live config: `--tp 2 --dspark on --dspark-conf 0.35 --prefill-chunk 2048 --parallel 3 --cpu-threads 28 --max-context 1048576`; env `DS4_TP_GGUF_UNEVEN=1`, `DS4_ENGRAM_RAM=1`, `MAYA_DS4_ENGRAM_PIN_THREADS=16`, `MAYA_DS4_DSPARK_CUM=0.35`, `DS4_DSPARK_SAMPLE=1`.
- Nuance: `--dspark off` disables DSpark drafting but **prompt lookup (`--suffix-draft`, default 3) stays on in both arms**; the A/B isolates the DSpark drafter, not every speculative mechanism. `--dspark off` also still loads the 2.54 GB drafter weights on GPU0; `--dspark none` would unload them (not tested).

## Owner-run windows — honest log (agent stayed dark during windows)

| Window dir (`live/owner-bench/`) | Outcome | Notes / fixes |
|---|---|---|
| `bench-ep11-20261228-013350` | Official `maya.py --bench` ON/OFF + short API probes completed; 64K/256K depth probes failed on too-short article corpus; `SUMMARY.txt` empty because restore hook crashed after guard had restored service | Restore hook bug (`backup/backup/files/02-expert-profile.bin` path) fixed; article repeats raised 420/1900 → 1100/4400; `--depth-only` added. Guard health verified service reachable/MCP/slots; config md5 unchanged. |
| `bench-ep11-depth-20261228-021949` | LIVE ON 64K/256K depth probes succeeded | OFF server launch failed: `server.py: error: port 8090 is already in use` (temp server stop did not fully release port). Fix: wait for temp server process + TCP port release + prelaunch port check. Calibration restored, config md5 unchanged, service active. |
| `bench-ep11-depth-20261228-025028` | OFF-only depth retry succeeded | **VERIFY PASS**: all 11 checks true (`health_status_ok`, `version_1_2_43`, `model_dsv4_1214`, `ctx_1048576`, `mcp_tools_true`, `slots_3`, `models_loaded_dsv4_1214`, `config_md5_unchanged`, `calibration_restore_report_before_restart`, `service_active`, `no_temp_probe_process`); restore report expert-profile md5 `ad51d5685acd338ad2f402acbc92a082`; config md5 `03b4988f63d73c08ee92272df81ce5f5`; `depth_probe_rc=0 probe_cold_s=267`. |

Current owner scripts (`src/owner-bench-ep11.sh`, `src/owner-bench-ep11-depth.sh`, `src/owner-probe-ep11.py`) passed `bash -n` / `py_compile` and dry plans exit 2 (syntax checked, NOT executed by agent). Final live capture at 22:11:18 EST confirms service healthy, config md5 unchanged, 3 slots, MCP true.

## Controlled A/B — measured results (owner-run, fixed prompts, greedy, thinking off, 256 new tokens)

### Official `maya.py --bench` (3 greedy structured answers + cold prefill 3 reads)

| Metric | DSpark ON | DSpark OFF | ON vs OFF |
|---|---|---|---|
| Decode median (range) | **78.0 tok/s (60.1–84.8)** | **39.1 tok/s (38.9–40.6)** | **+99.49%** (almost double) |
| Cold prefill @2K median | **669 tok/s** | **669 tok/s** | flat |
| Cold prefill @8K median | **1,299 tok/s** | **1,298 tok/s** | flat |
| DSpark drafts kept | **543/693 = 78.35%** | 0/0 | offered 0 on OFF |
| All drafts kept / lookup | **543/693 = 78.35%** (lookup offered 0 here) | **17/50 = 34.0%** (lookup) | — |
| Official load cold start | 265 s | 265 s | quiet check ON 1 s / OFF 33 s |

### Fixed API probes on temp-config server (3 prompts per class, 256 new tokens)

| Probe class | ON median (range) | OFF median (range) | ON vs OFF |
|---|---|---|---|
| Ordinary prose | **46.9 tok/s (46.0–47.2)** | **39.1 tok/s (39.1–39.2)** | **+19.95%** |
| Code / structured | **74.6 tok/s (72.2–84.5)** | **39.9 tok/s (39.6–40.2)** | **+86.97%** |
| DSpark acceptance | 292/472 = **61.86%** (all drafts DSpark 292/472) | DSpark 0/0; lookup 3/17 = 17.65% | — |
| Probe server cold start | 268 s | 267 s | — |

### Depth probes (64K / 256K cold read + immediate identical cached repeat)

| Depth | ON cold PP | OFF cold PP | ON cold TG | OFF cold TG | ON repeat cached / TG | OFF repeat cached / TG |
|---|---|---|---|---|---|---|
| 65,535 / 65,534 prompt tokens | **1,685.4 tok/s (38.9 s)** | **1,682.7 tok/s (38.9 s)** | **59.9 tok/s (166/215)** | **42.2 tok/s (70/116)** | 65,534/65,535 cached; read **36.9 ms**; TG **59.7** (166/217) | 65,533/65,534 cached; read **36.8 ms**; TG **45.1** (89/146) |
| 262,143 prompt tokens | **1,574.0 tok/s (166.5 s)** | **1,571.9 tok/s (166.8 s)** | **60.8 tok/s (177/232)** | **44.2 tok/s (92/147)** | 262,142/262,143 cached; read **36.3 ms**; TG **60.9** (177/232) | 262,142/262,143 cached; read **36.4 ms**; TG **44.3** (92/147) |

Depth deltas ON vs OFF: 64K cold PP **+0.16%**, cold TG **+41.94%**, repeat TG **+32.37%**; 256K cold PP **+0.13%**, cold TG **+37.56%**, repeat TG **+37.47%**. Depth probe server cold start ON 268 s / OFF 267 s. Every arm used prompt checksums/quiet check; prompt_n values 65,535/65,534 and 262,143/262,143 (256K prompt_n matched at 262,143 both arms).

### Acceptance by class / VRAM / cold starts (all from exact logs, not estimates)

- DSpark acceptance ON: official **78.35%** (543/693), code/structured **505/626 = 80.67%**, ordinary prose **292/472 = 61.86%**, long-context probes **597/732 = 81.56%**; engine DSpark/all-draft on short probes **799/1101 = 72.57%**; OFF had DSpark 0/0 and lookup only (ordinary 3/17 17.65%, code 19/46 41.30%, engine lookup 22/63 34.92%).
- Depth engine logs ON: DSpark 597/732 = 81.56%, all drafts 688/899 = 76.53%, lookup 91/167 = 54.49%. OFF: lookup 343/556 = 61.69%.
- VRAM (`nvidia-smi` used sums, fair delta): short probes end **170,486 MiB ON vs 170,440 OFF (+46 MiB)**; after 256K **171,516 ON vs 171,406 OFF (+110 MiB)**. Official engine layout free totals differ **110 MiB in the other direction** (7,898 ON vs 7,788 OFF MiB) because expert placement shifts; use `nvidia-smi` totals for the footprint delta. Drafter weights **2.54 GB (2,542,110,720 B ≈ 2.42 GiB) on GPU0 in both arms**.
- Delivered narrative numbers: structured +99.5%, code +87.0%, ordinary +20.0%, long-context +41.9%/+37.6%, prefill flat, no measured slowdown on fits-VRAM; **X's −18% spill slowdown is external and not reproduced**.

## Fresh D3 traffic / log audit (read-only capture 22:11:18 EST, 2026-12-27)

- Token meter `dsv4-1214`: **2,873 requests**, **755,650,036 prompt tokens**, **722,882,068 cached = 95.66%**, **3,294,665 output tokens**, **10.97 days = 263.3 h**. Daily rows: Dec16 1; Dec17 143; Dec19 211; Dec20 438; Dec21 789; Dec22 358; Dec23 373; Dec24 44; Dec26 7; Dec27 509 req / 86,913,248 prompt / 96.62% cached / 553,107 output. Nothing reset.
- Current systemd log `/home/owner/project-maya/maya-dsv4-1214-systemd.log`: **362 parsed completed generations**, decode median **61.4**, p10 **31.0**, p90 **81.1**; expert-cache median **100.0%**, min **99.6%**; cold start **266 s**; 3 conversations; no engine waits in current log; finish reasons stop 347/length 13/disconnect 2. Old stale log `/home/owner/dsv4-1214-server.log` not used.
- Production engine segments 20–23: **344 summaries**, prompt **86,227,144**, reused **83,974,137 = 97.39%**, all drafts **342,687/457,957 = 74.83%**, DSpark **312,670/421,789 = 74.13%**, lookup **30,017/36,168 = 82.99%**; **310** prompts ≥100K, **0** ≥512K, max prompt **444,904** (req 1). Segment decode medians 60.6–68.9 tok/s.
- Verbatim captured line: `maya ds4 serve: request 1: prompt 444904 tokens = 0 reused + 444904 read in 350695 ms (1268.6 tok/s), 1509 generated in 24910 ms (60.58 tok/s, 0 conversations running; drafts 1067 of 1339 kept, DSpark 1026 of 1271, lookup 41 of 68)`; latest done line `22:11:16 [maya] done: 1509 tokens in 376 s (60.6 tok/s) (stop, cancel=False), expert cache 100.0% hit`.

## the Gap receipt (official pricing fetched 2026-12-27 + fresh meter band)

- Official DeepSeek pricing: `deepseek-flash` is served by DeepSeek-V4.1-Flash-1214 → **same checkpoint, model gap 0**; 1M context, 384K max output, vision yes; off-peak cached input **$0.003/M**, cache-miss input **$0.15/M**, output **$0.60/M**; peak **$0.006/$0.30/$1.20**; concurrency **2,500**. Paid API tok/s **not published → hosted throughput UNVERIFIED**.
- Fresh band receipt: API **$9.06 off-peak** (cache $2.17 + miss $4.92 + output $1.98) / **$18.12 peak**; electricity for 263.3 h: **$11.85** on 300 W idle basis, **$13.92** on live idle snapshot 352.46 W GPU-only, **$26.34** on 667 W bench basis; **GPUs only, shared rig, calculations not invoices**.
- Verdict: local power is **not cheaper than off-peak API**; vs peak it depends on load (idle below peak, bench above). DSpark changes **speed per watt / tokens per dollar**, not quality; model gap did not move.

## External boundary evidence (not reproduced; source table in RESEARCH.md)

- `[SOURCE:X-SERVASYY]` servasyy_ai controlled article 2026-11-02: 2×V100-32GB (64 GB), 2-bit DeepSeek-V4.1-Flash pack with experts spilling out of VRAM; forced DSpark ON cut decode **20.7 → 17.0 tok/s (−18%)**, prefill **−12%**, **7.5 GB** draft tower; verify phase moved **~3.3× expert bytes** over PCIe 3.0/host RAM; PR #4366 measured **0 gain on Volta**. Agent ran **no spill probe** (owner declined).
- `[SOURCE:CLAIMS]` Chinook Qwen4 381 t/s (5.6× llama.cpp), Qwen3.8-27B+DFlash2 145 t/s; Lapilli Qwen4 147 t/s with drafter on 1×V100 — different engines/quants/workloads; context only.
- Qwen4 FITQ config exists (2×32 GB, Q8_0 MTP drafter, `--drafting auto`), but owner approved only DeepSeek DSpark window; MTP ON/OFF **not tested / UNVERIFIED**.

## UNVERIFIED / residual limits

- **Qwen4 MTP ON/OFF**: not benchmarked (owner declined pack switch) — UNVERIFIED.
- **Constrained-VRAM spill probe**: not run — X's −18% figure is external, not reproduced.
- **Paid API throughput/latency**: not published, not tested — UNVERIFIED.
- **Other engines/quants/workloads**: outside this single engine/quant/build/prompt-set test.
- Owner-window script incidents (restore hook path bug, short article corpus, port 8090 release race) fixed and documented above; final retry verify PASS.
- Quality parity: greedy prompt checksums, not full model quality evaluation.

## Evidence paths (package `06-benchmarks/video-11-speculative-decoding/`)

- `live/ab-summary-2026-12-27.json` + print txt; three owner-bench dirs; `live/capture-2026-12-27.json`; `live/receipt-recompute-2026-12-27.json`
- `qc/vo-chunks-manifest-ep11.json`; `live/timeline-ep11.json`; `live/render-transcript-ep11.json`; `live/whisper-diff-ep11.txt`; `live/whisper-diff-chapters-ep11.txt`; `live/whisper-chapter-starts-ep11.json`
- `qc/srt-audit-ep11.json`; `live/package-qc-ep11.json`; `live/audio-levels-ep11.txt`; `qc/qwen_*`; `live/render-captions-ep11.md`; `live/render-dossier-ep11.md`
- Final render `05-exports/video-11-draft-v1.mp4`; SRT `05-exports/video-11-draft-v1.srt`
- Cards `04-broll/ep11/cards/` (22); thumbnails `04-thumbnails/ep11/`; script `01-scripts/2026-12-27-speculative-decoding-on-tesla-v100-on-vs-off.md`.
