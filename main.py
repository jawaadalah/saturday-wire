#!/usr/bin/env python3
"""Saturday Wire entry program: writes the pre-rendered 28 November 2026
broadsheet to the output directory as entry.png.

render_news.py drew entry.png before submission (it needs Pillow, which
the grading image does not provide); this entrypoint only copies those
exact bytes, so the graded runs produce the same file. Standard library
only; no network, no arguments.
"""
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target_dir.mkdir(parents=True, exist_ok=True)
    data = (HERE / "entry.png").read_bytes()
    dest = target_dir / "entry.png"
    dest.write_bytes(data)
    print(f"wrote {dest} ({dest.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
