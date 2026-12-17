#!/usr/bin/env python3
"""Execute the complete frozen gate_stage with the explicit three-result binding repair."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import adapter
if __name__=="__main__":raise SystemExit(adapter.entry("gate_stage"))
