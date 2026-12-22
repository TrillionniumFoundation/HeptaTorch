#!/usr/bin/env python3
import argparse,hashlib,io,sys
from pathlib import Path
if not(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode)or sys.flags.optimize:raise RuntimeError("use -I -S -B without -O")
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--source",type=Path,required=True);p.add_argument("--source-sha256",required=True);p.add_argument("--input",type=Path,required=True);p.add_argument("--input-sha256",required=True);a=p.parse_args()
if not a.source.is_absolute()or not a.input.is_absolute():raise RuntimeError("absolute pinned source and input required")
source=a.source.read_bytes();raw=a.input.read_bytes()
if hashlib.sha256(source).hexdigest()!=a.source_sha256 or hashlib.sha256(raw).hexdigest()!=a.input_sha256:raise RuntimeError("whole source or input differs")
sys.stdin=io.StringIO(raw.decode("utf-8"))
exec(compile(source,str(a.source),"exec"),{"__name__":"__main__","__file__":str(a.source)})
