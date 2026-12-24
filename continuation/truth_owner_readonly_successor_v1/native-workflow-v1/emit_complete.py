#!/usr/bin/env python3
"""Retain every stopped truth Owner file; emit only whole frames within the original console budget."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

PREFIX = "TRUTH-OWNER-NATIVE"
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


ROLES = [["workflow-report","run/report.json"],["controller-stderr","controller.stderr"],["controller-stdout","controller.stdout"],["controller-exit","controller.exit"],["outer-source-runner.json","run/supervision/outer-source/runner.json"],["outer-source-runner.stdout","run/supervision/outer-source/runner.stdout"],["outer-source-runner.stderr","run/supervision/outer-source/runner.stderr"],["outer-source-phase-record","run/phase-records/outer-source.json"],["truth-source-runner.json","run/supervision/truth-source/runner.json"],["truth-source-runner.stdout","run/supervision/truth-source/runner.stdout"],["truth-source-runner.stderr","run/supervision/truth-source/runner.stderr"],["truth-source-phase-record","run/phase-records/truth-source.json"],["recovery-runner.json","run/supervision/recovery/runner.json"],["recovery-runner.stdout","run/supervision/recovery/runner.stdout"],["recovery-runner.stderr","run/supervision/recovery/runner.stderr"],["recovery-phase-record","run/phase-records/recovery.json"],["repair-runner.json","run/supervision/repair/runner.json"],["repair-runner.stdout","run/supervision/repair/runner.stdout"],["repair-runner.stderr","run/supervision/repair/runner.stderr"],["repair-phase-record","run/phase-records/repair.json"],["cold-runner.json","run/supervision/cold/runner.json"],["cold-runner.stdout","run/supervision/cold/runner.stdout"],["cold-runner.stderr","run/supervision/cold/runner.stderr"],["cold-phase-record","run/phase-records/cold.json"],["truth-native-runner.json","run/supervision/truth-native/runner.json"],["truth-native-runner.stdout","run/supervision/truth-native/runner.stdout"],["truth-native-runner.stderr","run/supervision/truth-native/runner.stderr"],["truth-native-phase-record","run/phase-records/truth-native.json"],["outer-source-report","run/outer-source/report.json"],["truth-source-report","run/truth-source/report.json"],["original-truth-source","run/truth-source/original-source/report.json"],["recovery-report","run/recovery/report.json"],["recovery-summary","run/recovery/summary.json"],["repair-report","run/repair/REPORT.json"],["cold-report","run/cold/REPORT.json"],["cold-a-build","run/cold/cold-a/native/build.json"],["cold-b-build","run/cold/cold-b/native/build.json"],["truth-native-report","run/truth-native/report.json"],["native-same-process-source","run/truth-native/source/report.json"],["readback-outer-source","run/readbacks/outer-source.json"],["readback-truth-source","run/readbacks/truth-source.json"],["readback-recovery","run/readbacks/recovery.json"],["readback-repair","run/readbacks/repair.json"],["readback-cold-before-native","run/readbacks/cold-before-native.json"],["readback-truth-native","run/readbacks/truth-native.json"],["readback-cold-after-native","run/readbacks/cold-after-native.json"],["native-case-float32-scalar-positive_zero","run/truth-native/cases/float32-scalar-positive_zero/result.json"],["native-case-float32-scalar-negative_zero","run/truth-native/cases/float32-scalar-negative_zero/result.json"],["native-case-float32-scalar-positive_one","run/truth-native/cases/float32-scalar-positive_one/result.json"],["native-case-float32-scalar-negative_one","run/truth-native/cases/float32-scalar-negative_one/result.json"],["native-case-float32-scalar-subnormal","run/truth-native/cases/float32-scalar-subnormal/result.json"],["native-case-float32-scalar-positive_infinity","run/truth-native/cases/float32-scalar-positive_infinity/result.json"],["native-case-float32-scalar-negative_infinity","run/truth-native/cases/float32-scalar-negative_infinity/result.json"],["native-case-float32-scalar-quiet_nan","run/truth-native/cases/float32-scalar-quiet_nan/result.json"],["native-case-float32-rank4-single-zero","run/truth-native/cases/float32-rank4-single-zero/result.json"],["native-case-float32-offset-single-nonzero","run/truth-native/cases/float32-offset-single-nonzero/result.json"],["native-case-float32-empty-rank1","run/truth-native/cases/float32-empty-rank1/result.json"],["native-case-float32-empty-rank4","run/truth-native/cases/float32-empty-rank4/result.json"],["native-case-float32-multi-rank1","run/truth-native/cases/float32-multi-rank1/result.json"],["native-case-float32-multi-transposed","run/truth-native/cases/float32-multi-transposed/result.json"],["native-case-float32-grad-scalar-zero","run/truth-native/cases/float32-grad-scalar-zero/result.json"],["native-case-float32-grad-scalar-nonzero","run/truth-native/cases/float32-grad-scalar-nonzero/result.json"],["native-case-float64-scalar-positive_zero","run/truth-native/cases/float64-scalar-positive_zero/result.json"],["native-case-float64-scalar-negative_zero","run/truth-native/cases/float64-scalar-negative_zero/result.json"],["native-case-float64-scalar-positive_one","run/truth-native/cases/float64-scalar-positive_one/result.json"],["native-case-float64-scalar-negative_one","run/truth-native/cases/float64-scalar-negative_one/result.json"],["native-case-float64-scalar-subnormal","run/truth-native/cases/float64-scalar-subnormal/result.json"],["native-case-float64-scalar-positive_infinity","run/truth-native/cases/float64-scalar-positive_infinity/result.json"],["native-case-float64-scalar-negative_infinity","run/truth-native/cases/float64-scalar-negative_infinity/result.json"],["native-case-float64-scalar-quiet_nan","run/truth-native/cases/float64-scalar-quiet_nan/result.json"],["native-case-float64-rank4-single-zero","run/truth-native/cases/float64-rank4-single-zero/result.json"],["native-case-float64-offset-single-nonzero","run/truth-native/cases/float64-offset-single-nonzero/result.json"],["native-case-float64-empty-rank1","run/truth-native/cases/float64-empty-rank1/result.json"],["native-case-float64-empty-rank4","run/truth-native/cases/float64-empty-rank4/result.json"],["native-case-float64-multi-rank1","run/truth-native/cases/float64-multi-rank1/result.json"],["native-case-float64-multi-transposed","run/truth-native/cases/float64-multi-transposed/result.json"],["native-case-float64-grad-scalar-zero","run/truth-native/cases/float64-grad-scalar-zero/result.json"],["native-case-float64-grad-scalar-nonzero","run/truth-native/cases/float64-grad-scalar-nonzero/result.json"],["native-case-int64-scalar-zero","run/truth-native/cases/int64-scalar-zero/result.json"],["native-case-int64-scalar-one","run/truth-native/cases/int64-scalar-one/result.json"],["native-case-int64-scalar-minus_one","run/truth-native/cases/int64-scalar-minus_one/result.json"],["native-case-int64-scalar-minimum","run/truth-native/cases/int64-scalar-minimum/result.json"],["native-case-int64-scalar-maximum","run/truth-native/cases/int64-scalar-maximum/result.json"],["native-case-int64-rank4-single-zero","run/truth-native/cases/int64-rank4-single-zero/result.json"],["native-case-int64-offset-single-nonzero","run/truth-native/cases/int64-offset-single-nonzero/result.json"],["native-case-int64-empty-rank1","run/truth-native/cases/int64-empty-rank1/result.json"],["native-case-int64-empty-rank4","run/truth-native/cases/int64-empty-rank4/result.json"],["native-case-int64-multi-rank1","run/truth-native/cases/int64-multi-rank1/result.json"],["native-case-int64-multi-transposed","run/truth-native/cases/int64-multi-transposed/result.json"],["native-case-bool-scalar-false","run/truth-native/cases/bool-scalar-false/result.json"],["native-case-bool-scalar-true","run/truth-native/cases/bool-scalar-true/result.json"],["native-case-bool-rank4-single-zero","run/truth-native/cases/bool-rank4-single-zero/result.json"],["native-case-bool-offset-single-nonzero","run/truth-native/cases/bool-offset-single-nonzero/result.json"],["native-case-bool-empty-rank1","run/truth-native/cases/bool-empty-rank1/result.json"],["native-case-bool-empty-rank4","run/truth-native/cases/bool-empty-rank4/result.json"],["native-case-bool-multi-rank1","run/truth-native/cases/bool-multi-rank1/result.json"],["native-case-bool-multi-transposed","run/truth-native/cases/bool-multi-transposed/result.json"],["native-case-complex64-scalar-positive_zero","run/truth-native/cases/complex64-scalar-positive_zero/result.json"],["native-case-complex64-scalar-signed_zero_pair","run/truth-native/cases/complex64-scalar-signed_zero_pair/result.json"],["native-case-complex64-scalar-real_one","run/truth-native/cases/complex64-scalar-real_one/result.json"],["native-case-complex64-scalar-imaginary_one","run/truth-native/cases/complex64-scalar-imaginary_one/result.json"],["native-case-complex64-scalar-negative_pair","run/truth-native/cases/complex64-scalar-negative_pair/result.json"],["native-case-complex64-scalar-real_nan","run/truth-native/cases/complex64-scalar-real_nan/result.json"],["native-case-complex64-scalar-imaginary_nan","run/truth-native/cases/complex64-scalar-imaginary_nan/result.json"],["native-case-complex64-scalar-imaginary_infinity","run/truth-native/cases/complex64-scalar-imaginary_infinity/result.json"],["native-case-complex64-rank4-single-zero","run/truth-native/cases/complex64-rank4-single-zero/result.json"],["native-case-complex64-offset-single-nonzero","run/truth-native/cases/complex64-offset-single-nonzero/result.json"],["native-case-complex64-empty-rank1","run/truth-native/cases/complex64-empty-rank1/result.json"],["native-case-complex64-empty-rank4","run/truth-native/cases/complex64-empty-rank4/result.json"],["native-case-complex64-multi-rank1","run/truth-native/cases/complex64-multi-rank1/result.json"],["native-case-complex64-multi-transposed","run/truth-native/cases/complex64-multi-transposed/result.json"],["native-case-complex128-scalar-positive_zero","run/truth-native/cases/complex128-scalar-positive_zero/result.json"],["native-case-complex128-scalar-signed_zero_pair","run/truth-native/cases/complex128-scalar-signed_zero_pair/result.json"],["native-case-complex128-scalar-real_one","run/truth-native/cases/complex128-scalar-real_one/result.json"],["native-case-complex128-scalar-imaginary_one","run/truth-native/cases/complex128-scalar-imaginary_one/result.json"],["native-case-complex128-scalar-negative_pair","run/truth-native/cases/complex128-scalar-negative_pair/result.json"],["native-case-complex128-scalar-real_nan","run/truth-native/cases/complex128-scalar-real_nan/result.json"],["native-case-complex128-scalar-imaginary_nan","run/truth-native/cases/complex128-scalar-imaginary_nan/result.json"],["native-case-complex128-scalar-imaginary_infinity","run/truth-native/cases/complex128-scalar-imaginary_infinity/result.json"],["native-case-complex128-rank4-single-zero","run/truth-native/cases/complex128-rank4-single-zero/result.json"],["native-case-complex128-offset-single-nonzero","run/truth-native/cases/complex128-offset-single-nonzero/result.json"],["native-case-complex128-empty-rank1","run/truth-native/cases/complex128-empty-rank1/result.json"],["native-case-complex128-empty-rank4","run/truth-native/cases/complex128-empty-rank4/result.json"],["native-case-complex128-multi-rank1","run/truth-native/cases/complex128-multi-rank1/result.json"],["native-case-complex128-multi-transposed","run/truth-native/cases/complex128-multi-transposed/result.json"],["all-stopped-file-identities","complete-file-inventory.json"]]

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
    value = dict(schema="heptatorch.truth-owner.complete-stopped-file-inventory.v1",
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
