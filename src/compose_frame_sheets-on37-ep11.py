#!/usr/bin/env python3
"""Compose 4x 1920x1080 FRESH frame sheets from the 16 yt-dossier frames (runs ON .37).

Input frames: /home/owner/ep11-qc/frames/f_*.jpg (copied .69 -> .37; no Windows bounce).
Each sheet = 2x2 tiles of 960x540 frames (full bleed, 16:9), 1920x1080 sheet.
Output: /home/owner/ep11-qc/render-sheets/sheet-{1..4}.png.
"""

from __future__ import annotations

import glob
import os
from pathlib import Path

from PIL import Image


def main() -> None:
    src_dir = Path("/home/owner/ep11-qc/frames")
    out_dir = Path("/home/owner/ep11-qc/render-sheets")
    out_dir.mkdir(parents=True, exist_ok=True)
    files = sorted(glob.glob(str(src_dir / "f_*.jpg")))
    if len(files) != 16:
        raise SystemExit(f"expected 16 frames, got {len(files)}")
    W, HH = 1920, 1080
    TW, TH = 960, 540
    for si in range(4):
        sheet = Image.new("RGB", (W, HH), (4, 8, 12))
        for ti in range(4):
            idx = si * 4 + ti
            im = Image.open(files[idx]).convert("RGB")
            tile = im.resize((TW, TH), Image.Resampling.LANCZOS)
            x = (ti % 2) * TW
            y = (ti // 2) * TH
            sheet.paste(tile, (x, y))
        out = out_dir / f"sheet-{si + 1}.png"
        sheet.save(out, "PNG", optimize=True)
        print(
            f"sheet-{si + 1}: frames {si * 4 + 1}..{si * 4 + 4} -> {out} ({os.path.getsize(out)} B)"
        )


if __name__ == "__main__":
    main()
