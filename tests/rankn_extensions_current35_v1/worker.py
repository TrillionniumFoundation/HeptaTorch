#!/usr/bin/env python3
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rankn_extensions_current35_v1 import adapter
if __name__ == "__main__":
    raise SystemExit(adapter.entry("worker"))
