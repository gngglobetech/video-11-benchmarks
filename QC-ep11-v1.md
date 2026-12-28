# VIDEO 11 draft v1 — STEP-8 QC HARD GATE (fresh, 2026-12-28)

**STATUS: STEP-8 QC HARD GATE PASSED — AT OWNER REVIEW GATE. NO upload, social kit, repo, or publish folder; VIDEO 8/9/10 untouched.**

**Final render:** `05-exports/video-11-draft-v1.mp4` — **821.774 s (13:42)**, **1920×1080@30**, H.264 `yuv420p`, AAC 48 kHz stereo (~191 kb/s), **62,588,701 B**, **24,653 video frames**; format bitrate ~609 kb/s. **SRT:** `05-exports/video-11-draft-v1.srt` — **273 cues, 100.0% coverage (821.774 s), 0 gaps, 0 overlaps, max 2 lines/cue**.
**Timeline:** measured Kokoro chunk durations (ffprobe) + natural 0.25 s paragraph gaps + 0.40 s chapter breaths + 1.0 s closing hold; **22 cards one per paragraph**; **max narration silence 1.0 s**; chapters contiguous; no fixed slot grid. **1,892 narration words; overall 139.4 wpm speech-only; per-chapter 136.2–146.8 wpm; TTS speed 1.15× max (all chapters within owner limit 1.0–1.15; never >1.15)**. Runtime **13:42**; setup/reproduce beat **31.99 s** (≤45 s).
**yt-dossier render id:** 11-character `ep11v1loc_0` staged at `.69:/srv/workspace/youtube/ep11v1loc_0/` with `video.mp4` (sha256 `d578b19d…`), exact PCM extract `audio.wav` (sha256 `6390b1a3…`, 16 kHz mono pcm_s16le, 821.774 s), and minimal `video.info.json` (sha256 `4d47a34f…`).

## 1. Fresh cards — 1920×1080, 22/22 Qwen v2 PASS + audit 0 overflow / 0 overlap

- 22 fresh ep11 card PNGs, all verified **1920×1080**; `work/cards-audit.json`: **697 registered text boxes, overflow 0, overlap 0** (`live/cards-audit-print-ep11-v2.txt`).
- Qwen3-VL-8B `.37:8082` reviewed all 22 individually at full 1920×1080; `qc/qwen_cards_review_run_ep11_v2.txt`: **22/22 VERDICT: PASS**; per-card JSONs copied to `qc/qwen_ep11_card_v2_*.json` (22) plus v1 `qc/qwen_ep11_card_*.json` (22).
- Inline inspection (100% and 50%) after v1 review caught layout/glyph/wrap defects that Qwen v1 had missed (dense config/log/text panels and footers); cards were corrected, rebuilt, and re-QC'd under v2. All previously flagged cards were inline-inspected clean.
- Verbatim v2 verdicts (selected):
  - `server-log`: `VERDICT: PASS` — “All text is legible at 100% and readable when scaled. Metrics match expected values: median 61.4, p10 31.0, p90 81.1, cache 100.0%, cold 266s. Facts panel shows 362 parsed, 3 conversations, no current waits. Verbatim line matches. Bottom line max prompt 444,904 req 1. No clipping, overflow, collisions, or artifacts. Text fully contained within panels.”
  - `rig-sheet`: `VERDICT: PASS` — “All text legible at 100% and readable when scaled. Spelling correct. No clipping, overflow, or overlapping. Config md5 matches. Service details accurate. Footer not covered. No artifacts or garbled text.”
  - `engine-dspark`: `VERDICT: PASS` — “All text legible at 100% and scalable, no clipping, spelling correct, no overlaps or artifacts. Footer visible, data fields intact, metrics clear and properly formatted.”
  - `boundary-fits-spills`: `VERDICT: PASS` — “All text legible, correctly spelled, no clipping, collisions, or artifacts. Layout clear, footer visible, no garbled pseudo-text. Data contrasts accurately presented. No invented defects.”
  - `gap-endcard`: `VERDICT: PASS` — “All text is legible at 100% and readable when scaled. No clipping, overflow, collisions, or duplicate overlapping text. Text is inside panels/canvas. Footer not covered. No garbled pseudo-text or artifacts.”
- Terminal/log cards are typeset from actual captured log lines (verbatim; visual wrap only); no AI-generated terminal screens. `server-log` card carries `1509 tokens in 376 s (60.6 tok/s)` from the live done line; `rig-sheet` carries `mcp-servers.json` (hyphen) per live ExecStart.

## 2. Fresh thumbnails — 3 concepts 1280×720, Qwen raw + final all PASS, working pick Concept A staged

- Fresh MOSS-Image scenes on `.37` (seeds 2026122701–03; prompt IDs `5b6562da-1100-4cd7-a770-486ae28acf4a`, `24f56ecc-a709-4cf8-9485-934100aeb92c`, `6025837b-a4dc-4a68-a753-77e0a0d9776e`; `node_errors {}`; success/completed; 103.3/101.3/101.3 s); prompts request abstract scenes with no text/logos/letters.
- Qwen raw uncropped scenes: **3/3 VERDICT: PASS** (no text/logos; suitable crops).
- Qwen final concepts: **3/3 VERDICT: PASS** — quotes in `04-thumbnails/ep11/THUMBNAILS.md`: A “Text ‘TESLA V100’ and ‘DSPARK ON/OFF’ are legible, correctly spelled ... no clipping, overflow, or collisions ... artifact-free”; B “Text ‘DSPARK’ is legible ... ‘FASTER OR TRAP?’ bold, fully visible, unclipped”; C “‘SPECULATIVE’ and ‘SPEED OR SPILL?’ legible ... no pseudo-text, watermarks, or artifacts.”
- Staged working pick **Concept A** as `FINAL-thumbnail-ep11.png` (1280×720) and preview (640×360), sha256 `0f61bc7f03ab…` identical to `ep11-concept-A-1280x720.png`; owner may pick A/B/C at gate. Not reused from VIDEO 9/10.

## 3. Whisper round-trip, respell fixes, and final render transcript

**Pre-validation/respelling work:** initial chapter Whisper pass caught comprehension-affecting ASR issues; fixed before final synthesis:
- `DSpark/--dspark` → **Dee Spark** (samples heard dspark; earlier hyphen respell heard DSPARC); `DeepSeek` → Deep-Seak; `prefill` → **pre-fill** (plain heard “profil”); `cache/cached` → caysh/cayshd; `A/B` → **A versus B** (slash heard garble); `fits-VRAM` → **fits V R A M** (heard Fitz/Fitzveram); `mebibytes` → **M I B** (heard megabytes); `servasyy_ai` → Servasyy, A I (ASR phonetic servicing/servicy AI); `Qwen/Qwen4` → Kwen/Kwen, four; `temp-config` → **temporary config**; `stdio` → **standard I/O**; `three thousandths of a dollar` → **three tenths of a cent**; `cache-miss input` → **uncached input**; `four and a half minutes` → **just over four minutes**.
- Script narration rewritten/trimmed for natural pace and clarity (number-dense clauses reduced; cards carry exact fields). Final **1,892 readable words**, 22 paragraphs.
- Speed samples: Kokoro `am_michael` baseline ch1p1 1.0 = 141.7 wpm, 1.05 = 147.2, 1.08 = 149.4. Final synthesis at **1.15×** all chapters measured **136.2–146.8 wpm**; no sped chapter to fit a fixed slot.
- Whisper endpoint `.69:9834` `Systran/faster-whisper-medium`; chapter transcripts saved in `live/chapter-whisper-ep11/<key>.json` (9 files, 267 segments, 817.574 s summed chapter WAV span incl. within-gaps).

**Final chapter round-trip check:** `live/whisper-diff-chapters-ep11.txt` — script exit **0**, `expected tokens: 148; missing: 0`, `missing: (none)`.
**Final render PCM check:** exact PCM audio extracted from final MP4 (`ffmpeg -i final -vn -ac 1 -ar 16000 -c:a pcm_s16le`, exit 0); `audio.wav` staged on `.69`; `yt-dossier transcribe ep11v1loc_0` (exit **0**, log `yt-transcribe-ep11v1loc_0.log`: `no subs found; whisper (Systran/faster-whisper-medium) on audio.wav...`) → `live/render-transcript-ep11.json` (**273 segments, 821.7744 s**). `check_whisper_roundtrip_ep11.py` exit **0**:
`transcript: render-transcript-ep11.json; segments=273; seconds=821.7744375; span 0.00s .. 820.74s`
`expected tokens: 148; missing: 0` · `missing: (none)`
Cosmetic ASR homophones/phonetic spellings recorded (audio verified in samples/chapters; not script errors): DeepSeq/deep seek, DSPARC, Quinn/QUEN, servicing/servicy AI for servasyy_ai, case hits for cache hits (one verdict occurrence; cache term correctly heard elsewhere), pros for prose, marketing peek for peak, DOT69 for `.69`, fit's/Fitz for fits V R A M, VRM for spelled-out V R A M/DSPARC typo, system D for systemd, Lepilai for Lapilli, field's for fields.

**Chapter/card start alignment (measured placements vs Whisper):** `live/whisper-chapter-starts-ep11.json`.
| Chapter | Measured start | Rounded | Chapter-local Whisper first start | Full-transcript first segment | Delta |
|---|---|---|---|---|---|
| coldopen | 0.000 | 0:00 | 0.00 | 0.00 | 0.00 |
| controversy | 65.648 | 1:06 | 0.00 | 65.64 | −0.01 |
| method | 158.382 | 2:38 | 0.00 | 158.46 | +0.08 |
| ab | 234.656 | 3:55 | 0.00 | 234.70 | +0.04 |
| verdict | 342.969 | 5:43 | 0.00 | 343.60 | +0.63* |
| traffic | 447.082 | 7:27 | 0.00 | 447.12 | +0.04 |
| boundary | 558.848 | 9:19 | 0.00 | 558.88 | +0.03 |
| caveats | 642.229 | 10:42 | 0.00 | 642.24 | +0.01 |
| gap | 702.955 | 11:43 | 0.00 | 703.02 | +0.07 |

\*Full-transcript Whisper segment timestamp is a coarse ASR boundary: previous `ab` segment “Full spreads and counts are on the cards.” spans 340.88–343.60 across the 0.40 s chapter breath; audio verdict chunk is placed at 342.969 and chapter-local Whisper starts 0.00, WAV speech onset ~0.05 s. Chapters/cards therefore stay on measured Kokoro placements (not shifted to the coarse 343.60 boundary); rounded stamps from measured starts: **0:00 / 1:06 / 2:38 / 3:55 / 5:43 / 7:27 / 9:19 / 10:42 / 11:43**, runtime **13:42**. All deltas ≤0.08 except the coarse verdict boundary.

## 4. SRT coverage audit (exit 0)

`qc/srt-audit-ep11.json`: Whisper segments 273; cues **273**; video_duration 821.774 s; transcript_duration 821.774 s; srt_end 821.774 s; coverage_s 821.774 s; **coverage_pct 100.0%; gaps 0; overlaps 0; max_lines_per_cue 2**. Built fresh via `src/srt-builder-ep11.py` from final render transcript.

## 5. yt-dossier frames / captions / dossier + Qwen frame-sheet review

- `yt-dossier frames ep11v1loc_0 16` → exit **0**, **16 frames** `f_001..f_016.jpg` at 896×504.
- Frame sheet mapping (manifest `qc/qwen_frames_manifest_ep11.json`):
  `00:25 title-open · 01:17 x-spill-case · 02:08 claims-vs-boundary · 02:59 rig-sheet · 03:51 method-ab · 04:42 ab-table-context · 05:33 ab-acceptance-vram · 06:25 draft-counts · 07:16 verdict-conditional · 08:07 server-log · 08:59 engine-dspark · 09:50 boundary-fits-spills · 10:42 limits-map · 11:33 caveats-limits · 12:24 gap-receipt · 13:16 gap-endcard`.
- `yt-dossier captions ep11v1loc_0` → exit **0**, 16 captions copied to `live/render-captions-ep11.md`; **16/16 captions match the expected timeline cards at the sampled timestamps**, with on-screen facts matching cards (including the full X spill card, rig config, method, long-context table, acceptance/VRAM, verdict, server-log, engine summaries, boundary, limits, caveats-limits, Gap receipt, end card).
- Caption OCR slips documented (Maya vision caption OCR, not card defects): `1599 tokens` vs actual card/live log **1509 tokens**; `mcp_servers.json` vs actual card/ExecStart **mcp-servers.json**; `DS4_TP_GPUFF_UNEVEN` vs card **GGUF**; other minor OCR spelling slips. Actual cards Qwen v2 PASS and inline-clean; Qwen frame sheets PASS on pixels.
- `yt-dossier dossier ep11v1loc_0` → exit **0** (`dossier: model=glm-5.3-flash -> ...`); copied to `live/render-dossier-ep11.md`. **Cold-read verdict: PASS** — reconstructs the story correctly from transcript + frame captions: fits-VRAM DSpark speedup (+20%..+99.5% decode, prefill flat), X 64 GB −18% spill external/not reproduced, lookup stays on both arms, 362 completed generations / 61.4 median / 100% cache, DSpark 74.13% / lookup 82.99% / reuse 97.39%, 3 slots vs 2,500 API concurrency, Gap receipt API $9.06/$18.12 vs power $11.85/$13.92/$26.34, model gap 0, Qwen4 MTP UNVERIFIED, review-gate stop. Header says “No chapters provided” because `video.info.json` carries no chapter metadata (harmless); caption OCR slips (1509→1599, mcp-servers underscore) propagate cosmetically into dossier; label `glm-5.3-flash` is request label only (loaded pack dsv4-1214 answers per skill).
- Fresh 1080p frame sheets composed on `.37` from the 16 frames transferred `.69→.37` (no Windows disk bounce): 4 sheets `1920×1080`, 2×2 tiles of 960×540; `/home/owner/ep11-qc/render-sheets/sheet-{1..4}.png`; Qwen3-VL-8B verdicts (`qc/qwen_frames_ep11/qwen_ep11_frames_frame-sheet-*.json`): **4/4 VERDICT: PASS**:
  - sheet-1: `VERDICT: PASS` — “All four tiles show expected fresh ep11 cards. Text legible, key numbers/spellings correct. No artifacts, stretching, or reused cards. No tofu/clipping. Matches expected content and timing.”
  - sheet-2: `VERDICT: PASS` — “Sheet PASS: All four tiles show expected fresh ep11 cards. Text legible at half-size. ... Acceptance, VRAM, draft counts, and table context match expected specs.”
  - sheet-3: `VERDICT: PASS. All four tiles show expected fresh ep11 cards with legible text, correct numbers, no tofu/clipping, no artifacts, no reused cards. Top-left: “YES — WHEN IT FITS” correct. ... No defects visible.`
  - sheet-4: `VERDICT: PASS` — “All four tiles show expected fresh ep11 cards with legible text, correct key numbers/spellings, no tofu/clipping, no artifacts or reused cards. No visible defects. Text fully readable at half-size.”

## 6. Audio + packaging QC (`live/audio-levels-ep11.txt`, `live/package-qc-ep11.json`, exit 0)

- Final ffprobe: H.264 1920×1080 `yuv420p` **30 fps**, **frames 24,653 = timeline total_frames**; AAC **48,000 Hz, 2 channels**, ~191 kb/s; duration **821.774 s**, size **62,588,701 B**.
- Per-chapter VO WAV `volumedetect`: coldopen -27.5/-5.4 dB (mean/max); controversy -27.6/-3.4; method -27.6/-5.4; ab -27.5/-4.8; verdict -27.6/-4.2; traffic -27.5/-4.5; boundary -27.8/-5.6; caveats -27.6/-6.0; gap -27.6/-3.8. Chapter mean range **-27.8..-27.5 dB (delta 0.3 dB)**. Final render audio mean **-30.6 dB / max -6.3 dB**; **no clipping**.
- All **19 package checks true**: video 1920×1080, 30 fps, H.264, AAC, 48 kHz, stereo, frames match, duration within 0.15 s of timeline, no silent gap >3 s, SRT coverage 100% / 0 gaps / 0 overlaps, 22 fresh cards exist, chapter starts contiguous, per-chapter WPM 135–155, TTS speed 1.0–1.15, 22 paragraphs, 22 manifest chunks, 9 chapter levels present, no clipping, chapter means uniform within 3 dB.
- Timeline/motion: 22 segments, each motion zoompan/pan (zoom_in/zoom_out/pan_lr/pan_rl; no near-static plates); 22 fresh cards, one per paragraph; segment frame sum 24,653.

## 7. Exit codes / verification commands

| Check | Command | Exit | Result |
|---|---|---|---|
| Kokoro batch (final resynth) | `uv run --python 3.12 python 03-audio/synth-ep11.py --resynth ...` | 0 | 22 chunks, 1,892 words, chapters 136.2–146.8 wpm, overall 139.4, 1.15× max |
| timeline/master | `uv run --python 3.12 python 04-broll/ep11/work/build_timeline_ep11.py` | 0 | 9 chapters, 22 cards, 821.7744 s, max silence 1.0 s |
| render | `uv run --python 3.12 python 04-broll/ep11/work/build_video_ep11.py` | 0 | 821.774 s, 24,653 frames, 62,588,701 B |
| PCM extract | `ffmpeg ... render-audio-ep11.wav` | 0 | 16 kHz mono pcm_s16le, 821.774 s |
| stage/scp sha256 | `scp` → `.69:/srv/workspace/youtube/ep11v1loc_0/` | 0 | video/audio/info hashes matched local (`d578…`, `6390…`, `4d47…`) |
| yt transcribe | `ssh .69 '~/.local/bin/yt-dossier transcribe ep11v1loc_0'` | 0 | 273 segments on exact PCM `audio.wav` |
| round-trip final | `uv run --python 3.12 python .../src/check_whisper_roundtrip_ep11.py` | 0 | expected 148, missing 0 |
| round-trip chapters | `... check_whisper_roundtrip_ep11.py --chapters` | 0 | 267 segments, missing 0 |
| SRT build | `uv run --python 3.12 python .../src/srt-builder-ep11.py` | 0 | 273 cues, 100.0% coverage, 0 gaps/0 overlaps |
| yt frames | `ssh .69 '~/.local/bin/yt-dossier frames ep11v1loc_0 16'` | 0 | 16 frames 896×504 |
| yt captions | `ssh .69 '~/.local/bin/yt-dossier captions ep11v1loc_0'` | 0 | 16 captions, 16/16 card alignment; OCR slips documented |
| yt dossier | `ssh .69 '~/.local/bin/yt-dossier dossier ep11v1loc_0'` | 0 | cold-read PASS; caption OCR slips documented |
| frame sheets compose (.37) | `python3 /tmp/compose_frame_sheets-on37-ep11.py` | 0 | 4 sheets 1920×1080 |
| Qwen frame sheets (.37) | `python3 /tmp/qwen-review-ep11.py /tmp/qwen_frames_manifest_ep11.json qwen_ep11_frames` | 0 | 4/4 PASS |
| cards build / audit (recorded) | `build_cards_ep11.py` + audit v2 | 0 | 22 cards, 697 boxes, 0 overflow, 0 overlap |
| Qwen cards v2 (recorded) | `qwen-review-ep11.py` on `.37` | 0 | 22/22 PASS |
| package QC | `uv run --python 3.12 python .../src/packaging_qc_ep11.py` | 0 | all 19 checks true |
| ruff all scripts | `uvx ruff check ...` | 0 | all checks passed |
| verify.sh | `bash 06-benchmarks/video-11-speculative-decoding/verify.sh` | **0** | **38 tests OK**, ruff/bash_n/py_compile/Whisper/SRT/package QC exit 0, `VERIFY_OK` (`live/verify-ep11.log`) |

## 8. Residual limits / gate

- Qwen4 MTP ON/OFF **UNVERIFIED** (owner declined pack switch); constrained-VRAM spill probe **not run** (X −18% external only); paid API tok/s **UNVERIFIED**.
- Owner windows had script incidents fixed honestly (`RESULTS.md`): first window restore hook path crash after guard restored service, short article corpus for 64K/256K (fixed repeats), depth ON window OFF port-8090 release race (final OFF retry verify PASS). Live post-window capture: config md5 unchanged, service active, 3 slots, MCP true.
- Full-transcript Whisper coarse boundary at verdict (delta +0.63 s); chapter-local starts 0.0 s; measured placements used for chapters/cards.
- Caption OCR slips (1509→1599, mcp-servers→mcp_servers, GGUF→GPUFF) documented; actual cards Qwen v2 PASS + inline-clean; no re-render needed.
- Dossier/caption label `glm-5.3-flash` is request label only; loaded dsv4-1214 answers; dossier “No chapters provided” harmless metadata omission.
- **At owner review gate — STOP. No upload/social kit/public repo/publish folder. Owner picks thumbnail A/B/C and approves next step.**
