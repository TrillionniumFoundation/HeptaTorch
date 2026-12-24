#!/usr/bin/env python3
"""Retain whole SOURCE files; emit complete framed bytes within one console budget."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

PREFIX = "I64-EXPANDED-SOURCE"
CONSOLE_LIMIT = 2097152
LIMIT = CONSOLE_LIMIT - 8192
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")

def packet(kind,value):
    return (PREFIX+"-"+kind+" "+json.dumps(value,sort_keys=True,allow_nan=False)+"\n").encode("ascii")

def read_complete(path):
    path=path.absolute()
    assert path.resolve(strict=True)==path and not path.is_symlink()
    before=path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink==1
    git=hashlib.sha1(b"blob "+str(before.st_size).encode()+b"\0")
    sha=hashlib.sha256()
    blocks=[] if before.st_size<=LIMIT else None
    with path.open("rb") as stream:
        opened=os.fstat(stream.fileno())
        assert all(getattr(before,key)==getattr(opened,key) for key in FIELDS)
        left=before.st_size
        while left:
            block=stream.read(min(left,65536))
            assert block and len(block)<=left
            left-=len(block)
            git.update(block)
            sha.update(block)
            if blocks is not None:
                blocks.append(block)
        assert stream.read(1)==b""
        after=os.fstat(stream.fileno())
    final=path.lstat()
    assert all(getattr(before,key)==getattr(after,key)==getattr(final,key) for key in FIELDS)
    identity=dict(blob_sha=git.hexdigest(),bytes=before.st_size,sha256=sha.hexdigest())
    fact=dict(path=str(path),identity=identity,physical={key:getattr(final,key) for key in FIELDS})
    return None if blocks is None else b"".join(blocks),fact

def emit_complete_or_index(directory,roles,output):
    entries=[]
    for role,name in roles:
        path=directory/name
        if not path.exists() and not path.is_symlink():
            line=packet("MISSING",dict(role=role,path=str(path),complete_file_retained=False))
            entries.append(dict(role=role,mode="missing",fact=None,index=line,complete=None,selected=line))
            continue
        raw,fact=read_complete(path)
        index=packet("INDEX_ONLY",dict(role=role,fact=fact,
            complete_local_file_retained=True,complete_file_read=True,partial_payload_emitted=False,
            reason="complete file retained; full console payload exceeds the available bounded budget",
            console_bytes_limit=LIMIT))
        complete=None
        if raw is not None:
            parts=[raw[i:i+24576] for i in range(0,len(raw),24576)] or [b""]
            lines=[packet("COMPLETE",dict(role=role,identity=fact["identity"],parts=len(parts)))]
            for ordinal,part in enumerate(parts):
                lines.append(packet("PART",dict(role=role,index=ordinal,bytes=len(part),
                    sha256=hashlib.sha256(part).hexdigest(),base64=base64.b64encode(part).decode("ascii"))))
            complete=b"".join(lines)
        entries.append(dict(role=role,mode="index-only",fact=fact,index=index,
                            complete=complete,selected=index))
    used=sum(len(row["index"]) for row in entries)
    assert used<=LIMIT
    # Reserve every complete index first; smaller complete reports get payload priority.
    candidates=sorted((row for row in entries if row["complete"] is not None),
                      key=lambda row:(len(row["complete"])-len(row["index"]),row["role"]))
    for row in candidates:
        extra=len(row["complete"])-len(row["index"])
        if used+extra<=LIMIT:
            used+=extra
            row["mode"]="complete"
            row["selected"]=row["complete"]
    actual=0
    for row in entries:
        actual+=len(row["selected"])
        assert actual<=LIMIT
        assert output.write(row["selected"])==len(row["selected"])
    output.flush()
    assert actual==used
    return dict(schema="heptatorch.public4019-reductions.bounded-full-file-console-index.v1",
        status="COMPLETE_FILES_RETAINED_WITH_BOUNDED_CONSOLE",console_bytes_limit=LIMIT,
        actual_console_bytes=actual,partial_JSON_payload_emitted=False,
        entries=[dict(role=row["role"],mode=row["mode"],complete_file_fact=row["fact"])
                 for row in entries])

def save(path,raw):
    assert type(raw) is bytes and not path.exists() and not path.is_symlink()
    with path.open("xb") as stream:
        assert stream.write(raw)==len(raw)
        stream.flush()
        os.fsync(stream.fileno())
    saved,fact=read_complete(path)
    assert fact["identity"]["bytes"]==len(raw) and fact["identity"]["sha256"]==hashlib.sha256(raw).hexdigest()
    if len(raw)<=LIMIT:
        assert saved==raw
    return fact


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--directory", required=True)
    args = parser.parse_args()
    root = Path(args.directory)
    assert root.is_absolute() and root.resolve(strict=True) == root
    roles = (
        ("source-report", "source/report.json"),
        ("source-stdout", "source.stdout"),
        ("source-stderr", "source.stderr"),
        ("source-exit", "source.exit"),
        ("predecessor-expanded-source", "source/predecessor-expanded-source.json"),
        ("predecessor-metadata-source", "source/predecessor-metadata-source.json"),
        ("existing1837-on-truth-source", "source/existing1837-on-truth-source.json"),
        ("truth-source", "source/truth-source.json"),
        ("client-__init__", "source/client14/heptatorch/__init__.py"),
        ("client-_functional", "source/client14/heptatorch/_functional.py"),
        ("client-_functional_binary", "source/client14/heptatorch/_functional_binary.py"),
        ("client-_functional_complex", "source/client14/heptatorch/_functional_complex.py"),
        ("client-_functional_ops", "source/client14/heptatorch/_functional_ops.py"),
        ("client-_functional_partition", "source/client14/heptatorch/_functional_partition.py"),
        ("client-_functional_selection", "source/client14/heptatorch/_functional_selection.py"),
        ("client-_grad_mode", "source/client14/heptatorch/_grad_mode.py"),
        ("client-_hooks", "source/client14/heptatorch/_hooks.py"),
        ("client-_native", "source/client14/heptatorch/_native.py"),
        ("client-_rankn", "source/client14/heptatorch/_rankn.py"),
        ("client-_tensor", "source/client14/heptatorch/_tensor.py"),
        ("client-nn", "source/client14/heptatorch/nn.py"),
        ("client-optim", "source/client14/heptatorch/optim.py"),
    )
    result = emit_complete_or_index(root, roles, sys.stdout.buffer)
    result["outer_console_limit"] = CONSOLE_LIMIT
    result["reserved_unframed_bytes"] = 8192
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    save(root / "console-index.json", raw)


if __name__ == "__main__":
    main()
