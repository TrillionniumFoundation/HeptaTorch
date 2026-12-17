#!/usr/bin/env python3
"""Run all twelve original F64 clone-chain cases or their complete raw replay."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import adapter
if __name__ == "__main__":
    raise SystemExit(adapter.main("chain"))
