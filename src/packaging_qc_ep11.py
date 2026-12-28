#!/usr/bin/env python3
"""VIDEO 11 packaging/audio QC — fresh (1920x1080@30, H.264/AAC 48 kHz stereo, levels, timeline).

Runs ffprobe on final render, volumedetect per chapter WAV and final render audio, checks chapter
durations/WPM/speeds against measured timeline, SRT coverage audit, silent gaps <=3 s, and fresh-card count.
Writes live/audio-levels-ep11.txt + live/package-qc-ep11.json; exit nonzero on hard failures.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
LIVE = PACK / "live"
QC = PACK / "qc"
REPO = HERE.parents[2]
FINAL = REPO / "05-exports" / "video-11-draft-v1.mp4"
AUDIO = REPO / "03-audio" / "final-ep11"
CARDS = REPO / "04-broll" / "ep11" / "cards"
NARR = REPO / "04-broll" / "ep11" / "work" / "narration-chapters.json"
MANIFEST = QC / "vo-chunks-manifest-ep11.json"


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def ffprobe(path: Path) -> dict:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration,size,bit_rate:stream=codec_name,codec_type,width,height,nb_frames,r_frame_rate,channels,sample_rate,bit_rate,pix_fmt",
            "-of",
            "json",
            str(path),
        ]
    )
    return json.loads(out)


def volumedetect(path: Path, audio_stream: bool = False) -> dict:
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path)]
    if audio_stream:
        cmd += ["-map", "0:a:0"]
    cmd += ["-af", "volumedetect", "-f", "null", "-"]
    cp = run(cmd)
    text = cp.stderr or ""
    mean = re.search(r"mean_volume:\s*(-?[0-9.]+) dB", text)
    maxv = re.search(r"max_volume:\s*(-?[0-9.]+) dB", text)
    return {
        "mean_db": float(mean.group(1)) if mean else None,
        "max_db": float(maxv.group(1)) if maxv else None,
        "exit": cp.returncode,
    }


def main() -> None:
    if not FINAL.exists():
        raise SystemExit(f"missing render {FINAL}")
    fin = ffprobe(FINAL)
    streams = fin["streams"]
    v = next(s for s in streams if s["codec_type"] == "video")
    a = next(s for s in streams if s["codec_type"] == "audio")
    timeline = json.loads((LIVE / "timeline-ep11.json").read_text(encoding="utf-8"))
    narr = json.loads(NARR.read_text(encoding="utf-8"))
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    srt = json.loads((QC / "srt-audit-ep11.json").read_text(encoding="utf-8"))
    chapters = timeline["chapters"]
    wpm_ok = all(135.0 <= float(c["wpm"]) <= 155.0 for c in chapters)
    speed_ok = all(1.0 <= float(c["speed"]) <= 1.15 for c in chapters)
    contiguous = all(
        abs(chapters[i]["end_s"] - chapters[i + 1]["start_s"]) <= 0.001
        for i in range(len(chapters) - 1)
    )
    cards_exist = all((CARDS / f"{c}.png").exists() for c in CARDS_NAMES)
    checks = {
        "video_1920x1080": v.get("width") == 1920 and v.get("height") == 1080,
        "fps_30": v.get("r_frame_rate") == "30/1",
        "h264": v.get("codec_name") == "h264",
        "aac": a.get("codec_name") == "aac",
        "audio_48000": a.get("sample_rate") == "48000",
        "audio_stereo": a.get("channels") == 2,
        "video_frames_match": int(v.get("nb_frames", 0))
        == int(timeline["render"]["total_frames"]),
        "duration_matches_timeline_within_0p15": abs(
            float(fin["format"]["duration"]) - float(timeline["total_s"])
        )
        <= 0.15,
        "no_silent_gap_over_3s": float(timeline["max_narration_silence_s"]) <= 3.0,
        "srt_coverage_100": float(srt["coverage_pct"]) >= 99.9
        and srt["gaps"] == 0
        and srt["overlaps"] == 0,
        "cards_22_fresh_exist": len(timeline["card_segments"]) == 22 and cards_exist,
        "chapter_starts_contiguous": contiguous,
        "wpm_all_chapters_135_155": wpm_ok,
        "tts_speed_1p0_1p15": speed_ok,
        "narration_22_paragraphs": len(timeline["audio_placements"]) == 22,
        "manifest_chunks_22": sum(len(c["paragraphs"]) for c in man["chapters"]) == 22,
    }
    levels = []
    for ch in narr["chapters"]:
        key = ch["key"]
        wav = AUDIO / f"vo-{key}.wav"
        if not wav.exists():
            raise SystemExit(f"missing {wav}")
        lv = volumedetect(wav)
        levels.append(
            {
                "chapter": key,
                "file": wav.name,
                "mean_db": lv["mean_db"],
                "max_db": lv["max_db"],
            }
        )
    finlv = volumedetect(FINAL, audio_stream=True)
    means = [x["mean_db"] for x in levels if x["mean_db"] is not None]
    maxes = [x["max_db"] for x in levels if x["max_db"] is not None]
    checks["per_chapter_levels_present"] = len(means) == len(narr["chapters"])
    checks["no_clipping"] = (
        finlv["max_db"] is not None
        and finlv["max_db"] < -0.2
        and (max(maxes) if maxes else -1) < -0.2
    )
    checks["chapter_means_uniform_within_3db"] = (
        bool(means) and (max(means) - min(means)) <= 3.0
    )

    lines = [
        "VIDEO 11 draft v1 — packaging / audio QC (fresh)",
        f"final: {FINAL.name} duration={fin['format']['duration']} size={fin['format']['size']} bit_rate={fin['format'].get('bit_rate')}",
        f"video stream: {v.get('codec_name')} {v.get('width')}x{v.get('height')} {v.get('r_frame_rate')} fps, frames={v.get('nb_frames')}, pix={v.get('pix_fmt')}",
        f"audio stream: {a.get('codec_name')} {a.get('sample_rate')} Hz, channels={a.get('channels')}, bit_rate={a.get('bit_rate')}",
        f"timeline total: {timeline['total_s']}s / total_frames {timeline['render']['total_frames']} / max narration gap {timeline['max_narration_silence_s']}s",
        f"narration words: {timeline['total_words']} / overall speech wpm: {timeline['overall_wpm_speech_only']} / chapter wpm: {min(c['wpm'] for c in chapters)}..{max(c['wpm'] for c in chapters)} / speeds: {sorted({c['speed'] for c in chapters})}",
        "",
        "per-chapter VO WAV levels (volumedetect):",
    ]
    for x in levels:
        lines.append(
            f"  {x['chapter']:8s} mean {x['mean_db']} dB / max {x['max_db']} dB"
        )
    lines += [
        f"chapter mean range: {min(means) if means else None} .. {max(means) if means else None} dB (delta {round(max(means) - min(means), 2) if means else None} dB)",
        f"final render audio: mean {finlv['mean_db']} dB / max {finlv['max_db']} dB",
        "",
        "checks: " + json.dumps(checks, indent=2),
        "SRT audit: " + json.dumps(srt),
    ]
    (LIVE / "audio-levels-ep11.txt").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    pkg = {
        "final_probe": fin,
        "stream_checks": checks,
        "chapter_levels": levels,
        "final_audio_level": finlv,
        "srt_audit": srt,
        "timeline_total_s": timeline["total_s"],
        "max_narration_silence_s": timeline["max_narration_silence_s"],
    }
    (LIVE / "package-qc-ep11.json").write_text(
        json.dumps(pkg, indent=2), encoding="utf-8"
    )
    print("\n".join(lines))
    if not all(checks.values()):
        raise SystemExit(1)


CARDS_NAMES = [
    "title-open",
    "claim-map",
    "x-spill-case",
    "claims-vs-boundary",
    "rig-sheet",
    "method-ab",
    "ab-table-core",
    "ab-table-context",
    "ab-acceptance-vram",
    "decode-delta",
    "draft-counts",
    "verdict-conditional",
    "meter-daily",
    "server-log",
    "engine-dspark",
    "boundary-fits-spills",
    "limits-map",
    "caveats-method",
    "caveats-limits",
    "gap-pricing",
    "gap-receipt",
    "gap-endcard",
]

if __name__ == "__main__":
    main()
