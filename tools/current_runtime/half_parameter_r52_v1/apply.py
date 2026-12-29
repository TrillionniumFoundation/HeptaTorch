#!/usr/bin/env python3
"""Public entry for the complete Half/BF16 Parameter source composition."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).with_name("SOURCE.py")), run_name="__main__")
