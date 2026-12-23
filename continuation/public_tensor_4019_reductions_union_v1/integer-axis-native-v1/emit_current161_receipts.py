#!/usr/bin/env python3
"""Retain complete stopped-file payloads or identities within the original rendered console budget."""
import argparse
import base64
import hashlib
import io
import json
import os
import stat
import sys
from pathlib import Path

PREFIX="PUBLIC4019-INTEGER161"
LIMIT=2097152
FIELDS=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")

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

def controls(directory):
    out=directory/"emitter-source-controls"
    out.mkdir(exist_ok=False)
    oversized=(json.dumps(dict(payload="x"*LIMIT),sort_keys=True)+"\n").encode()
    small=(json.dumps(dict(kind="small-complete-report",passed=True),sort_keys=True)+"\n").encode()
    large_fact=save(out/"oversized.json",oversized)
    small_fact=save(out/"small.json",small)
    captured=io.BytesIO()
    receipt=emit_complete_or_index(out,(("oversized","oversized.json"),("small","small.json")),captured)
    rendered=captured.getvalue()
    assert len(rendered)<=LIMIT and receipt["actual_console_bytes"]==len(rendered)
    assert [row["mode"] for row in receipt["entries"]]==["index-only","complete"]
    rows=[]
    for line in rendered.splitlines():
        label,body=line.split(b" ",1)
        rows.append((label.decode("ascii"),json.loads(body)))
    large=[value for label,value in rows if value["role"]=="oversized"]
    assert len(large)==1 and large[0]["fact"]==large_fact
    assert large[0]["complete_file_read"] is True and large[0]["partial_payload_emitted"] is False
    small_headers=[value for label,value in rows if label==PREFIX+"-COMPLETE" and value["role"]=="small"]
    small_parts=[value for label,value in rows if label==PREFIX+"-PART" and value["role"]=="small"]
    assert len(small_headers)==1 and small_headers[0]["identity"]==small_fact["identity"]
    assert len(small_parts)==small_headers[0]["parts"]
    restored=[]
    for index,part in enumerate(small_parts):
        assert part["index"]==index
        raw=base64.b64decode(part["base64"],validate=True)
        assert len(raw)==part["bytes"] and hashlib.sha256(raw).hexdigest()==part["sha256"]
        restored.append(raw)
    assert b"".join(restored)==small and json.loads(b"".join(restored))==json.loads(small)
    assert read_complete(out/"oversized.json")[1]==large_fact
    assert read_complete(out/"small.json")[1]==small_fact
    captured_fact=save(out/"actual-emitted-console.txt",rendered)
    result=dict(schema="heptatorch.public4019-reductions.bounded-emitter-source-controls.v1",
        status="PASS_ACTUAL_TWO_BOUNDED_FULL_FILE_EMITTER_SOURCE_CONTROLS",
        actual_CPython=True,actual_file_IO=True,actual_native=False,actual_Torch=False,
        passed_controls=2,console_bytes_limit=LIMIT,complete_emitted_console=captured_fact,
        controls=[
            dict(name="oversized-complete-file-index-only-without-partial-payload",status="PASS",
                 complete_file_fact=large_fact,original_full_file_unchanged=True),
            dict(name="following-small-report-emitted-completely-within-total-budget",status="PASS",
                 complete_file_fact=small_fact,complete_reconstruction_equal=True)],
        complete_actual_console_index=receipt)
    save(out/"report.json",(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())


ROLES=json.loads(r'''{"source":[["current161-summary","current161-source/source-summary.json"],["current161-source-stage","integer161-source-stage-completion.json"],["current161-source-stderr","current161-source/integer161.stderr.txt"],["current-canonical-stderr","current161-source/public-source.stderr.txt"],["current161-replay","current161-source/source-replay.json"],["current161-canonical","current161-source/public-source/controls/source-controls-report.json"],["current161-source","current161-source/integer161/source-preflight/source-report.json"],["current161-readback-source","join-source/current161.json"],["activation","integer161-activation/report.json"],["source-stage","source-stage-completion.json"],["checkout","complete-checkout-readback.json"],["public-source","public-collectors-source/checked-source-report.json"],["public-stderr","public-collectors-source/checker.stderr"],["reductions-source","reduction-collectors-source/checked-source-report.json"],["reductions-stderr","reduction-collectors-source/checker.stderr"],["source19","source19-report.json"],["source19-stderr","source19.stderr"],["gate-source","source-preflight.json"],["gate-source-stderr","source-preflight.stderr"],["pipeline-source","pipeline-source/pipeline-source-report.json"],["pipeline-stderr","pipeline-source.stderr"],["core-mean-source-stderr","mean/source-preflight.stderr"],["core-typed-source-stderr","typed/source-preflight.stderr"],["reduction-readback-source","join-source/reductions.json"],["unified-readback-source","join-source/unified.json"],["readback-source-stderr","join-source.stderr"]],"native":[["current161-joint","current161-qualification.json"],["current161-join-stderr","current161-join.stderr"],["build-child-stderr","native/build-gate/process/runner.stderr"],["build-gate-stderr","candidate-build.stderr"],["prepare-stderr","candidate-source.stderr"],["current161-outer","current161-source/integer161/collector-supervision/outer-receipt.json"],["current161-collector-stderr","current161-source/integer161/collector-supervision/collector.stderr"],["current161-collection","current161-source/integer161/qualification/collection-report.json"],["current161-torch-stderr","current161-source/integer161/qualification/processes/torch/runner.stderr"],["current161-native-a-stderr","current161-source/integer161/qualification/processes/native-a/runner.stderr"],["current161-native-b-stderr","current161-source/integer161/qualification/processes/native-b/runner.stderr"]]}''')

def main():
    global PREFIX
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--scope",type=Path,required=True)
    parser.add_argument("--phase",choices=("source","native"),required=True)
    args=parser.parse_args()
    directory=args.scope.absolute()
    assert directory.resolve(strict=True)==directory and directory.is_dir()
    assert sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    PREFIX="PUBLIC4019-INTEGER161-"+args.phase.upper()
    target=directory/(args.phase+"-terminal")
    target.mkdir(exist_ok=False)
    controls(target)
    roles=ROLES[args.phase]+[("emitter-controls",args.phase+"-terminal/emitter-source-controls/report.json")]
    receipt=emit_complete_or_index(directory,roles,sys.stdout.buffer)
    save(target/"bounded-console-index.json",
         (json.dumps(receipt,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())


if __name__=="__main__":
    main()
