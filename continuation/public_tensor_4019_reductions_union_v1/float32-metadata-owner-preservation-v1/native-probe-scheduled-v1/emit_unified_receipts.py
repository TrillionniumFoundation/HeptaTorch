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

PREFIX="PUBLIC4019-OWNER"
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


ROLES=json.loads(r'''{"source":[["public-probe-source-gate","public-probe-source-gate/source-gate-report.json"],["public-probe-source-stdout","public-probe-source-gate.stdout"],["public-probe-source-stderr","public-probe-source-gate.stderr"],["bounded-scheduler-source","bounded-scheduler-source/report.json"],["bounded-scheduler-source-stdout","bounded-scheduler-source.stdout"],["bounded-scheduler-source-stderr","bounded-scheduler-source.stderr"],["scheduled-bindings-source","scheduled-binding-source/source-report.json"],["scheduled-bindings-source-stdout","scheduled-binding-source.stdout"],["scheduled-bindings-source-stderr","scheduled-binding-source.stderr"],["source-stage","source-stage-completion.json"],["checkout","complete-checkout-readback.json"],["source-activation","source-activation/report.json"],["Owner-SOURCE","owner-pipeline-source/owner-controls/source-report.json"],["Owner-SOURCE-stderr","owner-pipeline-source/owner-stderr.txt"],["pipeline-SOURCE","owner-pipeline-source/controls/source-report.json"],["pipeline-SOURCE-stderr","owner-pipeline-source/stderr.txt"],["pipeline-gate","owner-pipeline-source/source-summary.json"],["collector-SOURCE","collector-source/checked-source-report.json"],["collector-SOURCE-stderr","collector-source/checker.stderr"],["collector-SOURCE-readback","collector-source/source-gate-summary.json"],["canonical-SOURCE","reduction-collectors-source/public-source/controls/source-controls-report.json"],["readback-SOURCE","join-source/owner-bindings.json"],["reduction-readback-SOURCE","join-source/reductions.json"],["unified-readback-SOURCE","join-source/unified.json"],["readback-SOURCE-stderr","join-source.stderr"],["diagnostic-SOURCE","diagnostic-source/controls/source-report.json"],["diagnostic-SOURCE-stderr","diagnostic-source/source.stderr"],["diagnostic-producer-join","diagnostic-source/current-producer-bindings.json"],["core_mean-SOURCE-process-stderr","mean/source-process/runner.stderr"],["core_typed-SOURCE-process-stderr","typed/source-process/runner.stderr"],["public_mean-SOURCE-process-stderr","public-collectors-source/mean/source-process/runner.stderr"],["public_interfaces-SOURCE-process-stderr","public-collectors-source/interfaces/source-process/runner.stderr"],["f32-SOURCE-process-stderr","reduction-collectors-source/f32/source-process/runner.stderr"],["arg-SOURCE-process-stderr","reduction-collectors-source/arg/source-process/runner.stderr"],["public_source-SOURCE-process-stderr","reduction-collectors-source/public-source/source-process/runner.stderr"],["ancestral-public-SOURCE","public-probe-ancestry-source/controls/source-controls-report.json"],["ancestral-public-SOURCE-process-stderr","public-probe-ancestry-source/source-process/runner.stderr"],["ancestral-public-canonical-SOURCE","public-probe-ancestry-source/canonical-source-gate.json"],["ancestral-public-probe-source-gate","public-probe-ancestry-source/source-gate/source-gate-report.json"],["ancestral-public-probe-source-stdout","public-probe-ancestry-source-gate.stdout"],["ancestral-public-probe-source-stderr","public-probe-ancestry-source-gate.stderr"],["current-public-canonical-SOURCE","reduction-collectors-source/public-source/canonical-source-gate.json"],["float32-hook-SOURCE","float32-regression-source/source-report.json"],["float32-hook-SOURCE-entered","float32-regression-source/entered.json"],["float32-hook-SOURCE-stdout","float32-regression-source.stdout"],["float32-hook-SOURCE-stderr","float32-regression-source.stderr"],["float32-hook-SOURCE-exit","float32-regression-source.exit"],["Owner-predecessor-SOURCE","owner-pipeline-source/owner-controls/predecessor-source/source-report.json"]],"native":[["priority-core_mean-comparison-a","mean/qualification/comparison-a.json"],["priority-core_mean-comparison-b","mean/qualification/comparison-b.json"],["priority-public_mean_tensor-comparison-a","public-collectors-source/mean/qualification-tensor/comparison-a.json"],["priority-public_mean_tensor-comparison-b","public-collectors-source/mean/qualification-tensor/comparison-b.json"],["priority-public_mean_functional-comparison-a","public-collectors-source/mean/qualification-functional/comparison-a.json"],["priority-public_mean_functional-comparison-b","public-collectors-source/mean/qualification-functional/comparison-b.json"],["float32-owner-a-child","reduction-collectors-source/arg/qualification/children/native-a/child-report.json"],["float32-owner-a-binding","reduction-collectors-source/arg/qualification/children/native-a/float32-owner-regressions/binding-stage-report.json"],["float32-owner-a-21cases","reduction-collectors-source/arg/qualification/children/native-a/float32-owner-regressions/native-adapter/float32-metadata-regressions/report.json"],["float32-owner-b-child","reduction-collectors-source/arg/qualification/children/native-b/child-report.json"],["float32-owner-b-binding","reduction-collectors-source/arg/qualification/children/native-b/float32-owner-regressions/binding-stage-report.json"],["float32-owner-b-21cases","reduction-collectors-source/arg/qualification/children/native-b/float32-owner-regressions/native-adapter/float32-metadata-regressions/report.json"],["bounded-schedule-plan","collector-schedule/plan.json"],["bounded-schedule-events","collector-schedule/events.tsv"],["bounded-schedule-complete","collector-schedule/complete.json"],["core_mean-collector-stderr","mean/collector-supervision/collector.stderr"],["core_typed-collector-stderr","typed/collector-supervision/collector.stderr"],["public_mean_tensor-collector-stderr","public-collectors-source/mean/supervision-tensor/collector.stderr"],["public_mean_functional-collector-stderr","public-collectors-source/mean/supervision-functional/collector.stderr"],["public_interfaces-collector-stderr","public-collectors-source/interfaces/collector-supervision/collector.stderr"],["f32_mean100-collector-stderr","reduction-collectors-source/f32/collector-supervision/collector.stderr"],["arg164_scalar29-collector-stderr","reduction-collectors-source/arg/collector-supervision/collector.stderr"],["core_mean-torch-runner","mean/qualification/processes/torch/runner.json"],["core_mean-native-a-runner","mean/qualification/processes/native-a/runner.json"],["core_mean-native-b-runner","mean/qualification/processes/native-b/runner.json"],["core_typed-torch-runner","typed/qualification/processes/torch/runner.json"],["core_typed-native-a-runner","typed/qualification/processes/native-a/runner.json"],["core_typed-native-b-runner","typed/qualification/processes/native-b/runner.json"],["public_mean_tensor-torch-runner","public-collectors-source/mean/qualification-tensor/processes/torch/runner.json"],["public_mean_tensor-native-a-runner","public-collectors-source/mean/qualification-tensor/processes/native-a/runner.json"],["public_mean_tensor-native-b-runner","public-collectors-source/mean/qualification-tensor/processes/native-b/runner.json"],["public_mean_functional-torch-runner","public-collectors-source/mean/qualification-functional/processes/torch/runner.json"],["public_mean_functional-native-a-runner","public-collectors-source/mean/qualification-functional/processes/native-a/runner.json"],["public_mean_functional-native-b-runner","public-collectors-source/mean/qualification-functional/processes/native-b/runner.json"],["public_interfaces-torch-runner","public-collectors-source/interfaces/qualification/processes/torch/runner.json"],["public_interfaces-native-a-runner","public-collectors-source/interfaces/qualification/processes/native-a/runner.json"],["public_interfaces-native-b-runner","public-collectors-source/interfaces/qualification/processes/native-b/runner.json"],["f32_mean100-torch-runner","reduction-collectors-source/f32/qualification/processes/torch/runner.json"],["f32_mean100-native-a-runner","reduction-collectors-source/f32/qualification/processes/native-a/runner.json"],["f32_mean100-native-b-runner","reduction-collectors-source/f32/qualification/processes/native-b/runner.json"],["arg164_scalar29-torch-runner","reduction-collectors-source/arg/qualification/processes/torch/runner.json"],["arg164_scalar29-native-a-runner","reduction-collectors-source/arg/qualification/processes/native-a/runner.json"],["arg164_scalar29-native-b-runner","reduction-collectors-source/arg/qualification/processes/native-b/runner.json"],["build-child-stderr","native/build-gate/process/runner.stderr"],["build-gate-stderr","candidate-build.stderr"],["prepare-stderr","candidate-source.stderr"],["unified-joint","unified-qualification.json"],["join-stderr","joint-readback.stderr"],["launch","collector-launch/complete-launch-status.json"],["build-gate","native/build-gate/report.json"],["core-joint","core-joint-qualification.json"],["public-joint","public-collectors-source/public-joint-qualification.json"],["reductions-joint","reduction-collectors-source/reduction-joint-qualification.json"],["core_mean-outer","mean/collector-supervision/outer-receipt.json"],["core_mean-launcher-stderr","collector-launch/core_mean.stderr"],["core_mean-torch-stderr","mean/qualification/processes/torch/runner.stderr"],["core_mean-native-a-stderr","mean/qualification/processes/native-a/runner.stderr"],["core_mean-native-b-stderr","mean/qualification/processes/native-b/runner.stderr"],["core_typed-outer","typed/collector-supervision/outer-receipt.json"],["core_typed-launcher-stderr","collector-launch/core_typed.stderr"],["core_typed-torch-stderr","typed/qualification/processes/torch/runner.stderr"],["core_typed-native-a-stderr","typed/qualification/processes/native-a/runner.stderr"],["core_typed-native-b-stderr","typed/qualification/processes/native-b/runner.stderr"],["public_mean_tensor-outer","public-collectors-source/mean/supervision-tensor/outer-receipt.json"],["public_mean_tensor-launcher-stderr","collector-launch/public_mean_tensor.stderr"],["public_mean_tensor-torch-stderr","public-collectors-source/mean/qualification-tensor/processes/torch/runner.stderr"],["public_mean_tensor-native-a-stderr","public-collectors-source/mean/qualification-tensor/processes/native-a/runner.stderr"],["public_mean_tensor-native-b-stderr","public-collectors-source/mean/qualification-tensor/processes/native-b/runner.stderr"],["public_mean_functional-outer","public-collectors-source/mean/supervision-functional/outer-receipt.json"],["public_mean_functional-launcher-stderr","collector-launch/public_mean_functional.stderr"],["public_mean_functional-torch-stderr","public-collectors-source/mean/qualification-functional/processes/torch/runner.stderr"],["public_mean_functional-native-a-stderr","public-collectors-source/mean/qualification-functional/processes/native-a/runner.stderr"],["public_mean_functional-native-b-stderr","public-collectors-source/mean/qualification-functional/processes/native-b/runner.stderr"],["public_interfaces-outer","public-collectors-source/interfaces/collector-supervision/outer-receipt.json"],["public_interfaces-launcher-stderr","collector-launch/public_interfaces.stderr"],["public_interfaces-torch-stderr","public-collectors-source/interfaces/qualification/processes/torch/runner.stderr"],["public_interfaces-native-a-stderr","public-collectors-source/interfaces/qualification/processes/native-a/runner.stderr"],["public_interfaces-native-b-stderr","public-collectors-source/interfaces/qualification/processes/native-b/runner.stderr"],["f32_mean100-outer","reduction-collectors-source/f32/collector-supervision/outer-receipt.json"],["f32_mean100-launcher-stderr","collector-launch/f32_mean100.stderr"],["f32_mean100-torch-stderr","reduction-collectors-source/f32/qualification/processes/torch/runner.stderr"],["f32_mean100-native-a-stderr","reduction-collectors-source/f32/qualification/processes/native-a/runner.stderr"],["f32_mean100-native-b-stderr","reduction-collectors-source/f32/qualification/processes/native-b/runner.stderr"],["arg164_scalar29-outer","reduction-collectors-source/arg/collector-supervision/outer-receipt.json"],["arg164_scalar29-launcher-stderr","collector-launch/arg164_scalar29.stderr"],["arg164_scalar29-torch-stderr","reduction-collectors-source/arg/qualification/processes/torch/runner.stderr"],["arg164_scalar29-native-a-stderr","reduction-collectors-source/arg/qualification/processes/native-a/runner.stderr"],["arg164_scalar29-native-b-stderr","reduction-collectors-source/arg/qualification/processes/native-b/runner.stderr"],["stopped-diagnostics","stopped-failure-diagnostics/report.json"],["stopped-diagnostic-console-index","stopped-failure-diagnostics/console-index.json"],["stopped-diagnostic-stderr","stopped-failure-diagnostics.stderr"],["stopped-diagnostic-exit","stopped-failure-diagnostics.exit.json"],["complete-arg164_scalar29-stopped-diagnostics","stopped-failure-diagnostics/families/arg164_scalar29.json"],["complete-public_mean_tensor-stopped-diagnostics","stopped-failure-diagnostics/families/public_mean_tensor.json"],["complete-public_mean_functional-stopped-diagnostics","stopped-failure-diagnostics/families/public_mean_functional.json"],["complete-core_mean-stopped-diagnostics","stopped-failure-diagnostics/families/core_mean.json"]]}''')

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
    PREFIX="PUBLIC4019-OWNER-"+args.phase.upper()
    target=directory/(args.phase+"-terminal")
    target.mkdir(exist_ok=False)
    controls(target)
    roles=ROLES[args.phase]+[("emitter-controls",args.phase+"-terminal/emitter-source-controls/report.json")]
    receipt=emit_complete_or_index(directory,roles,sys.stdout.buffer)
    save(target/"bounded-console-index.json",
         (json.dumps(receipt,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())


if __name__=="__main__":
    main()
