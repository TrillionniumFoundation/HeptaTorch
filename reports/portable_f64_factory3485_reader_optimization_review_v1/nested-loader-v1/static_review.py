"""Independent byte/AST review only; never import or execute the proposed reader."""
import ast
import base64
import hashlib
import json
import stat
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PKG=Path("/dev/shm/heptatorch-noalias-parser-reader-c10d-v1/package-v1")
WORK=PKG.parent
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
LOCK="40e664b9930f570a3871be4d413f50e4fc3f02aea18b4f88df908293a6e80c56"
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def read(path):
    before=path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink==1
    raw=path.read_bytes();after=path.lstat()
    identity={k:getattr(before,k) for k in FIELDS}
    assert identity=={k:getattr(after,k) for k in FIELDS} and len(raw)==before.st_size
    return raw,dict(path=str(path),**pin(raw),mode=stat.S_IMODE(before.st_mode),physical_identity=identity)
def funcs(raw):
    lines=raw.splitlines(keepends=True)
    nodes=[n for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
    assert len(nodes)==len({n.name for n in nodes})
    return {n.name:b"".join(lines[n.lineno-1:n.end_lineno]) for n in nodes}
def spans(raw,edits,offset_key):
    current=raw
    for row in edits:
        before,after=row["before"].encode(),row["after"].encode()
        offset=row[offset_key]
        assert current.count(before)==1 and current[offset:offset+len(before)]==before
        current=current[:offset]+after+current[offset+len(before):]
    restored=current
    for row in reversed(edits):
        before,after=row["before"].encode(),row["after"].encode();offset=row[offset_key]
        assert restored[offset:offset+len(after)]==after
        restored=restored[:offset]+before+restored[offset+len(after):]
    assert restored==raw
    return current

lock_raw,lock_record=read(PKG/"inputs.json")
assert pin(lock_raw)["sha256"]==LOCK
lock=json.loads(lock_raw)
assert len(lock["files"])==47
paths={p.relative_to(PKG).as_posix() for p in PKG.rglob("*") if p.is_file()}
assert paths==set(lock["files"])|{"inputs.json"}
payload,records={}, {"inputs.json":lock_record}
for name,want in lock["files"].items():
    raw,record=read(PKG/name)
    assert record["mode"]==0o644
    assert {k:pin(raw)[k] for k in ("bytes","sha256")}=={k:want[k] for k in ("bytes","sha256")}
    payload[name]=raw;records[name]=record
    if name.endswith(".py"):ast.parse(raw)
parent_lock=json.loads(payload["basis-optimized/inputs.json"])
assert pin(payload["basis-optimized/inputs.json"])["sha256"]=="34fd09cd007312946df78f3cbebd04b3cffc4e680103efdcab0eec2d17d2dc1c"
for name,want in parent_lock["files"].items():
    assert {k:pin(payload["basis-optimized/"+name])[k] for k in ("bytes","sha256")}=={k:want[k] for k in ("bytes","sha256")}
    if name!="optimized_bind.py":assert payload[name]==payload["basis-optimized/"+name]
for prefix,expected in (
    ("parser","3fdf8a3924c424eaface66de3f64082b4acac9d214b0db7d0fbc069b19a9d42d"),
    ("parent-pin","3bb9b1cf10469dc3eef98fa0f03f4cb15f5dadfcfd56c8b25fa45aba20e673f7")):
    assert pin(payload[prefix+"/inputs.json"])["sha256"]==expected
    fixed=json.loads(payload[prefix+"/inputs.json"])
    for name,want in fixed["files"].items():
        assert {k:pin(payload[prefix+"/"+name])[k] for k in ("bytes","sha256")}=={k:want[k] for k in ("bytes","sha256")}
proof=json.loads(payload["consumer-inverse.json"])
old=payload["basis-optimized/optimized_bind.py"]
candidate=spans(old,proof["edits"],"offset")
assert candidate==payload["optimized_bind.py"]
old_functions,new_functions=funcs(old),funcs(candidate)
assert list(old_functions)==list(new_functions)
changed=[name for name in old_functions if old_functions[name]!=new_functions[name]]
assert changed==proof["changed_functions"]==["bootstrap","main"]
for name,row in proof["unchanged_functions"].items():
    assert old_functions[name]==new_functions[name]
    assert {k:pin(old_functions[name])[k] for k in ("bytes","sha256")}==row
original_control_raw,original_control_record=read(WORK/"controls-execution-v1/report.json")
assert len(original_control_raw)==119600 and pin(original_control_raw)["sha256"]=="563fe9f8bf1bb24d0d3fa6a57217718e5876040f64abf1985a896633f129a800"
controls=json.loads(original_control_raw)
assert (controls["accepted_count"],controls["rejected_count"])==(13,19)
rules=json.loads(payload["nested-loader-rules.json"])
assert len(rules)==11
basis_results={}
for accepted in controls["accepted"]:
    if "proof" not in accepted:continue
    q=accepted["proof"];role=q["role"];rule=rules[role]
    raw=payload["basis-nested/"+rule["filename"]]
    assert {k:pin(raw)[k] for k in ("bytes","sha256")}==rule["basis"]==q["original"]
    intermediate=raw
    if q["prior_complete_derivation"] is not None:
        prior=q["prior_complete_derivation"]
        intermediate=spans(raw,prior["edits"],"offset_in_previous")
        assert {k:pin(intermediate)[k] for k in ("bytes","sha256")}==prior["candidate"]
    assert {k:pin(intermediate)[k] for k in ("bytes","sha256")}==q["intermediate"]
    actual=spans(intermediate,q["loader_edits"],"offset")
    assert len(q["loader_edits"])==len(rule["edits"])
    for row,want in zip(q["loader_edits"],rule["edits"]):
        assert row["before"]==want["before"] and row["after"]==want["after"]
        assert row["before"].count("\n")==row["after"].count("\n")==1
    assert {k:pin(actual)[k] for k in ("bytes","sha256")}==q["candidate"]
    a,b=funcs(intermediate),funcs(actual)
    assert list(a)==list(b)
    names=[name for name in a if a[name]!=b[name]]
    assert set(names)==set(rule["changed_functions"])==set(q["changed_definitions"])
    assert intermediate.count(b"\n")==actual.count(b"\n")
    for name,row in q["all_other_definitions"].items():
        assert a[name]==b[name] and {k:pin(a[name])[k] for k in ("bytes","sha256")}==row
    basis_results[role]=dict(original=pin(raw),intermediate=pin(intermediate),candidate=pin(actual),
        changed_definitions=names,all_other_complete_definitions_identical=True,
        exact_single_line_loader_spans=True,whole_forward_and_reverse_bytes_equal=True)
assert set(basis_results)==set(rules)
for name,record in records.items():
    _,after=read(PKG/name)
    assert after==record
_,control_after=read(WORK/"controls-execution-v1/report.json")
assert control_after==original_control_record
result=dict(schema="heptatorch.noalias3485.nested-loader-independent-byte-review.v1",
    status="PASS_INDEPENDENT_READ_ONLY_FIXED_PACKAGE_INVERSE_AND_CLOSURE_COMPARISON",
    inputs_before=records,inputs_after=records,files_count=len(records),
    fixed_package_lock_sha256=LOCK,
    original_controls_record=original_control_record,
    original_controls_status=controls["status"],original_controls_reported_positive=13,
    original_controls_reported_rejected=19,original_controls_rerun=False,
    entry_whole_inverse=dict(original=pin(old),candidate=pin(candidate),
        edit_count=len(proof["edits"]),changed_complete_functions=changed,
        other_complete_functions_identical=True),
    all_eleven_loader_layers=basis_results,
    complete_original_optimized_eight_retained=True,
    complete_parser_v2_eight_retained=True,complete_parent6107_eight_retained=True,
    candidate_reader_imported_or_executed=False,candidate_controls_executed=False,
    native_executed=False,Torch_executed=False,performance_qualified=False)
raw=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
with (ROOT/"static-review.json").open("xb") as stream:stream.write(raw)
(ROOT/"static-review.json").chmod(0o644)
assert (ROOT/"static-review.json").read_bytes()==raw
print(json.dumps(dict(status=result["status"],files_count=len(records),loader_roles=len(basis_results),
                     entry_changed=changed,report=pin(raw)),sort_keys=True))
