import hashlib,json,resource,signal,time,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
root=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/lowp-clone-public-gradfn-v1")
result=root/"result-on-D29-v1";out=root/"original-source-gate-v1";out.mkdir()
started=time.monotonic();cpu=time.process_time()
entry=(result/"ENTRY.py").read_bytes()
assert len(entry)==11421 and hashlib.sha256(entry).hexdigest()=="0f79d6e5e608d287af838ac6d8c252354ccddbeb40ea01ebd2d547e6c4a54d50"
E=types.ModuleType("fixed_original_ENTRY");E.__file__=str(result/"ENTRY.py");exec(compile(entry,E.__file__,"exec"),E.__dict__)
c=E.load(result/"package");r=E.check(c)
assert r["status"]=="PASS_COMPLETE110_SOURCE_ONLY" and r["all_inputs_unchanged"] is True
assert r["source"]["functions"]==4727 and r["source"]["blocks"]==45805 and r["source"]["instructions"]==217598 and r["source"]["units_planned"]==64
report={"schema":"heptatorch.lowp-clone-public-gradfn.D29.original10CPU-source-gate.v1","status":"PASS_ORIGINAL_COMPLETE113_SOURCE_GATE","original_report":r,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-started,"maxrss_KiB":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"limits":{"cpu_seconds":10,"worker_wall_seconds":15,"outer_wall_seconds":20,"address_space_bytes":268435456},"original_ENTRY_complete_body_unchanged_except_PROFILE_pin":True,"native_tools_executed":False,"model_executed":False}
assert report["CPU_seconds"]<=10 and report["wall_seconds"]<=15
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
p=out/"REPORT.json"
with p.open("xb")as f:assert f.write(raw)==len(raw)
assert p.read_bytes()==raw
print(json.dumps({"status":report["status"],"CPU_seconds":report["CPU_seconds"],"wall_seconds":report["wall_seconds"],"maxrss_KiB":report["maxrss_KiB"],"report_bytes":len(raw),"report_sha256":hashlib.sha256(raw).hexdigest()}))
