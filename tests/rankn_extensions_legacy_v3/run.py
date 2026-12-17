#!/usr/bin/env python3
"""Run the complete original76 group and unchanged captured-Owner reader."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import derive
derive.execute("run", globals())
