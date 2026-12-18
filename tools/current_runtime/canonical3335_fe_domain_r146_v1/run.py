import hashlib,json,sys,types
from pathlib import Path
H=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")
raw=(H/"fe_domain.py").read_bytes();basis=(H/"fe_domain_basis.py").read_bytes();inverse=json.loads((H/"fe-domain-inverse.json").read_bytes())
assert pin(raw)==inverse["derived"] and pin(basis)==inverse["original"]
restored=raw.decode()
for edit in reversed(inverse["edits"]):
 offset=edit["offset"];assert restored[offset:offset+len(edit["after"])]==edit["after"]
 restored=restored[:offset]+edit["before"]+restored[offset+len(edit["after"]):]
assert restored.encode()==basis
process=(H/"process.py").read_bytes();assert pin(process)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
p=types.ModuleType("original_fe_domain_supervisor_r146");p.__file__=str(H/"process.py");sys.modules[p.__name__]=p;exec(compile(process,p.__file__,"exec",dont_inherit=True,optimize=0),p.__dict__)
argv=["/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/private/bin/python3.12","-I","-S","-B",str(H/"fe_domain.py"),"--source","/data/heptatorch-root-joint3335-r136-v1/composed/aggregate.hepta","--canonical","/data/heptatorch-original35-3335-prepared-r141-v1/candidate/tools/current_runtime/source/runtime.hepta","--support","/data/heptatorch-original35-3335-prepared-r141-v1/candidate/tools/current_runtime/source/units/rng03.hepta","--contract","/data/heptatorch-original35-3335-prepared-r141-v1/candidate/tools/current_runtime/half_addsub_fe_owner_contract.json","--tombstone","/data/heptatorch-original35-3335-prepared-r141-v1/candidate/tools/current_runtime/half_addsub_fe_tombstone_contract.json","--output",str(H/"report.json")]
save(H/"child-request.json",dict(argv=argv,cwd=str(H),timeout_seconds=600))
(H/"process").mkdir()
result=p.execute(argv,H/"process",600,cwd=H,mirror_stderr=True);save(H/"terminal.json",result)
ok=result["started"] is True and result["exit_code"]==0 and result["stdout_EOF"] is True and result["stderr_EOF"] is True and result["stderr_bytes"]==0 and not any(result.get(k) for k in ("timed_out","forced_cleanup","execution_error","cleanup_errors","running_descendants_after_cleanup"))
summary=dict(status="PASS_FE3335_ORIGINAL99_SOURCE_DOMAIN_ONLY" if ok else "FAIL_FE3335_ORIGINAL99_SOURCE_DOMAIN_RETAINED",whole_original_source_inverse_exact=True,native_executed=False,Torch_executed=False,original33_qualified=False,original35_qualified=False,terminal=pin((H/"terminal.json").read_bytes()))
if (H/"report.json").is_file():
 full=(H/"report.json").read_bytes();report=json.loads(full);summary["report"]=pin(full)
 summary["actual_functions"]=report["actual_functions"];summary["selected_functions"]=report["selected_functions"];summary["guard_cases"]=report["actual_FE_domain"]["complete_guard_cases"];summary["completed_leaves"]=report["actual_FE_domain"]["total_completed_leaves"]
 import base64,gzip
 packed=gzip.compress(full,compresslevel=9,mtime=0);(H/"report.json.gz.base64").write_text(base64.b64encode(packed).decode()+"\n");summary["gzip"]=pin(packed);summary["transport"]=pin((H/"report.json.gz.base64").read_bytes())
save(H/"summary.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
raise SystemExit(0 if ok else 1)
