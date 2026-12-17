#!/usr/bin/env python3
"""Original native logical147 gate. Other original native arguments pass through."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import binding as b
import capture
import derive

parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
parser.add_argument("--context", required=True, type=Path)
args, rest = parser.parse_known_args()
context = b.Context(args.context)
collector = capture.Capture()
original, proof = derive.load_native(context, collector)
sys.argv = [str(b.OLD / "native.py"), *rest]
raise SystemExit(original.main())

