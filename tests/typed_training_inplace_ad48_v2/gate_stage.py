#!/usr/bin/env python3
"""All original full-population resource limits and process predicates unchanged."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import adapter
if __name__ == "__main__":
    adapter.driver("gate_stage.py").main()
