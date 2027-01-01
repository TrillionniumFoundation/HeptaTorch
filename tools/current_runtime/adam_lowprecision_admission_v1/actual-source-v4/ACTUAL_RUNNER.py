#!/usr/bin/env python3
"""One new full113 source-only identity with original60CPU/90wall/2GiB and real pipes."""
import argparse,ast,hashlib,importlib.util,json,os,sys,time,traceback
from pathlib import Path
WORKER=(19916,"e904c7dc2ab4e673dcc60d169b5427a043ed4d950f3721a6308b13d8fdc48567")
SUPERVISOR=(15402,"803b353a1b3f3c443d8bc34b84a96de18e7ada0697a5a3d6551d0c2af6bbb739")
FROZEN={"PATCH.json":(435042,"b34c9c36b762c2ecc442b54b8d68c9bc2b41133e5de7e5b340af1f2fdf2a790d"),"ORIGINAL_SOURCE_VM.py":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),"PREPARE_METADATA_CACHE.v2.py":(14212,"04975914cdf7c81a70add5de3073a7ea48ecd352a8fcc4bc1a16c7490f746c93")}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def fixed(p,w):
 b=p.read_bytes();need((len(b),pin(b)["sha256"])==w,"whole fixed input "+str(p));return b
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only result")
 need(p.read_bytes()==b,"whole result readback")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("package","supervisor","output"):ap.add_argument("--"+k,type=Path,required=True)
 a=ap.parse_args();p=Path(__file__).resolve().parent;worker=p/"PREPARE_COMPLETE113.py";a.output=a.output.resolve();a.output.mkdir(parents=True,exist_ok=False)
 result={"schema":"heptatorch.adam-lowprecision.source-only-terminal.v4","status":"FAIL","native_executed":False,"source_VM_executed":False,"Torch_executed":False,"full_SOURCE_admission":False,"numerical_qualified":False,"aggregate_cgroup_qualification":False,"hard_resource_qualification":False,"retry_count":0}
 try:
  code=fixed(worker,WORKER);hb=fixed(a.supervisor,SUPERVISOR);inputs={str(worker):code,str(a.supervisor):hb}
  ast.parse(code,filename=str(worker));ast.parse(hb,filename=str(a.supervisor))
  for name,w in FROZEN.items():
   q=p/"frozen"/name;inputs[str(q)]=fixed(q,w)
   if name.endswith(".py"):ast.parse(inputs[str(q)],filename=str(q))
  sp=importlib.util.spec_from_file_location("original_pipe_supervisor",a.supervisor);S=importlib.util.module_from_spec(sp);sp.loader.exec_module(S)
  argv=[sys.executable,"-I","-S","-B",str(worker),"--package",str(a.package.resolve(strict=True)),"--frozen",str(p/"frozen"),"--output",str(a.output/"result")]
  request={"schema":"heptatorch.adam-lowprecision.source-only-request.v4","argv":argv,"complete_controls":{n:pin(b)for n,b in inputs.items()},"limits":{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":2147483648,"nice":19},"expected_population":{"functions":4573,"blocks":44648,"instructions":210949,"units_planned":64},"native_executed":False,"source_VM_executed":False,"Torch_executed":False}
  put(a.output/"REQUEST.json",enc(request));os.nice(max(0,19-os.nice(0)));start=time.monotonic()
  terminal=S.supervise(argv,a.output,outer_seconds=90,CPU_seconds=60);result["process"]=terminal
  result["all_control_bytes_after_equal"]=all(Path(n).read_bytes()==b for n,b in inputs.items())
  rp=a.output/"result"/"REPORT.json";result["source_report_pass"]=False
  if rp.is_file():
   rb=rp.read_bytes();r=json.loads(rb);result["source_report"]=pin(rb);result["source_status"]=r.get("status")
   result["candidate_runtime"]=r.get("candidate_runtime");result["candidate_profile"]=r.get("candidate_profile");result["source_counts"]=r.get("source_counts")
   result["source_report_pass"]=(r.get("status")=="PASS_PREPARED_HIA_COMPLETE113_ORIGINAL64_SOURCE_ONLY" and r.get("source_counts")==request["expected_population"] and len(r.get("all113_files",[]))==113 and len(r.get("original14_limits",{}))==14 and r.get("CPU_seconds",61)<=60 and r.get("wall_seconds",91)<90 and r.get("observed_RLIMIT_CPU")==[60,60] and r.get("observed_RLIMIT_AS")==[2147483648,2147483648] and r.get("observed_nice")==19 and r.get("all_original_inputs_unchanged") is True)
  result["complete_readback_wall_seconds"]=time.monotonic()-start
  result["status"]="PASS_COMPLETE113_ORIGINAL64_SOURCE_ONLY_AND_TERMINAL"if terminal["protocol_pass"]and result["source_report_pass"]and result["all_control_bytes_after_equal"]and result["complete_readback_wall_seconds"]<90 else"FAIL"
 except BaseException as e:result["failure"]={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
 put(a.output/"TERMINAL.json",enc(result));print(json.dumps(result,sort_keys=True),flush=True);return 0 if result["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())

