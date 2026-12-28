# VIDEO 11 — RESEARCH / SOURCE TABLE (research refreshed 2026-12-27; X controversy captured 2026-12-24)

**Topic:** speculative decoding on Tesla V100 — DeepSeek-V4.1-Flash-1214 **DSpark ON vs OFF** on the channel's
8× V100 fits-VRAM rig, with X's 64 GB spill result as external boundary evidence. Fresh capture; no VIDEO 10
numbers reused. Qwen4 MTP arm **declined by owner** (not tested).

## Source table (load-bearing claims)

| URL / local path | Title / account | Date / version | Supports |
|---|---|---|---|
| https://x.com/servasyy_ai/article/2117209604174311760 | huangserva / servasyy_ai — 4090 / dual V100 controlled article | 2026-11-02 (captured in live X research 2026-12-24 via owner's logged-in Chrome; not re-fetched 2026-12-27) | Dual V100-32GB (64 GB) DeepSeek-V4.1-Flash 2-bit: forcing `--dspark on` when experts spill VRAM dropped decode **20.7 → 17.0 tok/s (−18%)**, prefill **−12%**, wasted **7.5 GB VRAM** on draft tower; cause = verify phase moves **3.3× expert bytes** over PCIe 3.0/host RAM; PR #4366 measured **0 gain on Volta** (20.7 vs 21.1). External result; **NOT reproduced** on our 176 GB fits-VRAM rig. |
| https://x.com/danexpo/status/2129649945871618244 | Danexpo — Chinook v0.2.0 | 2026-12-06 | Engine marketing counterpart: Qwen4-35B **381 t/s** (5.6× llama.cpp), Qwen3.8-27B+DFlash2 **145 t/s**, Gemma 4 243, Inkling-2 99; 2.1–5.6× on V100/RX6900; 100% greedy parity. Different engines/quants/workloads — context only, not our engine result. |
| https://github.com/danexpo/chinook (README) | Chinook — High-Speed Speculative LLM Engine for V100 | accessed 2026-12-24 (v0.16.1 badge) | Drop-in llama-server, GGUF auto-dispatch Qwen4; 2×V100: 337.5 mean / 380.6 edit / 524.3 agg; up to 5.6× stock llama.cpp; 1M ctx positions/slot. |
| https://github.com/chris83-dev/lapilli-v100 (README) | Lapilli — Basalt on NVIDIA V100 | accessed 2026-12-24 | Qwen4-35B 45.4 GB on 1×V100: **147 t/s conversation with drafter**, 186 structured; prefill 5,165 t/s @4K; Inkling 137, Qwen3.8-27 93; images/video. Marketing claim context. |
| https://x.com/rS_alonewolf/status/2126279796103803250 | rS_ローカルLLM×投資 — Lapilli V100 | 2026-11-27 | Inkling 2 Mini 121 t/s (1 card), Qwen3.8-27B 86, Hy4-flash 72 (2 cards); DSpark/DFlash2 mention. |
| https://x.com/servasyy_ai/status/2134107345903071408 | huangserva — Qwen4-35B 2,208 tok/s | 2026-12-18/19 | Peak 2,208.5 t/s two V100s; prose still ~141 t/s; code-edit copy effect — same workload/engine caveat. |
| https://x.com/StartupHakk/status/2131886825556074877 | StartupHakk — Qwen4-35B on 8 GB VRAM | 2026-12-12 | Dual NVIDIA V100 272 tok/s; 3,000 tests / 6 machines; RTX 3090 Ti 327, 3070 90, mini PC 20–30; "infrastructure you own". |
| https://x.com/barryxv6/status/2133909104632733704 | BCat — 1CatRT 2.0 rebuilt for Volta | 2026-12-18 | Qwen4 664 t/s on 4×V100; DeepSeek-V4.1 1,347.9 t/s on 16×V100; 512K context. Marketing context. |
| https://github.com/chris83-dev/lapilli-v100 and https://x.com/VRAMCalculator/status/2129946847791776108 | VRAMCalculator — Qwen4-35B on old GPUs | 2026-12-07 | V100 32GB 128.2 t/s claim; conflicting number landscape across engines/quants. |
| https://api-docs.deepseek.com/quick_start/pricing | Models & Pricing | DeepSeek API Docs | fetched 2026-12-27 (webfetch + curl saved `references/deepseek-pricing-2026-12-27.html`) | `deepseek-flash` served by **DeepSeek-V4.1-Flash-1214** (same checkpoint → model gap 0); 1M context; 384K max output; vision yes; off-peak cache hit $0.003 / miss $0.15 / output $0.60; peak $0.006/$0.30/$1.20; concurrency 2500. No tok/s published. |
| https://api-docs.deepseek.com/quick_start/rate_limit | Rate Limit & Isolation | DeepSeek API Docs | fetched 2026-12-27 (`references/deepseek-rate-limit-2026-12-27.html`) | Account concurrency limits: deepseek-flash 2500, deepseek-v4-pro 500; over limit HTTP 429; keep-alive up to 10 min before inference starts. |
| https://digintoai.com/en/models/deepseek-v4-1-flash | DeepSeek V4.1 Flash 1214 API pricing, model ID and weights | checked 2026-12-14 | Cross-check: same rates ($0.15/$0.60 off-peak; $0.003 cached; $0.30/$1.20 peak; $0.006 cached); peak hours weekdays 01:00–04:00 & 06:00–10:00 UTC. |
| https://aiagentswatch.com/posts/deepseek-v4-1-flash-pricing | DeepSeek V4.1 Flash Pricing (December 2026) | published 2026-12-26, checked 2026-12-27 | Cross-check: official direct rates and 2,500 concurrency; 1214 pricing unchanged across update; route/resale price conflict noted. |
| https://www.mercatus-ai.com/blog/deepseek-v4-1-flash-1214-pricing | DeepSeek V4.1 Flash 1214 Pricing: $0.15 Input, 34 Sellers | 2026-12-17 | Cross-check official rates; resale hosts differ. |
| live `.69` read-only capture `live/capture-2026-12-27.json` (2026-12-27 19:42 EST) | Project Maya v1.2.43, dsv4-1214 loaded | captured 2026-12-27 | Health v1.2.43, model dsv4-1214, 1,048,576 ctx, mcp_tools true; `/props total_slots 3`; config md5 `03b4988f63d73c08ee92272df81ce5f5`; GPU map 3×32GB + 5×16GB; service `maya-ds4.service` ExecStart includes `--mcp-config`; logs, meter, DSpark fields. |
| local docs `.69:~/project-maya/docs/FLAGS.md` line 56/298/342; `docs/QWEN4.md` 142/268–276; `docs/SETTINGS.md` 1114; `src/ds4/ds4_main.cpp` `o.lookup = suffix_draft > 0` vs `o.dspark` | Project Maya v1.2.43 docs/source | read 2026-12-27 | DeepSeek: `--dspark on\|off\|none`; DSpark drafter is DSpark-specific; `--dspark off` disables DSpark while prompt lookup (`--suffix-draft`, default 3) stays on — our A/B isolates DSpark, lookup remains in both arms. Qwen4: `--drafting off` disables MTP; `on\|mtp` enables MTP; with `--parallel >1`, `auto` leaves drafting off unless explicit — documented but **Qwen4 not benchmarked** (owner declined pack-switch arm). |
| `06-benchmarks/video-04/RESULTS.md` + PROJECT-STATE changelog 32 (ep-4 power basis) | ep-4 measured power | 2026-12-03 | 667 W bench GPU wall power; ~300–323 W idle across 8 GPUs; stated $0.15/kWh; GPUs-only; calculations not invoices; rig shared. Basis only, not re-measured. |
| live `capture-2026-12-27.json` + `token-savings-snapshot-2026-12-27.json` (D1/D3 fresh) | meter/log audit | captured 2026-12-27 19:42 EST; re-pull after owner window | Current token bands/daily rows, server-log decode/cache/cold-start, engine-log DSpark vs all drafts exact fields, max prompt/reuse/queue. No VIDEO 10 numbers reused. |

## Key claims and how we treat them

1. **X's −18% case is a spill-VRAM boundary condition on 64 GB, not our rig.** We cite it as external evidence and
   explain the mechanism (verify phase re-reads spilled experts over PCIe/host RAM; 7.5 GB wasted on draft tower)
   but do NOT claim reproduction. Our 176 GiB rig fits the pack (logs show expert cache ~99.5–100%); our A/B
   measures the fits-VRAM case. No constrained-VRAM probe (owner declined).
2. **Marketing claims are not apples-to-apples.** Chinook/Lapilli/1CatRT numbers come from different engines,
   quants, workloads (prose vs structured/code), single-stream vs aggregate, and some combine symbolic/refactor
   tricks. We report our Maya v1.2.43 + DeepSeek-V4.1-Flash-1214 result on owned hardware; we do not call other
   engines' claims fake.
3. **DSpark ON vs OFF isolates DSpark, not all speculation.** Prompt lookup remains default-on in both arms;
   report DSpark kept/drawn and lookup kept/drawn separately with exact engine-log fields. Qwen4 MTP was not tested.
4. **Gap:** same checkpoint `deepseek-flash` = DeepSeek-V4.1-Flash-1214 → model gap 0. Paid API throughput is
   not published → UNVERIFIED. DSpark changes local speed/power-per-token, not model quality. Compute fresh token
   band vs electricity; state whether gap moved (same checkpoint; local power-vs-API bracket; no new model gap).

## Conflicts / caveats recorded

- X's A/B article is dated 2026-11-02 and was captured during live X research on 2026-12-24; this session did
  not re-fetch X (login-gated). The numbers are attributed to servasyy_ai's article, not presented as our data.
- Third-party marketplace prices for the same family differ from DeepSeek direct (OpenRouter/Aerless etc.);
  Gap uses official direct list rates.
- Current server log is `maya-dsv4-1214-systemd.log`; old `/home/owner/dsv4-1214-server.log` is stale
  (Dec 26) and captured separately, marked stale.
- D1 includes OpenCode session traffic on the shared rig; real-use medians are production-log aggregates, not a
  controlled bench. The owner window stops Maya, so the agent/session goes dark and CPU load settles.
