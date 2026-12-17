#!/usr/bin/env python3
"""Run or fully replay all original105 cases with the strict empty-initial observer successor."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import adapter
if __name__=="__main__":raise SystemExit(adapter.native().main())
