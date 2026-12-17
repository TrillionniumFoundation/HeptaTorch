#!/usr/bin/env python3
"""Preserve the complete original bounded stage; select the explicit successor driver."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import adapter
if __name__=="__main__":adapter.stage()[0].main()
