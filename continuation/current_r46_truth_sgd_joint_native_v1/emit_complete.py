#!/usr/bin/env python3
"""Retain all stopped joint files; emit only whole frames within one console budget."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

PREFIX = "R46-JOINT-NATIVE"
CONSOLE_LIMIT = 2097152
LIMIT = CONSOLE_LIMIT - 16384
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


ROLES = [["joint-report","run/report.json"],["controller-stderr","controller.stderr"],["controller-stdout","controller.stdout"],["controller-exit","controller.exit"],["outer-source-runner.json","run/supervision/outer-source/runner.json"],["outer-source-runner.stderr","run/supervision/outer-source/runner.stderr"],["outer-source-runner.stdout","run/supervision/outer-source/runner.stdout"],["outer-source-phase-record","run/phase-records/outer-source.json"],["truth-source-runner.json","run/supervision/truth-source/runner.json"],["truth-source-runner.stderr","run/supervision/truth-source/runner.stderr"],["truth-source-runner.stdout","run/supervision/truth-source/runner.stdout"],["truth-source-phase-record","run/phase-records/truth-source.json"],["sgd-source-runner.json","run/supervision/sgd-source/runner.json"],["sgd-source-runner.stderr","run/supervision/sgd-source/runner.stderr"],["sgd-source-runner.stdout","run/supervision/sgd-source/runner.stdout"],["sgd-source-phase-record","run/phase-records/sgd-source.json"],["recovery-runner.json","run/supervision/recovery/runner.json"],["recovery-runner.stderr","run/supervision/recovery/runner.stderr"],["recovery-runner.stdout","run/supervision/recovery/runner.stdout"],["recovery-phase-record","run/phase-records/recovery.json"],["cold-a-runner.json","run/supervision/cold-a/runner.json"],["cold-a-runner.stderr","run/supervision/cold-a/runner.stderr"],["cold-a-runner.stdout","run/supervision/cold-a/runner.stdout"],["cold-a-phase-record","run/phase-records/cold-a.json"],["cold-b-runner.json","run/supervision/cold-b/runner.json"],["cold-b-runner.stderr","run/supervision/cold-b/runner.stderr"],["cold-b-runner.stdout","run/supervision/cold-b/runner.stdout"],["cold-b-phase-record","run/phase-records/cold-b.json"],["current-client-runner.json","run/supervision/current-client/runner.json"],["current-client-runner.stderr","run/supervision/current-client/runner.stderr"],["current-client-runner.stdout","run/supervision/current-client/runner.stdout"],["current-client-phase-record","run/phase-records/current-client.json"],["truth-native-runner.json","run/supervision/truth-native/runner.json"],["truth-native-runner.stderr","run/supervision/truth-native/runner.stderr"],["truth-native-runner.stdout","run/supervision/truth-native/runner.stdout"],["truth-native-phase-record","run/phase-records/truth-native.json"],["sgd-native-runner.json","run/supervision/sgd-native/runner.json"],["sgd-native-runner.stderr","run/supervision/sgd-native/runner.stderr"],["sgd-native-runner.stdout","run/supervision/sgd-native/runner.stdout"],["sgd-native-phase-record","run/phase-records/sgd-native.json"],["outer-source-report","run/outer-source/report.json"],["truth-source-report","run/truth-source/report.json"],["sgd-source-report","run/sgd-source/source-report.json"],["recovery-report","run/recovery/report.json"],["recovery-summary","run/recovery/summary.json"],["cold-a-report","run/cold-a/REPORT.json"],["cold-b-report","run/cold-b/REPORT.json"],["cold-a-build","run/cold-a/native/build.json"],["cold-b-build","run/cold-b/native/build.json"],["client-report","run/current-client/report.json"],["client-proof","run/current-client/SOURCE_PROOF.json"],["truth-native-report","run/truth-native/report.json"],["truth-native-source","run/truth-native/source/report.json"],["sgd-native-report","run/sgd-native/qualification.json"],["sgd-native-source","run/sgd-native/source-controls/source-report.json"],["sgd-before-runner.json","run/sgd-native/before-process/runner.json"],["sgd-before-runner.stderr","run/sgd-native/before-process/runner.stderr"],["sgd-before-runner.stdout","run/sgd-native/before-process/runner.stdout"],["sgd-before-report","run/sgd-native/before/native-report.json"],["sgd-after-runner.json","run/sgd-native/after-process/runner.json"],["sgd-after-runner.stderr","run/sgd-native/after-process/runner.stderr"],["sgd-after-runner.stdout","run/sgd-native/after-process/runner.stdout"],["sgd-after-report","run/sgd-native/after/native-report.json"],["complete-readback-outer-source","run/readbacks/outer-source.json"],["complete-readback-truth-source","run/readbacks/truth-source.json"],["complete-readback-sgd-source","run/readbacks/sgd-source.json"],["complete-readback-two-cold-builds","run/readbacks/two-cold-builds.json"],["complete-readback-current-client","run/readbacks/current-client.json"],["complete-readback-truth-native","run/readbacks/truth-native.json"],["complete-readback-sgd-native","run/readbacks/sgd-native.json"],["complete-readback-cold-products-after","run/readbacks/cold-products-after.json"],["all-stopped-file-identities","complete-file-inventory.json"]]

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--directory", required=True)
    args = parser.parse_args()
    root = Path(args.directory)
    assert root.is_absolute() and root.resolve(strict=True) == root and not root.is_symlink()
    inventory = {}
    directories = []
    for path in sorted(root.rglob("*")):
        assert not path.is_symlink()
        name = path.relative_to(root).as_posix()
        if path.is_file():
            inventory[name] = read_complete(path)[1]
        else:
            assert path.is_dir()
            directories.append(name)
    value = dict(schema="heptatorch.r46-joint.complete-stopped-file-inventory.v1",
                 status="COMPLETE_STOPPED_FILES_RETAINED", files=inventory, directories=directories,
                 complete_files=len(inventory),
                 complete_bytes=sum(row["identity"]["bytes"] for row in inventory.values()),
                 includes_every_file_existing_before_this_inventory=True,
                 inventory_and_console_index_created_after_census=True,
                 native_qualification_granted=False)
    save(root / "complete-file-inventory.json",
         (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())
    result = emit_complete_or_index(root, ROLES, sys.stdout.buffer)
    result["outer_console_limit"] = CONSOLE_LIMIT
    result["reserved_unframed_bytes"] = 16384
    result["full_original_files_and_failures_retained"] = True
    save(root / "console-index.json",
         (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())


if __name__ == "__main__":
    main()
