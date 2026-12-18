import base64,gzip,hashlib,json,sys,time,traceback,types
from pathlib import Path
H=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,data):path.write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+"\n")
paths=[H/"command_dispatch.py",H/"command_dispatch_basis.py",H/"command-dispatch-inverse.json",H/"command_routes_basis.py",H/"bounded_guard.py",H/"worker.py"]
source_path=Path("/data/heptatorch-root-joint3335-r136-v1/composed/aggregate.hepta")
canonical_path=Path("/data/heptatorch-original35-3335-prepared-r146-v1/candidate/tools/current_runtime/source/runtime.hepta")
paths.extend([source_path,canonical_path])
before={str(p):pin(p.read_bytes()) for p in paths}
raw=(H/"command_dispatch.py").read_bytes();original=(H/"command_dispatch_basis.py").read_bytes();inverse=json.loads((H/"command-dispatch-inverse.json").read_bytes())
assert pin(raw)==inverse["derived"] and pin(original)==inverse["original"]
restored=raw.decode()
for change in reversed(inverse["edits"]):
 off=change["offset"];assert restored[off:off+len(change["after"])]==change["after"]
 restored=restored[:off]+change["before"]+restored[off+len(change["after"]):]
assert restored.encode()==original
d=types.ModuleType("actual3335_original_dispatch_domains");d.__file__=str(H/"command_dispatch.py");sys.modules[d.__name__]=d
exec(compile(raw,d.__file__,"exec",dont_inherit=True,optimize=0),d.__dict__)
source=source_path.read_bytes();canonical=canonical_path.read_bytes()
assert pin(source)==dict(bytes=10930800,sha256=d.SOURCE) and pin(canonical)==dict(bytes=2664217,sha256=d.CANONICAL)
actual,old=d.functions(source),d.functions(canonical);assert len(actual)==3335 and len(old)==800
basis=d.load(H/"command_routes_basis.py",d.BASIS,"actual3335_original_route_basis")
guard=d.load(H/"bounded_guard.py",d.GUARD,"actual3335_original_readonly_guard")
result=dict(schema="heptatorch.actual3335-original-dispatch-all-component-analysis.r146.v1",status="RUNNING",source=pin(source),canonical=pin(canonical),all_complete_original_proof_components_retained=True,stages=[],native_executed=False,Torch_executed=False,original33_qualified=False,original35_qualified=False)
def stage(name,fn):
 started=time.monotonic();row=dict(name=name,status="FAIL")
 try:row["result"]=fn();row["status"]="PASS_SOURCE_PREDICATE_ONLY"
 except BaseException:row["traceback"]=traceback.format_exc()
 row["seconds"]=time.monotonic()-started;result["stages"].append(row)
 save(H/"report.json",result);print(json.dumps({k:row[k] for k in ("name","status","seconds")},sort_keys=True),flush=True)
def primitives():
 names=("getr","getw","object_address","dptr","so_uget","tensor_dtype","frame_valid")
 assert all(actual[n]==old[n] for n in names)
 return {n:pin(actual[n]) for n in names}
stage("all-original-primitive-bodies",primitives)
stage("retained-whole-body-inverses",lambda:d.retained_bodies(actual,old,basis))
stage("actual-outer-command-prefixes",lambda:d.command_prefixes(actual,guard))
stage("actual-family-tail",lambda:d.command_family_suffix(actual,guard,basis))
stage("actual-frame-family-induction",lambda:d.frame_family_induction(actual,old,guard,basis))
stage("actual-entry",lambda:d.entry_protocol(actual,old,basis))
stage("actual-lookup-original-domain",lambda:d.lookup_domains(actual,old,guard))
stage("actual-command-argument",lambda:d.command_argument_domain(actual,old,basis))
stage("original-predicate-delegations",lambda:basis.predicate_routes(actual))
stage("original-to-command-delegations",lambda:basis.to_command_routes(actual["to_command"],old["to_command"]))
stage("original-logical-dispatch",lambda:basis.logical_previous_route(actual,old))
stage("original-owner-offset",lambda:basis.original_owner_offset_path(actual,old))
stage("original-resource-binary",lambda:basis.resource_binary_path(actual,old))
assert {str(p):pin(p.read_bytes()) for p in paths}==before
result["whole_input_before_after"]=before;result["all_source_inputs_unchanged"]=True
failures=[r["name"] for r in result["stages"] if r["status"]!="PASS_SOURCE_PREDICATE_ONLY"]
result["failures"]=failures;result["status"]="FAIL_ACTUAL_SOURCE_DOMAIN_RETAINED" if failures else "PASS_ALL_ORIGINAL_DISPATCH_COMPONENTS_SOURCE_ONLY"
save(H/"report.json",result)
full=(H/"report.json").read_bytes();packed=gzip.compress(full,compresslevel=9,mtime=0);transport=base64.b64encode(packed)+b"\n"
(H/"report.json.gz.base64").write_bytes(transport)
summary=dict(status=result["status"],stages=len(result["stages"]),passed=len(result["stages"])-len(failures),failed=len(failures),failures=failures,report=pin(full),gzip=pin(packed),transport=pin(transport),native_executed=False,Torch_executed=False,original33_qualified=False,original35_qualified=False)
save(H/"summary.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
raise SystemExit(int(bool(failures)))
