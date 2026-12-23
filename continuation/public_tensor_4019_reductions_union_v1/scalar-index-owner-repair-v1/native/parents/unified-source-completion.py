import hashlib,json,os
from pathlib import Path
root=Path(os.environ["UNION_SCOPE"])
fixed=[
("complete-checkout-readback.json","PASS_BOTH_COMPLETE_CHECKOUTS_AND_ALL_CURRENT_SOURCE_COMPILES_ONLY"),
("source-activation/report.json","PASS_FIXED_SOURCE_EVIDENCE_BOUND_FRESH_NATIVE_GATES_STILL_REQUIRED"),
("core-source-stage-completion.json","PASS_ACTUAL_SOURCE_BEFORE_ANY_HIA_COMPILER_ONLY"),
("public-collectors-source/checked-source-report.json","PASS_ACTUAL_TWO_PUBLIC_COLLECTORS_CPYTHON_SOURCE_ONLY"),
("reduction-collectors-source/checked-source-report.json","PASS_ACTUAL_REDUCTION_COLLECTORS_CPYTHON_SOURCE_ONLY"),
("join-source/reductions.json","PASS_ACTUAL_CPYTHON_CLOSED_READBACK_SOURCE_ONLY"),
("join-source/unified.json","PASS_ACTUAL_CPYTHON_UNIFIED_READBACK_SOURCE_ONLY")]
reports=[]
for name,status in fixed:
    path=root/name
    before=path.stat()
    raw=path.read_bytes()
    after=path.stat()
    fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
    assert path.resolve(strict=True)==path and not path.is_symlink()
    assert len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in fields)
    value=json.loads(raw)
    assert value["status"]==status
    if "actual_CPython" in value:
        assert value["actual_CPython"] is True
    for key in ("primary_present","actual_native","actual_Torch","HIA_compiler_executed","native_executed","Torch_executed","actual_native_in_join","actual_Torch_in_join","actual_HIA_compiler_in_join","actual_HIA_compiler","full_PyTorch_qualification"):
        if key in value:
            assert value[key] is False
    for key in ("complete_retention_errors","complete_cleanup_errors"):
        if key in value:
            assert value[key]==[]
    reports.append(dict(path=str(path),status=status,bytes=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()))
result=dict(schema="heptatorch.public4019-unified-native.complete-source-stage.v1",
    status="PASS_ALL_CURRENT_SOURCE_GATES_BEFORE_ANY_HIA_COMPILER",
    complete_reports=reports,complete_collector_invocations=7,complete_finite_suite_families=7,
    actual_CPython=True,HIA_compiler_executed=False,native_executed=False,Torch_executed=False,
    full_PyTorch_qualification=False,source_scope_only=True,historical_PASS_transferred=False)
raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
path=root/"source-stage-completion.json"
with path.open("xb") as stream:
    assert stream.write(raw)==len(raw)
assert path.read_bytes()==raw
print(result["status"],flush=True)
