#!/usr/bin/env python3
"""Execute the complete unchanged original two-case gate on the exact clone-chain image."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import adapter
if __name__=="__main__":
    raise SystemExit(adapter.install().main())
