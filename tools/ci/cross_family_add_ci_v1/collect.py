#!/usr/bin/env python3
"""Execute the exact file-backed collector while retaining its actual full argv."""
import argparse,os,sys
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument("--gate",type=Path,required=True);a=p.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
script=a.gate.resolve(strict=True)/"collect_exact.py"
raw=script.read_bytes();assert script.is_file()and not script.is_symlink()
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(script),raw.decode("utf-8")])
