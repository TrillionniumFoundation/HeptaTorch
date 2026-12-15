#!/usr/bin/env python3
"""Whole-file custody and explicit input corpus support for typed backward221."""
import hashlib,json,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(path):
    p=Path(path);before=p.lstat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary single-link complete file")
    raw=p.read_bytes();after=p.lstat()
    key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(key(before)==key(after)and len(raw)==before.st_size,"stable complete file")
    return dict(bytes=len(raw),sha256=sha(raw))
def load(path,name):
    path=Path(path);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def dump(path,value):
    with Path(path).open("x")as f:f.write(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")
def original_inventory():
    import cases
    raw,rows=cases.load(HERE/"recipes.jsonl")
    return dict(recipe_bytes=len(raw),recipe_sha256=sha(raw),cases=len(rows),supported=cases.SUPPORTED,unsupported=cases.REFUSED)

