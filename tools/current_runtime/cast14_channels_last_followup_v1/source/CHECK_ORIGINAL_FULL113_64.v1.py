#!/usr/bin/env python3
"""Original full113/full64 source check and exact imported-call census; no native execution."""
import hashlib,json,os,resource,signal,time,traceback,types
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1")
RESULT=ROOT/"source-result-v1";OUT=ROOT/"source-gate-v1"
EXPECTED_ENTRY={"bytes":11421,"git_blob_sha":"6132834ad2501cf6c5f56b519bc5a9249930f069","sha256":"c6ee331bc0f9aae5f91c448981c320d96937279866abfe866540d3c6d0119211"}
EXPECTED_PROFILE={"bytes":22680,"git_blob_sha":"590bacac52b99ef775377f438f98b165bed232fa","sha256":"24e79f711ce948568e66f79575d58560a0533d14ecf828bf319f0ca9c62acf46"}
EXPECTED_RUNTIME={"bytes":16383943,"git_blob_sha":"30b5c18222d93f90cd013b57e33e91bb6783864c","sha256":"c8e33ae470b9c0848c16416653b07fe820eb89e93fdd1cb34fdff1d8bfb24dd1"}
EXPECTED_COUNTS={"blocks":45667,"functions":4711,"instructions":216936,"units_planned":64}
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
began=time.monotonic();cpu=time.process_time()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete exclusive output")
 need(p.read_bytes()==b,"full report readback")
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
need(not OUT.exists(),"fresh source gate identity");OUT.mkdir()
report=dict(schema="heptatorch.cast14-channels-last.original113-64-source-gate.v1",status="STARTED",original_limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),native_VM_Torch_executed=False)
rc=1
try:
 need(os.nice(0)==19,"original nice19")
 ep=RESULT/"ENTRY.py";raw=ep.read_bytes();need(pin(raw)==EXPECTED_ENTRY,"fixed full ENTRY")
 E=types.ModuleType("_original_complete_entry");E.__file__=str(ep);exec(compile(raw,str(ep),"exec"),E.__dict__)
 need(E.EXPECTED_PROFILE=={k:EXPECTED_PROFILE[k]for k in("bytes","sha256")},"candidate profile binding")
 before,version=E.read(ep,EXPECTED_ENTRY);c=E.load(RESULT/"package")
 need(len(c["data"])==113 and pin(c["data"]["PROFILE.json"])==EXPECTED_PROFILE,"exact whole113 candidate")
 need(pin(c["data"]["source82/tools/current_runtime/source/runtime.hepta"])==EXPECTED_RUNTIME,"complete candidate runtime")
 original=E.check(c);need(original["status"]=="PASS_COMPLETE110_SOURCE_ONLY","original full64/source gate")
 need(c["profile"]["source_counts"]==EXPECTED_COUNTS,"fixed4711 source population")
 put(OUT/"ORIGINAL_SOURCE_REPORT.json",enc(original))
 manifest=E.parse(c["data"][c["profile"]["source_manifest"]]);B=c["builder"];rows=[]
 for item in manifest["units"]:
  name="source82/tools/current_runtime/source/"+item["path"];source=c["data"][name];parsed=B.parse_source(source,unit=True)
  calls=[t.decode("ascii")for t in B.CALL.findall(source)]
  rows.append(dict(name=item["name"],path=name,source=pin(source),defined=parsed["functions"],declarations=len(parsed["signatures"]),blocks=parsed["blocks"],instructions=parsed["instructions"],imported_functions=len(parsed["imports"]),all_call_instructions=len(calls),imported_call_instructions=sum(t in parsed["imports"]for t in calls)))
 need(len(rows)==64,"all64 original unit census");E.recheck(c)
 after,av=E.read(ep,EXPECTED_ENTRY);need(after==before and av==version,"whole ENTRY unchanged")
 used=time.process_time()-cpu;wall=time.monotonic()-began;need(used<=10 and wall<=15,"actual original source budget")
 report.update(status="PASS_ORIGINAL_FULL113_FULL64_SOURCE_ONLY",ENTRY=pin(raw),PROFILE=EXPECTED_PROFILE,runtime=EXPECTED_RUNTIME,source_counts=EXPECTED_COUNTS,original_source_report=pin(enc(original)),all64_units=rows,all64_imported_call_instructions=sum(r["imported_call_instructions"]for r in rows),all64_call_instructions=sum(r["all_call_instructions"]for r in rows),all_input_versions={p:[str(x)for x in v]for p,v in c["versions"].items()},all_inputs_after_equal=True,all14_limits=c["profile"]["original14_limits"],CPU_seconds=used,wall_seconds=wall,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 rc=0
except BaseException:report.update(status="FAIL_SOURCE_ONLY",error=traceback.format_exc(),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-began)
signal.alarm(0);put(OUT/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","source_counts","all64_imported_call_instructions","CPU_seconds","wall_seconds","maxrss_kib","error")},sort_keys=True),flush=True);raise SystemExit(rc)
