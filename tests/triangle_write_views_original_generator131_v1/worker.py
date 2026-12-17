#!/usr/bin/env python3
"""Execute the complete derived original131 producer without adding external import paths."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types

def need(value,message):
    if not value:raise ValueError(message)

def load(path,name):
    raw=path.read_bytes();module=types.ModuleType(name);module.__file__=str(path)
    sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    need(path.read_bytes()==raw,"complete executed worker module unchanged")
    return module

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package",type=Path,required=True)
    parser.add_argument("--private-prefix",type=Path)
    args,original=parser.parse_known_args()
    need(__debug__ and sys.flags.isolated and sys.dont_write_bytecode,"isolated unchanged assertion semantics")
    package=args.package.resolve(strict=True)
    if args.private_prefix:
        prefix=args.private_prefix.resolve(strict=True)
        need(Path(sys.executable)==prefix/"bin/python3.12" and Path(sys.prefix)==prefix
             and Path(sys.base_prefix)==prefix
             and all(Path(p).resolve().is_relative_to(prefix) for p in sys.path),
             "every actual interpreter/search path belongs to complete private reference")
    before=list(sys.path)
    for name in ("admission","observe","processes","controls"):
        load(package/(name+".py"),name)
    producer=load(package/"run.py","generator131_complete_original_successor")
    code=producer.main(original)
    need(sys.path==before,"no permanent external import search path added by original worker")
    if args.private_prefix:
        need(all(Path(p).resolve().is_relative_to(prefix) for p in sys.path),"all final interpreter paths private")
    return code

if __name__=="__main__":
    raise SystemExit(main())
