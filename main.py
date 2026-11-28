#!/usr/bin/env python3
"""Saturday Wire entry program: renders the 28 November 2026 broadsheet
and writes it to the output directory as entry.png.

Runs with no network and no arguments; the render is deterministic, so
two runs produce byte-identical files.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import render_news


def main() -> int:
    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target_dir.mkdir(parents=True, exist_ok=True)
    picture = render_news.build()
    dest = target_dir / "entry.png"
    picture.save(dest, "PNG", optimize=True)
    print(f"wrote {dest} ({dest.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
