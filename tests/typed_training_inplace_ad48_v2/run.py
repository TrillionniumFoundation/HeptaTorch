#!/usr/bin/env python3
"""Fresh complete48 native or pure run with the explicitly revised full observer."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import adapter
if __name__ == "__main__":
    raise SystemExit(adapter.driver("run.py").main())
