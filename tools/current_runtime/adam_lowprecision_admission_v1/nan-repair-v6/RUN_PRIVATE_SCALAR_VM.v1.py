#!/usr/bin/env python3
"""One pure scalar original-VM checker; true pipe EOF and bounded cleanup."""
import hashlib,importlib.util,json,os,sys,time
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
p=BASE/"PROC_EXIT_PIPE_SUPERVISOR.v2.py";pb=p.read_bytes()
assert (len(pb),hashlib.sha256(pb).hexdigest())==(15402,"803b353a1b3f3c443d8bc34b84a96de18e7ada0697a5a3d6551d0c2af6bbb739")
s=importlib.util.spec_from_file_location("original_supervisor",p);S=importlib.util.module_from_spec(s);s.loader.exec_module(S)
worker=BASE/"nan-repair-v6/CHECK_PRIVATE_SCALAR_VM.v1.py";wb=worker.read_bytes();assert(len(wb),hashlib.sha256(wb).hexdigest())==(5805,"b09b96d20e3214b9bf6fd6ddafc898cee5dc169e02d1734e388137ce18469440")
out=BASE/"actual-scalar-v6-v1";out.mkdir(exist_ok=False);os.nice(max(0,19-os.nice(0)))
r=S.supervise([sys.executable,"-I","-S","-B",str(worker),"--vm",str(BASE/"prepared-source-v6-v1/frozen/ORIGINAL_SOURCE_VM.py"),"--body",str(BASE/"nan-repair-v6/adam_lowp_half_result_v6.hepta"),"--output",str(out/"result")],out,outer_seconds=20,CPU_seconds=10)
r["whole_control_after_equal"]=worker.read_bytes()==wb and p.read_bytes()==pb
rp=out/"result/REPORT.json";r["whole_report_present"]=rp.is_file()
if rp.is_file():
 rb=rp.read_bytes();r["report"]=pin(rb);j=json.loads(rb);r["worker_status"]=j["status"]
r["status"]="PASS_PURE_SCALAR_VM_AND_ORIGINAL_TERMINAL" if r["protocol_pass"] and r["whole_control_after_equal"] and r.get("worker_status")=="PASS_PURE_SCALAR_ORIGINAL_VM_BOUNDARIES" else "FAIL"
with(out/"TERMINAL.json").open("x")as f:json.dump(r,f,sort_keys=True,indent=2);f.write("\n")
print(json.dumps({k:r.get(k)for k in("status","exit_code","elapsed_seconds","actual_child_CPU_seconds","stdout_EOF","stderr_EOF","cleanup_complete")}),flush=True)
raise SystemExit(0 if r["status"].startswith("PASS")else 1)
