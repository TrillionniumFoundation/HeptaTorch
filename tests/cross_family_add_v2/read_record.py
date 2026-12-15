#!/usr/bin/env python3
"""Run the complete original read_record with explicit terminal-Add92 admission."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import execution_adapter
if __name__=="__main__":execution_adapter.run("read_record")
