import hashlib, json, os, stat
from pathlib import Path
PINS = json.loads("{\"public\":{\"path\":\"tools/public_tensor_training_f64_mse_reductions_v1/contract.json\",\"blob_sha\":\"750ed09df79633af9c49f040503ddd06aaabe7ca\",\"bytes\":122217,\"sha256\":\"221704c1ccbbd6016dc6133a61f5bd88a4b882dc7d3921377c6050a1b3205e81\"},\"scalar\":{\"path\":\"tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json\",\"blob_sha\":\"af06b379180c595bba46135a914892cc401905b0\",\"bytes\":11083,\"sha256\":\"bbe12d352723596e2439c67efc79a4c466184ac7ca4c331f5e5da07346d2ceac\"},\"diagnostic\":{\"path\":\"tools/public_tensor_permute_native_v1/execution.json\",\"blob_sha\":\"46dfed708bfcdfb63263e6d6295d8853f8cb6771\",\"bytes\":10598,\"sha256\":\"51d1790888c95ff3cbf647b79593ded3e9739d2f57ef70ce520d97718d2bfbb6\"},\"source_checker\":{\"path\":\"tests/public_tensor_permute_native_v1/check_execution_source.py\",\"blob_sha\":\"2e8a7f418d42383eb91b536f805729ed30ba516b\",\"bytes\":9743,\"sha256\":\"7a896cd010d9bf792c24cd861e85a7ac2ec8a15ef06f117ae0f4637272a548a7\"}}")
def unique(pairs):
    result={}
    for key,value in pairs:
        if key in result:
            raise ValueError("duplicate whole SOURCE key: "+key)
        result[key]=value
    return result
def invalid(value):
    raise ValueError("nonfinite whole SOURCE constant: "+value)
def whole(path,pin=None):
    path=Path(path)
    before=path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink==1
    with path.open("rb") as f:
        opened=os.fstat(f.fileno())
        raw=f.read()
        closed=os.fstat(f.fileno())
    after=path.lstat()
    fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    assert all(tuple(getattr(x,k) for k in fields)==tuple(getattr(before,k) for k in fields)
               for x in (opened,closed,after))
    assert len(raw)==before.st_size
    identity=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())
    if pin is not None:
        assert identity=={k:pin[k] for k in ("bytes","sha256","blob_sha")}
    return json.loads(raw.decode("utf-8","strict"),object_pairs_hook=unique,parse_constant=invalid),identity
P,_=whole(PINS["public"]["path"],PINS["public"])
E,_=whole(PINS["scalar"]["path"],PINS["scalar"])
D,_=whole(PINS["diagnostic"]["path"],PINS["diagnostic"])
report,fact=whole("build/permute27-execution-source/report.json")
assert report["schema"]=="heptatorch.permute.fixed27.actual-source-preflight.v1"
assert report["status"]=="PASS_ACTUAL_CPYTHON_PERMUTE27_SOURCE_LOADERS_ONLY"
assert report["actual_CPython"] is True and report["actual_native"] is False
assert report["actual_Torch"] is False and report["Owner_constructed"] is False
assert report["numeric_qualification"] is False and report["included_in_core61"] is False
assert report["complete_failures"]==report["secondary"]==report["rejected_execution_events"]==[]
assert report["complete_public_installation_contract"]==P
assert report["complete_parent_scalar_execution"]==E
assert report["complete_diagnostic_declaration"]==D
assert D["public_installation_contract"]==PINS["public"]
assert D["parent_scalar_execution"]==PINS["scalar"]
assert D["counts"]==json.loads("{\"reference_cases\":27,\"native_per_cold\":27,\"comparisons\":54,\"processes\":3,\"permute_calls_per_cold\":30,\"as_strided_calls_per_cold\":4,\"clone_calls_per_cold\":1,\"backward_calls_per_cold\":19,\"retain_calls_per_cold\":24,\"mutations_per_cold\":1,\"expected_refusals_per_cold\":5}")
assert D["numeric_qualified"] is False and D["full_PyTorch_qualified"] is False
assert D["old_image_qualification_transferred"] is False and D["process_seconds"]==600
rows=report["complete_contexts"]
assert report["complete_context_count"]==len(rows)==2
assert [r["branch"] for r in rows]==["native_source","reference_source"]
assert [r["reference_source_branch"] for r in rows]==[False,True]
assert all(r["phase"]=="COMPLETE_REAL_SOURCE_LOADERS_ONLY"
    and r["complete_public_return"]==P and r["complete_execution_return"]==E
    and r["complete_diagnostic_return"]==D and r["worker"]==D["production_files"]["worker"]
    and r["actual_native"] is False and r["actual_Torch"] is False
    and r["numeric_qualification"] is False and r["complete_input_recheck"]
    for r in rows)
assert report["complete_outer_input_recheck"]
print("COMPLETE_FIXED27_SOURCE_OBSERVATION "+json.dumps(dict(
    status="PASS_ACTUAL_CPYTHON_FIXED27_COMPLETE_SOURCE_BINDING",
    report=fact,contexts=2,source_publication=D["source_publication_commit"],
    candidate_source=D["candidate_source"],counts=D["counts"],
    actual_native=False,actual_Torch=False,numeric_qualification=False),
    sort_keys=True,allow_nan=False),flush=True)
