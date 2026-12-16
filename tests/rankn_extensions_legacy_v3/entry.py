#!/usr/bin/env python3
"""Execute the complete original76 native or captured-Owner driver."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import derive
derive.execute("entry", globals())
