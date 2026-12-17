#!/usr/bin/env python3
"""Run all two original F64 single-clone cases or their complete raw replay."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import adapter
if __name__ == "__main__":
    raise SystemExit(adapter.main("single"))
