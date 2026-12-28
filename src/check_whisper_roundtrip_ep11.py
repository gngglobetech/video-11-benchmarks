#!/usr/bin/env python3
"""FRESH Whisper round-trip check for VIDEO 11 (chapter or final render transcript).

Normalizes transcript ASR spelling and checks that every load-bearing term/number from the fresh
narration survives ASR. Prints missing expectations; exits non-zero if any missing. Records known
cosmetic ASR homophones/phonetic spellings (DeepSeq, DSPARC, Quinn/QUEN, servicing for servasyy,
pros for prose, Ingram for engram, etc.). Usage:
  python check_whisper_roundtrip_ep11.py [transcript.json] [--out diff.txt] [--chapters]
With --chapters, concatenates live/chapter-whisper-ep11/<key>.json in chapter order.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIVE = HERE.parent / "live"
CHAPTERS = [
    "coldopen",
    "controversy",
    "method",
    "ab",
    "verdict",
    "traffic",
    "boundary",
    "caveats",
    "gap",
]

EXPECTED = [
    # engine/rig/model terms
    "tesla",
    "v100",
    "maya",
    "1.2.43",
    "1214",
    "dsv4 1214",
    "dspark",
    "deepseek",
    "176",
    "56",
    "503",
    "69 host",
    "million",
    "three slots",
    "mcp",
    "systemd",
    # cold-open / controversy / boundary facts
    "servasyy",
    "november 2nd",
    "two bit",
    "21",
    "17",
    "18%",
    "12%",
    "7.5",
    "three times",
    "pci express",
    "volta",
    "qwen",
    "381",
    "llama.cpp",
    "145",
    "d flash 2",
    "lapilli",
    "147",
    "100%",
    "32",
    "176 gigabytes",
    # method / probes / acceptance / VRAM
    "a versus b",
    "64k",
    "256k",
    "three answers",
    "greedy",
    "prompt lookup",
    "78",
    "39",
    "47",
    "64000",
    "256000",
    "60",
    "42",
    "61",
    "44",
    "36 milliseconds",
    "256 new tokens",
    "checksums",
    "78%",
    "17 of 50",
    "34%",
    "four minutes",
    "2.5 gigabytes",
    "mib",
    "fits vram",
    "prefill",
    "cache",
    "prose",
    # verdict / mechanism
    "38",
    "42",
    "20%",
    "two tokens",
    "62%",
    "80%",
    "almost 100%",
    "82%",
    "accepted",
    # fresh traffic / logs / engine summaries
    "3000",
    "three quarters",
    "billion",
    "95%",
    "3 million",
    "11 days",
    "362",
    "31",
    "81",
    "100%",
    "four minutes",
    "445000",
    "100000",
    "opencode",
    "20 through 23",
    "340",
    "97%",
    "dspark",
    "74%",
    "75%",
    "83%",
    "61 to 69",
    "fields",
    "drafts k of d",
    "lookup k of d",
    # boundary / limits / caveats
    "99%",
    "7.8",
    "6.7",
    "6.9",
    "110 mib",
    "ds4",
    "16 threads",
    "fitq",
    "mtp",
    "unverified",
    "hardware",
    "http",
    "temporary config server",
    "standard io bench",
    "aggregates",
    "hosted throughput",
    "gpu wall",
    "15 cents",
    "kilowatt hour",
    "invoices",
    # gap / pricing / receipt
    "zero",
    "three tenths of a cent",
    "cached input",
    "15 cents",
    "uncached input",
    "60 cents",
    "peak",
    "doubles",
    "2500",
    "9.06",
    "18.12",
    "263 hours",
    "11.85",
    "300 watts",
    "13.92",
    "352 watt",
    "26.34",
    "667 watt",
    "off peak",
    "open model",
]

TERMS = [
    "deepseek",
    "tesla",
    "maya",
    "dspark",
    "qwen",
    "cache",
    "prefill",
    "prose",
    "vram",
]


def norm(text: str) -> str:
    t = text.lower().replace("’", "'").replace("“", '"').replace("”", '"')
    t = t.replace(",", "")
    t = t.replace("—", " ").replace("–", "-").replace("-", " ").replace("/", " ")
    t = t.replace("$", "")
    t = re.sub(r"\bpercent\b", "%", t)
    replacements = [
        ("expert case hits", "expert cache hits"),
        ("case hits", "cache hits"),
        ("ordinary probes", "ordinary prose"),
        ("deep seqd spark", "deepseek dspark"),
        ("deepseqd spark", "deepseek dspark"),
        ("deep seq", "deepseek"),
        ("deepseek", "deepseek"),
        ("dsparc", "dspark"),
        ("de spark", "dspark"),
        ("d spark", "dspark"),
        ("dspark", "dspark"),
        ("quenpack", "qwen pack"),
        ("quen", "qwen"),
        ("quinn", "qwen"),
        ("q n", "qwen"),
        ("servicing", "servasyy"),
        ("servicy", "servasyy"),
        ("servasyy", "servasyy"),
        ("deepseq", "deepseek"),
        ("lapili", "lapilli"),
        ("lepilai", "lapilli"),
        ("system d unit", "systemd unit"),
        ("peek both", "peak both"),
        ("marketing peek", "marketing peak"),
        ("fitz vram", "fits vram"),
        ("fit's vram", "fits vram"),
        ("v r a m", "vram"),
        ("vrm", "vram"),
        ("dot69", "dot 69"),
        ("pros ", "prose "),
        ("ordinary pros", "ordinary prose"),
        ("pre fill", "prefill"),
        ("pre fills", "prefills"),
        ("field's", "fields"),
        ("open code", "opencode"),
        ("opencode", "opencode"),
        ("3 quarters", "three quarters"),
        ("3 tenths", "three tenths"),
        ("352 watt", "352 watt"),
        ("gpu wall", "gpu wall"),
        ("kilowatt hour", "kilowatt hour"),
        ("dsv4 12 14", "dsv4 1214"),
        ("d flash too", "d flash 2"),
        ("d flash two", "d flash 2"),
    ]
    for a, b in replacements:
        t = t.replace(a, b)
    t = re.sub(r"[^a-z0-9.% ]+", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def main() -> None:
    argv = sys.argv[1:]
    chapters_mode = "--chapters" in argv
    out = LIVE / "whisper-diff-ep11.txt"
    skip_idx = -1
    if "--out" in argv:
        oi = argv.index("--out")
        out = Path(argv[oi + 1])
        skip_idx = oi + 1
    args = [a for i, a in enumerate(argv) if not a.startswith("--") and i != skip_idx]
    if chapters_mode:
        segs = []
        for key in CHAPTERS:
            p = LIVE / "chapter-whisper-ep11" / f"{key}.json"
            if not p.exists():
                print("MISSING chapter transcript:", p)
                raise SystemExit(2)
            d = json.loads(p.read_text(encoding="utf-8"))
            segs.extend(d.get("segments", []))
        duration = round(
            sum(
                float(d.get("duration", 0.0))
                for d in [
                    json.loads(
                        (LIVE / "chapter-whisper-ep11" / f"{k}.json").read_text(
                            encoding="utf-8"
                        )
                    )
                    for k in CHAPTERS
                ]
            ),
            3,
        )
        transcript_path = "chapter-whisper-ep11/*.json"
    else:
        transcript = Path(args[0]) if args else LIVE / "render-transcript-ep11.json"
        if not transcript.exists():
            print("MISSING transcript:", transcript)
            raise SystemExit(2)
        data = json.loads(transcript.read_text(encoding="utf-8"))
        segs = data.get("segments", [])
        duration = data.get("duration")
        transcript_path = transcript.name
    raw_text = " ".join(s.get("text", "") for s in segs)
    text = norm(raw_text)
    raw_lower = raw_text.lower()
    missing = []
    for exp in EXPECTED + TERMS:
        e = norm(exp)
        if e not in text:
            missing.append(exp)
    homophones = []
    if "deepseq" in raw_lower or "deep seq" in raw_lower:
        homophones.append(
            "DeepSeq/deep seek (ASR homophone for DeepSeek; audio verified in samples/chapters)"
        )
    if "dsparc" in raw_lower:
        homophones.append(
            "DSPARC (ASR misspelling/typo for DSpark; DSpark sample audio verified)"
        )
    if any(x in raw_lower for x in ("quinn", "quen")):
        homophones.append(
            "Quinn/QUEN (ASR phonetic spelling for Qwen; audio says Kwen, samples verified)"
        )
    if "servicy" in raw_lower or "servicing" in raw_lower:
        homophones.append(
            "servicing/servicy AI (ASR phonetic approximation of servasyy_ai handle; card shows exact handle)"
        )
    if "case hits" in raw_lower:
        homophones.append(
            "case hits (ASR typo for cache hits; caysh respell verified in cache sample)"
        )
    if "pros " in raw_lower or " pros" in raw_lower:
        homophones.append("pros (ASR homophone for prose)")
    if "peek both" in raw_lower:
        homophones.append("marketing peek (ASR homophone for peak)")
    if "dot69" in raw_lower:
        homophones.append("DOT69 (ASR rendering of spoken dot sixty-nine for .69 host)")
    if "fit's" in raw_lower or "fitz" in raw_lower:
        homophones.append(
            "fit's/Fitz (ASR contraction/phonetic slip from fits V R A M; audio spells letters)"
        )
    if "vrm" in raw_lower:
        homophones.append("VRM (ASR dropped letter in spelled-out V R A M for VRAM)")
    if "field's" in raw_lower:
        homophones.append("field's (ASR apostrophe typo for fields)")
    if "system d" in raw_lower:
        homophones.append("system D (ASR rendering of spoken system D for systemd)")
    if "lepilai" in raw_lower or "lapili " in raw_lower:
        homophones.append("Lepilai/Lapili (ASR phonetic spelling for Lapilli)")
    detail = (
        f"transcript: {transcript_path}; segments={len(segs)}; seconds={duration}"
        if chapters_mode
        else (
            f"transcript: {transcript_path}; segments={len(segs)}; seconds={duration}; "
            f"span {segs[0]['start']:.2f}s .. {segs[-1]['end']:.2f}s"
            if segs
            else "no segments"
        )
    )
    lines = [
        detail,
        f"expected tokens: {len(EXPECTED) + len(TERMS)}; missing: {len(missing)}",
        "missing: " + (", ".join(missing) if missing else "(none)"),
        "",
        "cosmetic ASR homophones/phonetic spellings observed (documented; audio verified separately):",
    ]
    lines += ["  " + h for h in homophones] or ["  (none)"]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    raise SystemExit(1 if missing else 0)


if __name__ == "__main__":
    main()
