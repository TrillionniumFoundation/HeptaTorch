#!/usr/bin/env python3
"""Public source-only entry for the R53 gradient lifecycle candidate."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).with_name("SOURCE.py")), run_name="__main__")
