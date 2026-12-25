#!/usr/bin/env python3
"""Bounded whole-file evidence after optimizer source/collectors stop; no numeric replay."""
import argparse
import base64
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys

PREFIX="OPTIMIZER_LAZY_ADAM_NATIVE"
LIMIT=2*1024*1024
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")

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
    # Reserve every index, then retain the already-executed compile failure first.
    compile_priority = {"current-source-compile-stderr": 0,
                        "current-source-compile-receipt": 1,
                        "current-source-compile-launch": 2,
                        "current-source-compile-stdout": 3}
    candidates=sorted((row for row in entries if row["complete"] is not None),
                      key=lambda row:(compile_priority.get(row["role"], 4),
                                      len(row["complete"])-len(row["index"]),row["role"]))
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

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--scope",type=Path,required=True)
    parser.add_argument("--compile-scope",type=Path,required=True)
    parser.add_argument("--source-only",action="store_true")
    args=parser.parse_args()
    root=args.scope.absolute()
    root.mkdir(parents=True,exist_ok=True)
    assert root.resolve(strict=True)==root and not root.is_symlink()
    output=root/("source-post-stop" if args.source_only else "native-post-stop")
    output.mkdir(mode=0o700,exist_ok=False)
    controls(output)
    source=root/"source-preflight"
    roles=[
        ("current-source-activation",str(root/"source-activation-report.json")),
        ("current-source-activation-stderr",str(root/"source-activation.stderr")),
        ("current-complete-source-gate",str(root/"source-gate.json")),
        ("current-complete-source-gate-stderr",str(root/"source-gate.stderr")),
        ("current-binding17-source-controls",str(source/"lazy-adam-binding-source-controls/report.json")),
        ("unchanged-lazy20-source-controls",str(source/"lazy-adam-original-source-controls/source-report.json")),
    ]
    if not args.source_only:
        for label in ("native-a", "native-b", "reference"):
            roles.append((label+"-complete-original-case27",
                str(root/"qualification/children"/label/"cases/27-typed-mixed-ordered-failure.json")))
    if not args.source_only:
        for side in ("a","b"):
            roles.append(("original-native-"+side+"-durable-phases",
                          str(root/"qualification/children"/("native-"+side)/"native-progress.jsonl")))
    roles.extend([
        ("actual-phase-source-controls",str(source/"native-phase-source-controls/report.json")),
        ("actual-source-emitter-controls",str(source/"native-phase-source-controls/emitter-source-controls/report.json")),
        ("source-launch-status",str(root/"source-launch.json")),
        ("source-stderr",str(root/"source.stderr")),
        ("source-post-status",str(root/"source-post.json")),
        ("source-post-stderr",str(root/"source-post.stderr")),
        ("source-post-stdout",str(root/"source-post.stdout")),
        ("post-stop-emitter-controls",str(output/"emitter-source-controls/report.json"))])
    if not args.source_only:
        for name in ("outer-receipt.json","outer-top-level-error.json","phase-progress.json",
                     "collector.stderr","collector.stdout","post-validation-status.json",
                     "post-validation.stderr","post-validation.stdout","collector-launch.json"):
            roles.append(("collector-"+name,str(root/"collector-supervision"/name)))
        for label in ("native-a","native-b","reference"):
            for name in ("runner.json","runner.stderr","runner.stdout"):
                roles.append((label+"-"+name,str(root/"qualification/processes"/label/name)))
            roles.append((label+"-complete-readback",str(root/"qualification/readbacks"/(label+".json"))))
            roles.append((label+"-complete-child",str(root/"qualification/children"/label/"report.json")))
        for name in ("report.json","custody.json"):
            roles.append(("collector-"+name,str(root/"qualification"/name)))
    roles.extend([
        ("complete-source-report",str(source/"source-report.json")),
        ("complete-original35-source-report",str(source/"optimizer-source-controls/source-report.json")),
        ("complete-original32-boundary-report",str(source/"boundary-source-controls/report.json")),
        ("complete-source-stdout",str(root/"source.stdout"))])
    compile_scope=args.compile_scope.absolute()
    assert compile_scope.resolve(strict=False)==compile_scope and not compile_scope.is_symlink()
    roles.extend([
        ("current-source-compile-receipt",str(compile_scope/"complete-source-compile.json")),
        ("current-source-compile-stderr",str(compile_scope/"compile.stderr")),
        ("current-source-compile-stdout",str(compile_scope/"compile.stdout")),
        ("current-source-compile-launch",str(compile_scope/"compile-launch.json"))])
    assert len({role for role,path in roles})==len(roles)
    index=emit_complete_or_index(root,roles,sys.stdout.buffer)
    save(output/"emission-index.json",
         (json.dumps(index,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())

if __name__=="__main__":
    main()
