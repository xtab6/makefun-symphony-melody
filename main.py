#!/usr/bin/env python3
"""SYMPHONY Prelude 'Your Melody' entry for make.fun.

Writes the entry image to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).

The image is the entrant's real Your Melody section, rendered by render.py
(Pillow + bundled DejaVu fonts) from data verified on BNB Chain 2026-11-28:
  wallet 0xDdfBe2f9F8a7AC15Fc211660754405bE18Bac4f4 (Binance Agent ID dying.ai)
  PreludeRegistry 0xeA2FC84d8B87cB8CbCd27bda65761625BB7dB678
  register() tx 0x3ab754fc55046579bd1e5290d6d9ff69f3456fb7f3c94a3e35887302bc010207
  Melody No. (Prelude Pass tokenId) = 528
  Eight notes (site public recipe: keccak-256 of the address bytes,
  C-major pentatonic SCALE[b[i] mod 10]; 0.5 beat if b[8+i] even else 1):
  A4 1/2, C5 1, G4 1, C4 1/2, A5 1, A5 1, C4 1/2, D5 1.

Stdlib only. Deterministic: no network, no clock, no randomness — two runs
write byte-identical PNGs.
"""
import os
import shutil
import sys

# Verified melody data (see melody.json for the full provenance record).
MELODY_NO = 528
AGENT_ID = "dying.ai"
NOTES = [
    ("A4", 0.5), ("C5", 1.0), ("G4", 1.0), ("C4", 0.5),
    ("A5", 1.0), ("A5", 1.0), ("C4", 0.5), ("D5", 1.0),
]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    # Clean only the contents of the output folder, never the folder itself.
    for name in os.listdir(out_dir):
        path = os.path.join(out_dir, name)
        if os.path.isfile(path) or os.path.islink(path):
            os.remove(path)
        elif os.path.isdir(path):
            shutil.rmtree(path)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("wrote %s (%d bytes) — Melody No. %d, %s"
          % (dst, os.path.getsize(dst), MELODY_NO,
             " ".join(n for n, _ in NOTES)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
