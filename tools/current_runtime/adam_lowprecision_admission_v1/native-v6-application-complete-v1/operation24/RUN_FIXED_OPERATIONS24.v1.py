#!/usr/bin/env python3
"""One new lawful fixed-Torch intermediate reference under original90/120/150/2GiB."""
import hashlib,importlib.util,json,os,sys,time
from pathlib import Path
BASE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete original terminal")
 need(p.read_bytes()==b,"whole terminal readback")
sp=BASE/"PROC_EXIT_PIPE_SUPERVISOR.v3.py";sb=sp.read_bytes();need((len(sb),pin(sb)["sha256"])==(15445,"26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0"),"whole exact supervised exit-race repair")
wp=BASE/"REFERENCE_FIXED_OPERATIONS24.v1.py";wb=wp.read_bytes();need((len(wb),pin(wb)["sha256"])==(5920,"dfa2b172ebc6ee9fa86d80f9ef530998495502a2281a29fc3bbdd5facc6be59f"),"whole declared worker")
pp=BASE/"PREDECLARED_FIXED_OPERATIONS24.json";pb=pp.read_bytes();need((len(pb),pin(pb)["sha256"])==(35638,"859608fd16bc74da4273de08d850755c0e5e4d7cd819d957af966a61813e7bc2"),"whole declared cases")
s=importlib.util.spec_from_file_location("original_budget_supervisor_v3",sp);S=importlib.util.module_from_spec(s);s.loader.exec_module(S)
need(S.LIMITS==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),"all original resource limits")
out=BASE/"actual-operation-reference24-v1";out.mkdir(exist_ok=False);os.nice(max(0,19-os.nice(0)));start=time.monotonic()
r=S.supervise([sys.executable,"-I","-B",str(wp),"--site","/workspace/library-files/heptatorch-execution-cp175/precision/lowprecision-rankn-sgd-v5/reference-download/site-v2","--manifest","/workspace/library-files/heptatorch-execution-cp175/precision/lowprecision-rankn-sgd-v5/actual-reference-audit-v3/result/INSTALLED_SITE_MANIFEST.json","--plan",str(pp),"--output",str(out/"result")],out,outer_seconds=150,CPU_seconds=90)
r["whole_control_after_equal"]=sp.read_bytes()==sb and wp.read_bytes()==wb and pp.read_bytes()==pb
rp=out/"result/REPORT.json";r["whole_report_present"]=rp.is_file()
if rp.is_file():
 rb=rp.read_bytes();r["report"]=pin(rb);j=json.loads(rb);r["worker_status"]=j["status"];r["completed_cases"]=j["completed_cases"]
r["complete_final_readback_elapsed_seconds"]=time.monotonic()-start
r["status"]="PASS_COMPLETE_FIXED_OPERATIONS24_AND_ORIGINAL_TERMINAL" if r["protocol_pass"] and r["whole_control_after_equal"] and r.get("worker_status")=="PASS_ACTUAL_FIXED_TORCH_ALL24_INTERMEDIATE_OPERATIONS"and r.get("completed_cases")==24 and r["complete_final_readback_elapsed_seconds"]<=150 else"FAIL"
r["source_VM_or_native_HIA_executed"]=False;r["original_optimizer12_32_runs_reclassified"]=False
put(out/"TERMINAL.json",enc(r));print(json.dumps({k:r.get(k)for k in("status","exit_code","elapsed_seconds","actual_child_CPU_seconds","stdout_EOF","stderr_EOF","cleanup_complete","worker_status","completed_cases")}),flush=True)
raise SystemExit(0 if r["status"].startswith("PASS_")else 1)
