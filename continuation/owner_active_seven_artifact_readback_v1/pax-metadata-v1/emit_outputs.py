#!/usr/bin/env python3
"""Emit whole small metadata and SOURCE results through the unchanged bounded emitter."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types
FIXED = json.loads(r'''{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/emit_unified_receipts.py","blob_sha":"d222dd45d1d236d5b57cdf7c57b008508407069e","bytes":15347,"sha256":"0f0534b5dec86327784ed6445878b368bf5a43aca29277ff2cf30c1444f4398c"}''')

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
    m.PREFIX="OWNER7-PAX-METADATA"
    scope=a.scope.absolute()
    assert scope.resolve(strict=True)==scope and scope.is_dir()
    receipt=m.emit_complete_or_index(scope,[["metadata-feasibility","recovery/metadata-feasibility.json"],["manifest-target-index","recovery/manifest-target-index.json"],["recovery-stderr","recovery.stderr"],["metadata-report","recovery/diagnostic-report.json"],["tar-central-metadata","recovery/complete-tar-member-metadata.json"],["selection-index","recovery/selection-index.json"],["source-report","source-controls/source-report.json"],["source-stderr","source.stderr"],["source-stdout","source.stdout"],["recovery-stdout","recovery.stdout"],["original-run","recovery/original-run.json"],["original-artifact","recovery/original-artifact.json"],["original-job","recovery/original-job.json"],["pax-manifest","recovery/pax-manifest.json"],["archive-custody","recovery/archive-custody.json"],["archive-report","recovery/archive-report.json"],["archive-exit","recovery/archive-exit.json"],["archive-checksums","recovery/archive-checksums.bin"],["archive-stdout","recovery/archive-stdout.bin"],["archive-stderr","recovery/archive-stderr.bin"],["archive-fallback-paths","recovery/archive-fallback-paths.bin"]],sys.stdout.buffer)
    m.save(scope/"metadata-console-index.json",(json.dumps(receipt,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())

if __name__=="__main__":
    main()
