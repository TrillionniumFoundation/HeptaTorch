#!/usr/bin/env python3
"""Run the original two F64 clone diagnostics with the complete dispatch successor binding."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter

if __name__=="__main__":
    raise SystemExit(adapter.main())

