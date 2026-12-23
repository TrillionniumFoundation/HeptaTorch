#!/usr/bin/env python3
"""Emit complete SOURCE files through the unchanged bounded emitter."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types
FIXED = json.loads(r'''{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/collector-error-visibility-v1/emit_unified_receipts.py","blob_sha":"ef0bf7f5f576dcb040a1013bffeb1d62017dd07a","bytes":18318,"sha256":"652c62cc0a3e02161b34f61e030f488f530fe828ec0ff9c764f1422b1daa1035"}''')

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--repository",type=Path,required=True)
    p.add_argument("--scope",type=Path,required=True)
    a=p.parse_args()
    assert __debug__ and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    root=a.repository.resolve(strict=True)
    path=root/FIXED["path"]
    assert path.resolve(strict=True)==path and not path.is_symlink()
    raw=path.read_bytes()
    identity=dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    assert identity=={k:FIXED[k] for k in ("blob_sha","bytes","sha256")}
    m=types.ModuleType("fixed_priority_file_emitter")
    m.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    m.PREFIX="OWNER7-ERROR-VISIBILITY-SOURCE"
    scope=a.scope.absolute()
    assert scope.resolve(strict=True)==scope and scope.is_dir()
    receipt=m.emit_complete_or_index(scope,[("source-report","controls/source-report.json"),("source-stderr","source.stderr"),("source-stdout","source.stdout")],sys.stdout.buffer)
    m.save(scope/"source-console-index.json",(json.dumps(receipt,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())

if __name__=="__main__":
    main()
