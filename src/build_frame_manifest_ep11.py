#!/usr/bin/env python3
"""Build Qwen frame-sheet manifest from measured ep11 timeline + yt-dossier frame timestamps."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
LIVE = PACK / "live"
QC = PACK / "qc"
FINAL = HERE.parents[2] / "05-exports" / "video-11-draft-v1.mp4"

DESC = {
    "title-open": "Title/open card: locked question 'Does Speculative Decoding Really Speed Up Tesla V100? I Tested Both Ways' + ON/OFF split; no title baked into render.",
    "claim-map": "Claim map: speculative draft -> verify loop, accepted-guess condition, 2x V100 spill boundary preview, DSpark ON vs OFF test claim.",
    "x-spill-case": "X spill case card: servasyy_ai 2026-11-02 controlled A/B, 2x V100-32GB 64 GB, 2-bit pack, decode 20.7 -> 17.0 (-18%), prefill -12%, 7.5 GB draft tower, external/not reproduced label.",
    "claims-vs-boundary": "Marketing vs boundary card: Chinook/Lapilli Qwen claims vs Maya DeepSeek test; 176 GB fits-VRAM rig vs X spill boundary; sources/dates.",
    "rig-sheet": "Rig sheet: 8 V100s (3x32 + 5x16 = 176 GiB), 56 CPU threads, 503 GiB RAM, Maya v1.2.43, dsv4-1214, 3 slots, 1M ctx, config md5.",
    "method-ab": "Method A/B card: official bench structured topics + cold prefills, HTTP probes ordinary/code/64K/256K, only --dspark on->off delta, prompt lookup on both arms, quiet check.",
    "ab-table-core": "Raw A/B core table: ON/OFF decode structured 78.0/39.1, ordinary 46.9/39.1, code 74.6/39.9; prefill 2K 669/669, 8K 1299/1298; deltas.",
    "ab-table-context": "Long-context table: 64K/256K cold prefill + decode, cached repeat tokens/read ms, repeat decode, checksums/quiet pass.",
    "ab-acceptance-vram": "Acceptance + VRAM: DSpark ON 543/693 = 78.35%, OFF 0/0 DSpark and lookup 17/50 = 34%; VRAM used 170,486 vs 170,440 MiB, 46/110 MiB deltas, 2.54 GB drafter both arms.",
    "decode-delta": "Decode delta bars: +99.5 structured, +87.0 code, +20.0 ordinary, +41.9/+37.6 long-context; prefill flat.",
    "draft-counts": "Draft acceptance counts: official 78.35/78.4, code 80.7, long context 81.6, ordinary 61.9; exact DSpark/all-draft fields.",
    "verdict-conditional": "Conditional verdict card: fits-VRAM yes; spill boundary external; not free win; prefill flat; drafter loads with off.",
    "meter-daily": "Fresh token meter card: 2,873 req, 755,650,036 prompt, 95.66% cached, 3,294,665 output, 10.97 days / 263.3 h, daily rows incl Dec27 509 req / 96.62%.",
    "server-log": "Current server log card: 362 completed generations, decode median 61.4, p10 31.0/p90 81.1, cache median 100/min 99.6, cold start 266 s, 3 slots, max prompt 444,904, real done line.",
    "engine-dspark": "Engine summaries card: segments 20-23, 344 summaries, 97.39% reuse, DSpark 312,670/421,789 74.13%, all 342,687/457,957 74.83%, lookup 30,017/36,168 82.99%, verbatim request line.",
    "boundary-fits-spills": "Boundary card: X 64 GB spill -18% vs our 176 GiB fits decode +20..99.5% / prefill flat; free VRAM short 7,772 vs 7,818, long 6,742 vs 6,852 (~110 MiB); no spill probe label.",
    "limits-map": "Limits map: 3 slots, 1M ctx, DS4 engram RAM pin 16 threads, DSpark drafter loaded with off not none; Qwen4 FITQ MTP config exists but not tested / UNVERIFIED.",
    "caveats-method": "Method caveats: official bench vs HTTP probes, prompt lookup on both arms, one load per arm, three answers/class, greedy parity is not quality eval.",
    "caveats-limits": "Limits caveats: shared rig / OpenCode traffic, paid API tok/s unpublished, power estimates not invoices, DSpark-only arm.",
    "gap-pricing": "the Gap pricing card: official DeepSeek pricing 2026-12-27, same 1214 checkpoint, off-peak $0.003/$0.15/$0.60, peak 2x, concurrency 2,500, no tok/s published.",
    "gap-receipt": "the Gap receipt card: API $9.06 off-peak/$18.12 peak vs power $11.85 idle300/$13.92 live352.46W/$26.34 bench667 for 263.3 h; GPUs-only, not invoice.",
    "gap-endcard": "the Gap end card: model gap 0, gap did not move, DSpark speed lever, verdict + sign-off + end card.",
}


def main() -> None:
    tl = json.loads((LIVE / "timeline-ep11.json").read_text(encoding="utf-8"))
    dur = float(
        json.loads(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "json",
                    str(FINAL),
                ]
            )
        )["format"]["duration"]
    )
    segs = tl["card_segments"]

    def card_at(t: float) -> dict | None:
        for s in segs:
            if s["t0"] <= t < s["t1"]:
                return s
        return segs[-1] if t >= segs[-1]["t0"] else None

    frames = []
    for i in range(1, 17):
        t = int((i - 0.5) * dur / 16)
        seg = card_at(t)
        frames.append(
            {
                "index": i,
                "t": t,
                "card": seg["card"] if seg else None,
                "desc": DESC.get(seg["card"], "") if seg else "",
            }
        )
    items = []
    for si in range(4):
        tiles = frames[si * 4 : (si + 1) * 4]
        mapping = "; ".join(
            f"{['top-left', 'top-right', 'bottom-left', 'bottom-right'][j]} frame {f['index']} @ {f['t'] // 60:02d}:{f['t'] % 60:02d} -> expected card '{f['card']}': {f['desc']}"
            for j, f in enumerate(tiles)
        )
        items.append(
            {
                "name": f"frame-sheet-{si + 1}",
                "image": f"/home/owner/ep11-qc/render-sheets/sheet-{si + 1}.png",
                "prompt": (
                    "You are an independent vision reviewer for 4-frame sheets extracted from the FINAL 1920x1080@30 render "
                    "of VIDEO 11 draft v1 (Does Speculative Decoding Really Speed Up Tesla V100? I Tested Both Ways, ~13:42). "
                    "Each 1920x1080 sheet has FOUR 960x540 frames from the 1920x1080 render (top-left, top-right, bottom-left, bottom-right). "
                    f"Tile map for this sheet: {mapping}. "
                    "Return VERDICT: PASS or VERDICT: FAIL on the first line, then one line for this sheet PASS/FAIL with defects by tile. "
                    "Check ONLY what is visible: every tile shows its expected fresh 1920x1080 ep11 card (not blank/wrong/old VIDEO 9 or 10 assets, not AI terminal screens); "
                    "text legible at half-size with no tofu/clipping/collisions; key numbers/spellings read correctly where legible; "
                    "no artifacts/stretching/old reused cards. Be concise, <=85 words. Do not invent defects."
                ),
            }
        )
    man = {
        "model": "qwen3-vl-8b-instruct",
        "max_tokens": 800,
        "items": items,
        "frames": frames,
    }
    out = QC / "qwen_frames_manifest_ep11.json"
    out.write_text(json.dumps(man, indent=2, ensure_ascii=False), encoding="utf-8")
    print("frames:")
    for f in frames:
        print(f"  {f['index']:2d} {f['t'] // 60:02d}:{f['t'] % 60:02d} -> {f['card']}")
    print("wrote", out)


if __name__ == "__main__":
    main()
