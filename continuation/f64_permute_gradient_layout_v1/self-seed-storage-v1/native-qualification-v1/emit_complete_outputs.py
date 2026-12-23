#!/usr/bin/env python3
"""Bounded complete-file console emission after the owned-leaf collectors have stopped."""
import argparse
import base64
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import traceback

PREFIX="OWNED_LEAF"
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

def stopped_comparison(path, output):
    if not path.exists() and not path.is_symlink():
        return
    unused,fact=read_complete(path)
    if fact["identity"]["bytes"]>64*1024*1024:
        result=dict(schema="heptatorch.permute-version.owned-leaf.stopped-comparison-diagnostic.v1",
            status="COMPLETE_ORIGINAL_RETAINED_INDEX_ONLY",original_complete_file=fact,
            complete_comparison_rows_selected=False,numerical_qualification_granted=False)
    else:
        with path.open("rb") as stream:
            raw=stream.read(fact["identity"]["bytes"]+1)
        assert len(raw)==fact["identity"]["bytes"]
        assert hashlib.sha256(raw).hexdigest()==fact["identity"]["sha256"]
        assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==fact["identity"]["blob_sha"]
        assert read_complete(path)[1]==fact
        value=json.loads(raw)
        keys=("schema","status","primary_present","original_semantic_verdict",
              "strict_cross_backend_comparison_performed","native_numeric_qualification",
              "full_PyTorch_qualification","complete_comparison_census","complete_comparisons",
              "complete_validation_errors","complete_retention_errors","complete_primary",
              "reference_constructor_contract","field_contract")
        result=dict(schema="heptatorch.permute-version.owned-leaf.stopped-comparison-diagnostic.v1",
            status="COMPLETE_ORIGINAL_COMPARISON_FIELDS_RETAINED",
            original_complete_file=fact,original_fields={key:value[key] for key in keys if key in value},
            absent_original_fields=[key for key in keys if key not in value],
            complete_comparison_rows_selected=True,comparator_reexecuted=False,
            numerical_qualification_granted=False)
    save(output/"comparison-original-fields.json",
         (json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--scope",type=Path,required=True)
    parser.add_argument("--source-scope",type=Path,required=True)
    parser.add_argument("--source-only",action="store_true")
    parser.add_argument("--candidate-source-scope",type=Path,required=True)
    parser.add_argument("--binding-source-scope",type=Path,required=True)
    args=parser.parse_args()
    source=args.source_scope.absolute()
    scope=args.scope.absolute()
    source.mkdir(parents=True,exist_ok=True)
    assert source.resolve(strict=True)==source and not source.is_symlink()
    assert scope.resolve()==scope and not scope.is_symlink()
    output=source/"post-stop-evidence"
    output.mkdir(mode=0o700,exist_ok=False)
    controls(output)
    candidate=args.candidate_source_scope.absolute()
    bindings=args.binding_source_scope.absolute()
    assert candidate.resolve()==candidate and not candidate.is_symlink()
    assert bindings.resolve()==bindings and not bindings.is_symlink()
    roles=[
        ("self-seed-current-source-report",str(candidate/"checked/source-report.json")),
        ("self-seed-current-source-stderr",str(candidate/"source.stderr")),
        ("self-seed-current-source-stdout",str(candidate/"source.stdout")),
        ("self-seed-current-source-exit",str(candidate/"source.exitcode")),
        ("self-seed-aggregate-boundary-controls",str(candidate/"checked/aggregate-boundary-controls.json")),
        ("self-seed-binding-source-report",str(bindings/"checked/source-report.json")),
        ("self-seed-binding-source-stderr",str(bindings/"source.stderr")),
        ("self-seed-binding-source-stdout",str(bindings/"source.stdout")),
        ("self-seed-binding-source-exit",str(bindings/"source.exitcode")),
        ("self-seed-immutable-admission-report",str(bindings/"admission/source-report.json")),
        ("self-seed-immutable-admission-stderr",str(bindings/"admission.stderr")),
        ("self-seed-immutable-admission-stdout",str(bindings/"admission.stdout")),
        ("self-seed-immutable-admission-exit",str(bindings/"admission.exitcode")),
        ("self-seed-complete-checkout-source-report",str(bindings/"checkout-report.json")),
        ("self-seed-complete-checkout-source-stderr",str(bindings/"checkout.stderr")),
        ("self-seed-complete-checkout-source-stdout",str(bindings/"checkout.stdout")),
        ("self-seed-complete-checkout-source-exit",str(bindings/"checkout.exitcode")),
        ("owned-leaf-source-report",str(source/"controls/source-report.json")),
        ("owned-leaf-source-stderr",str(source/"source.stderr")),
        ("owned-leaf-source-stdout",str(source/"source.stdout")),
        ("owned-leaf-source-exit",str(source/"source-exit.json")),
        ("owned-leaf-source-post-stderr",str(source/"source-post.stderr")),
        ("owned-leaf-source-post-stdout",str(source/"source-post.stdout")),
        ("owned-leaf-source-post-exit",str(source/"source-post-exit.json")),
        ("source-emitter-controls",str(source/"controls/emitter-source-controls/report.json")),
        ("post-stop-emitter-controls",str(output/"emitter-source-controls/report.json"))]
    projection_error=None
    if not args.source_only:
        pressure=scope/"seed-alias-pressure"
        try:
            stopped_comparison(pressure/"comparison/comparison-report.json",output)
        except BaseException as caught:
            projection_error=caught
            save(output/"comparison-projection-error.json",
                 (json.dumps(dict(schema="heptatorch.permute-version.owned-leaf.stopped-comparison-error.v1",
                    status="FAIL_ORIGINAL_COMPARISON_FIELD_RETENTION",
                    complete_error=dict(type_module=type(caught).__module__,type=type(caught).__name__,
                        message=str(caught),traceback="".join(traceback.format_exception(caught))),
                    numerical_qualification_granted=False),sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
        roles.append(("complete-original-comparison-fields",str(output/"comparison-original-fields.json")))
        roles.append(("complete-comparison-projection-error",str(output/"comparison-projection-error.json")))
        for label,relative in (
            ("main54","main54-supervision"),
            ("native16","seed-alias-pressure/native-supervision"),
            ("reference16","seed-alias-pressure/reference-supervision")):
            for name in ("outer-receipt.json","outer-top-level-error.json","phase-progress.json",
                         "collector.stderr","collector.stdout"):
                roles.append((label+"-"+name,str(scope/relative/name)))
        for name in ("comparison-status.json","comparison.stderr","comparison.stdout"):
            roles.append(("pressure-"+name,str(pressure/"comparison-supervision"/name)))
        for name in ("comparison-terminal.json","comparison-report.json","field-contract.json"):
            roles.append(("pressure-"+name,str(pressure/"comparison"/name)))
        for name in ("post-validation-status.json","post-validation.stderr","post-validation.stdout"):
            roles.append(("main54-"+name,str(scope/"main54-supervision"/name)))
        roles.extend([
            ("original-main-source-report",str(scope/"source-preflight/source-report.json")),
            ("original-main-source-console",str(scope/"source-preflight.console")),
            ("original-candidate-build-console",str(scope/"candidate-build.console")),
            ("main54-collection",str(scope/"qualification/collection-report.json")),
            ("main54-original-comparison-retention",str(scope/"qualification/original-comparison-retention.json")),
            ("native16-collection",str(pressure/"native/collection-report.json")),
            ("reference16-collection",str(pressure/"reference/report.json")),
            ("native16-source-copy-status",str(scope/"native16-source-copy-status.json")),
            ("native16-source-copy-stderr",str(scope/"native16-source-copy.stderr"))])
        for side in ("torch","native-a","native-b"):
            for name in ("runner.json","runner.stderr","runner.stdout"):
                roles.append(("main54-"+side+"-"+name,str(scope/"qualification/processes"/side/name)))
            roles.append(("main54-"+side+"-child-report",str(scope/"qualification/children"/side/"child-report.json")))
        names=["ordinary_contiguous_transpose_seed","ordinary_identity_seed_storage","mutated_ordinary_identity_seed_version","mutated_noad_view_seed_inverse_layout","mutated_tracked_identity_seed","mutated_tracked_view_seed_inverse_layout","tracked_seed_with_existing_gradient_binding","seed_equals_leaf_identity","existing_leaf_gradient_seed_transpose_overlap","existing_leaf_gradient_seed_identical_layout","clone_parent_permute_mutated_view_seed","retained_root_seed_closed_after_backward","empty_permutation_seed","scalar_seed_equals_leaf","nonleaf_seed_saved_version_remains_stale","repeated_identity_backward_keeps_safe_seed_alias"]
        for backend in ("native","reference"):
            for side in ("a","b"):
                root=pressure/backend
                for name in ("runner.json","runner.stderr","runner.stdout"):
                    roles.append((backend+"16-"+side+"-"+name,str(root/"processes"/side/name)))
                child=root/"children"/side
                for name in (("child-report.json" if backend=="native" else "report.json"),
                             "complete-suite-report.json"):
                    roles.append((backend+"16-"+side+"-"+name,str(child/name)))
                progress=child/("native-adapter/suite-progress.json" if backend=="native" else "suite-progress.json")
                roles.append((backend+"16-"+side+"-suite-progress",str(progress)))
                for ordinal,name in enumerate(names):
                    filename=str(ordinal).zfill(2)+"-"+name+".json"
                    roles.append((backend+"16-"+side+"-case-"+str(ordinal).zfill(2),str(child/"cases"/filename)))
    assert len({role for role,path in roles})==len(roles)
    index=emit_complete_or_index(scope,roles,sys.stdout.buffer)
    save(output/"emission-index.json",(json.dumps(index,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
    if projection_error is not None:
        raise projection_error

if __name__=="__main__":
    main()
