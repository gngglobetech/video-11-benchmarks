# Video 11 benchmarks — speculative decoding on Tesla V100 (DeepSeek DSpark ON vs OFF)

VIDEO 11: **"Does Speculative Decoding Really Speed Up Tesla V100? I Tested Both Ways"** (13:42, 1920×1080@30).
A fresh controlled A/B on the channel's 8× Tesla V100 home-lab rig (3×32GB + 5×16GB = 176GB VRAM,
503GB RAM, 56 CPU threads) running **Project Maya v1.2.43** with **DeepSeek-V4.1-Flash-1214** (`dsv4-1214`,
1,048,576 context, 3 slots, MCP tools restored).

Owner-approved scope: **DeepSeek DSpark ON vs OFF only**. No constrained-VRAM spill probe; no Qwen4 MTP /
pack-switch arm (**UNVERIFIED**). X's −18% 64GB spill slowdown (servasyy_ai, 2026-11-02) is external boundary
evidence, **not reproduced locally**.

Published video (2026-12-28, Public): **https://youtu.be/N_D7xkYC-1s** — on **Douglas AI - GNG Globetech**
(YouTube). Benchmark package: this repo.

## Headline measurements

| Measurement | Fresh value | Label |
|---|---|---|
| Official structured decode | **78.0 tok/s ON vs 39.1 OFF (+99.49%)**; ranges ON 60.1–84.8, OFF 38.9–40.6; 3 greedy 256-token answers | owner-run `maya.py --bench` |
| Official DSpark acceptance | ON **543/693 = 78.35%**; all drafts also 543/693 (lookup offered 0); OFF DSpark 0/0, prompt lookup 17/50 = 34.0% | official engine logs |
| Official cold prefill | **669/669 tok/s @2K**; **1,299/1,298 tok/s @8K** | official bench, 3 reads each |
| Fixed probes: ordinary prose | **46.9 ON (46.0–47.2) vs 39.1 OFF (39.1–39.2)** = **+19.95%**; DSpark acceptance 292/472 = 61.86% | temp-config HTTP probes (greedy, thinking off, 256 new tokens) |
| Fixed probes: code/structured | **74.6 ON (72.2–84.5) vs 39.9 OFF (39.6–40.2)** = **+86.97%**; DSpark acceptance 505/626 = 80.67% | temp-config HTTP probes |
| Depth 64K (prompt_n 65,535/65,534) | cold PP **1,685.4 ON vs 1,682.7 OFF tok/s**; cold TG **59.9 vs 42.2** (+41.94%); repeat cached 65,534/65,535, read 36.9 ms, TG 59.7 vs 45.1 (+32.37%) | temp-config depth probes |
| Depth 256K (prompt_n 262,143) | cold PP **1,574.0 vs 1,571.9 tok/s**; cold TG **60.8 vs 44.2** (+37.56%); repeat cached 262,142/262,143, read 36.3 ms, TG 60.9 vs 44.3 (+37.47%) | temp-config depth probes |
| Acceptance by class (ON) | official 78.35%, code 80.67%, ordinary 61.86%, long-context probes 81.56% (597/732) | engine logs |
| VRAM footprint delta | ON used **+46 MiB** more after short probes (170,486 vs 170,440 MiB); **+110 MiB** after 256K (171,516 vs 171,406 MiB); drafter 2.54 GB on GPU0 both arms; `--dspark off` disables drafting, not loading | nvidia-smi snapshots |
| Cold starts | official load 265 s ON / 265 s OFF; probe servers 268 ON / 267 OFF s; depth 268/267 s | owner window |
| Real-use meter (22:11:18 EST capture) | 2,873 requests; 755,650,036 prompt tokens; 722,882,068 cached (**95.66%**); 3,294,665 output; 10.97 days / 263.3 h | read-only production capture |
| Current server log | 362 completed generations; decode median **61.4 tok/s** (p10 31.0 / p90 81.1); expert-cache median **100.0%** (min 99.6%); cold 266 s; 3 slots; no current waits | current systemd log |
| Production engine summaries (segs 20–23) | 344 summaries; reuse **97.39%**; DSpark **312,670/421,789 = 74.13%**; all drafts **342,687/457,957 = 74.83%**; lookup **30,017/36,168 = 82.99%**; max prompt 444,904 (req 1); 310 ≥100K, 0 ≥512K | engine log |
| the Gap receipt | model gap **0** (official deepseek-flash = same DeepSeek-V4.1-Flash-1214 checkpoint); API **$9.06 off-peak / $18.12 peak**; power **$11.85 idle300 / $13.92 live idle 352.46 W / $26.34 bench667** for 263.3 h | official pricing fetched 2026-12-27 + calculations, not invoices; GPUs-only |

**Verdict (fits-VRAM case):** DSpark sped this rig up rather than slowing it down — structured decode almost
double, code +87%, ordinary prose +20%, long-context decode +38% to +42%, prefill flat, **no slowdown measured here**.
X's −18% spill slowdown is the other side of a memory-capacity boundary: 64GB rig with experts spilling to host
RAM, verification multiplying PCIe traffic; external, **not reproduced**. Prompt lookup (`--suffix-draft`,
default 3) stays on in both arms, so the A/B isolates the DSpark drafter, not every speculative mechanism.

**Model gap = 0:** paid API `deepseek-flash` is served by DeepSeek-V4.1-Flash-1214, same checkpoint. Paid API
throughput/latency is not published → **UNVERIFIED**; 3 local slots vs 2,500 API concurrency. Local power is
**not cheaper than the off-peak API bill**; vs peak it depends on load (idle below peak, bench above). DSpark
changes speed per watt / tokens per dollar, not quality.

## Owner-run window honesty

Owner ran three windows while the agent stayed dark; live config md5 stayed
`03b4988f63d73c08ee92272df81ce5f5` and service was restored:
- `bench-ep11-20261228-013350`: official bench + short probes rc=0 both arms; 64K/256K failed on too-short corpus; restore hook path bug fixed; guard restored service.
- `bench-ep11-depth-20261228-021949`: ON depth probes succeeded; OFF launch hit port-8090 still-bound race.
- `bench-ep11-depth-20261228-025028`: OFF retry **VERIFY PASS** (all 11 checks true; calibration restored; config md5 unchanged; service active; 3 slots; MCP true).
Fixes: article repeats 1100/4400; `--depth-only`; restore backup path; wait for temp process + TCP port release + prelaunch port check. Scripts are included in `src/` for reproduction. The agent did not restart/reconfigure `.69`.

## Contents

- `BENCH-PLAN.md`, `OWNER-RUNBOOK.md`, `TITLE-OPTIONS.md` — fresh plan, owner-run window runbook, locked title rationale.
- `RESULTS.md` — full fresh results, per-class acceptance, depth, VRAM, logs, Gap receipt, window log.
- `RESEARCH.md` — source table and honesty labels (X spill external; marketing claims context; official pricing).
- `QC-ep11-v1.md` — Step-8 yt-dossier QC hard gate: cards/thumbnail Qwen verdicts, Whisper round-trips, SRT audit, frames/captions/dossier, frame-sheet Qwen review, audio levels, exit codes.
- `chapter-timestamps.md` — measured chapter stamps and draft YouTube timestamps.
- `live/` — sanitized raw evidence: `ab-summary-2026-12-27.json`, `capture-2026-12-27.json`, token-savings snapshot, Gap receipt, timeline, transcript JSON/TXT, Whisper diffs, SRT/package QC, audio levels, yt-dossier logs, owner-window final verify, verify log.
- `src/` — capture / Gap receipt / summarize / owner-probe / owner-bench scripts (owner-only window, not executed by agent), Whisper round-trip, SRT builder, packaging QC, frame-sheet manifest/compose, Qwen review runner.
- `references/` — official DeepSeek pricing page (fetched 2026-12-27), rate-limit/concurrency page, secondary Requesty pricing corroboration.
- `qc/` — SRT audit, VO chunk manifest, Qwen cards/frames/thumbs manifests + review run logs.

## Method / honesty

- Official `maya.py --bench` on temp-config copies: one engine session per arm, 3 greedy thinking-off
  256-token structured answers, cold prefill @2K/8K ×3; only flag changed is `--dspark on` vs `off`.
- Fixed API probes ran on a temp-config server: greedy `temperature=0`, thinking off, `max_tokens=256`,
  3 prompts per short class, calibrated 64K/256K prompts cold+immediate cached repeat; VRAM snapshots;
  exact engine fields `DSpark K of D`, `drafts K of D kept`, `lookup K of D` kept separately.
- Real-use numbers are read-only capture at 2026-12-27 22:11:18 EST; meter/logs move with shared-rig traffic
  (includes the agent's own OpenCode traffic). Stale old server log is not mixed in.
- Cost figures are calculations, not invoices: fresh token bands × official DeepSeek rates; electricity =
  263.3 h × ep-4 GPU-wall basis (667 W bench / ~300 W idle) plus live idle snapshot 352.46 W at stated
  $0.15/kWh, GPUs-only, shared rig.
- Limitations: Qwen4 MTP ON/OFF UNVERIFIED (owner declined pack switch); constrained-VRAM spill probe not run;
  paid API tok/s UNVERIFIED; single engine/quant/build/prompt set; greedy parity checks prompt hashes, not
  model quality.

## License / attribution

Channel: Douglas AI - GNG Globetech. Measurements/docs are provided for transparency/reproduction.
Official vendor pricing text is quoted with source URLs and fetch dates.
