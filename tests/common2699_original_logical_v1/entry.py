#!/usr/bin/env python3
"""Original logical147 qualification. Forward --build-directory and --output unchanged."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import binding as b
import derive

parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
parser.add_argument("--context", required=True, type=Path)
args, rest = parser.parse_known_args()
context = b.Context(args.context)
body, proof = derive.derive("qualify")
sys.argv = [str(b.OLD / "qualify.py"), *rest]
original = b.module(body, b.OLD / "qualify.py", "logical147_complete_original_qualification",
                    dict(EXACT_CONTEXT=context, EXACT_NATIVE_PATH=b.HERE / "native.py"))
raise SystemExit(original.main())

