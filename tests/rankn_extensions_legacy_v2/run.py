#!/usr/bin/env python3
"""Run all seventeen original F32 cases and every complete Owner replay."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from derive import execute
execute("run", globals())
