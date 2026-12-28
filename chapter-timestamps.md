# Chapter timestamps — VIDEO 11 draft v1

**Title (LOCKED by owner 2026-12-27):** “Does Speculative Decoding Really Speed Up Tesla V100? I Tested Both Ways” (72 chars; not baked into render)
**Episode:** speculative decoding on Tesla V100 — DeepSeek-V4.1-Flash-1214 DSpark ON vs OFF.

Runtime: **13:42** (821.77 s) · 1920×1080 · 30 fps · H.264/AAC 48 kHz stereo
Measured Kokoro `am_michael` VO: **1,892 narration words**, overall **139.4 wpm speech-only**; per-chapter **136.2–146.8 wpm**; TTS speed **1.15× max** (no fixed slot grid; no chapter sped up above 1.15).

| Start | Chapter | Measured chapter span | WPM | TTS speed | Cards |
|---|---|---|---|---|---|
| 0:00 | Cold open — the claim | 0:00–1:06 (65.65 s) | 146.8 | 1.15× | 2 (`title-open`, `claim-map`) |
| 1:06 | The controversy | 1:06–2:38 (92.73 s) | 136.2 | 1.15× | 2 (`x-spill-case`, `claims-vs-boundary`) |
| 2:38 | Rig, version & method | 2:38–3:55 (76.27 s) | 136.5 | 1.15× | 2 (`rig-sheet`, `method-ab`) |
| 3:55 | Raw A/B table — what changed | 3:55–5:43 (108.31 s) | 139.6 | 1.15× | 3 (`ab-table-core`, `ab-table-context`, `ab-acceptance-vram`) |
| 5:43 | Where it wins or loses — the verdict | 5:43–7:27 (104.11 s) | 143.0 | 1.15× | 3 (`decode-delta`, `draft-counts`, `verdict-conditional`) |
| 7:27 | Real-use traffic — fresh logs | 7:27–9:19 (111.77 s) | 139.1 | 1.15× | 3 (`meter-daily`, `server-log`, `engine-dspark`) |
| 9:19 | Boundary condition | 9:19–10:42 (83.38 s) | 136.3 | 1.15× | 2 (`boundary-fits-spills`, `limits-map`) |
| 10:42 | Caveats | 10:42–11:43 (60.73 s) | 136.8 | 1.15× | 2 (`caveats-method`, `caveats-limits`) |
| 11:43 | the Gap + verdict | 11:43–13:42 (118.82 s) | 140.1 | 1.15× | 3 (`gap-pricing`, `gap-receipt`, `gap-endcard`) |

YouTube description timestamps (draft, only after owner gate):
```
0:00 Cold open — the claim
1:06 The controversy
2:38 Rig, version and method
3:55 Raw A/B table — what changed
5:43 Where it wins or loses — the verdict
7:27 Real-use traffic — fresh logs
9:19 Boundary condition
10:42 Caveats
11:43 the Gap + verdict
```

Measurements: NO fixed slot grid; timeline = measured Kokoro chunk durations (ffprobe) + natural 0.25 s paragraph gaps + 0.40 s chapter breaths + 1.0 s closing hold. Chapters are contiguous; max narration silence = 1.0 s; 22 fresh cards one per paragraph. Whisper-measured chapter starts are recorded in `live/whisper-chapter-starts-ep11.json` and QC-ep11-v1.md.

Card mapping:
- Ch1 `title-open`, `claim-map`
- Ch2 `x-spill-case`, `claims-vs-boundary`
- Ch3 `rig-sheet`, `method-ab`
- Ch4 `ab-table-core`, `ab-table-context`, `ab-acceptance-vram`
- Ch5 `decode-delta`, `draft-counts`, `verdict-conditional`
- Ch6 `meter-daily`, `server-log`, `engine-dspark`
- Ch7 `boundary-fits-spills`, `limits-map`
- Ch8 `caveats-method`, `caveats-limits`
- Ch9 `gap-pricing`, `gap-receipt`, `gap-endcard`
