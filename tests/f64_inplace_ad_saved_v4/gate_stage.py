#!/usr/bin/env python3
"""Run the complete original resource stage with the identity-generation successor."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import adapter
if __name__=="__main__":adapter.stage()[0].main()
