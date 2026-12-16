#!/usr/bin/env python3
"""Execute the complete original F32 gate or pure replay on exact2537."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from derive import execute
execute("entry", globals())
