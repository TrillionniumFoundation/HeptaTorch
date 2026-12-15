#!/usr/bin/env python3
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from triangle_write_views_current35_v1.adapter import entry
if __name__ == "__main__":
    raise SystemExit(entry("worker"))
