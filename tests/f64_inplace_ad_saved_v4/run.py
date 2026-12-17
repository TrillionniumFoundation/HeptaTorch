#!/usr/bin/env python3
"""Run or fully replay all105 cases with exact actual-reference identity generations."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import adapter
if __name__=="__main__":raise SystemExit(adapter.native().main())
