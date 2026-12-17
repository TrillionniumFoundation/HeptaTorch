#!/usr/bin/env python3
import gc,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
R=Path("/tmp/heptatorch-rankn3112-r113-normal352-v1")
BUILD=Path("/tmp/heptatorch-root-r113-unified3112-restored/paired/native-first")
PERSIST=Path("/workspace/scratch/26f138161a0c/continuation-r3-r113-retained")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated runner")
 indexraw=(R/"source/source-index.json").read_bytes();need(pin(indexraw)==dict(bytes=2860,sha256="0b339b4d258634a954f11f63a2c72d71b5bb0445b3a8fa0399d45c4691fb44d7"),"complete fixed source20 index")
 index=json.loads(indexraw);inputs={str(R/"source/source-index.json"):pin(indexraw)}
 for n,w in index["files"].items():
  p=R/"source"/n;need(pin(p.read_bytes())==w,"full source "+n);inputs[str(p)]=w
 src=R/"source/basis/process.py";need(pin(src.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"original complete supervisor")
 s=importlib.util.spec_from_file_location("native352_original9586",src);P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
 source_raw=(R/"prepared/source-admission.json").read_bytes();admission=json.loads(source_raw)
 need(admission["status"]=="PASS_WHOLE_NATIVE_AND_PURE_SOURCE_INVERSES_ONLY" and admission["source"]==dict(bytes=10173445,sha256="2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17"),"actual complete source/image admission already passed")
 report=dict(schema="heptatorch.exact3112-floating352.complete-native-pure-suite.v1",status="FAIL",source_admission=pin(source_raw),stages={},inputs=inputs,Torch_executed=False,fixed_Torch_strict_join_executed=False,full_pytorch_rewrite_complete=False)
 def stage(name,command,seconds):
  d=R/"processes"/name;d.mkdir(parents=True,exist_ok=False)
  save(d/"request.json",dict(argv=command,cwd=str(R),timeout_seconds=seconds))
  receipt=P.execute(command,d,seconds,cwd=R,mirror_stderr=False);report["stages"][name]=receipt
  need(receipt["started"] and receipt["argv"]==command and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not receipt["forced_cleanup"] and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"] and not receipt["terminated_process_groups"] and not receipt.get("error"),"complete actual child "+name)
  need(json.loads((d/"runner.json").read_bytes())==receipt,"whole actual runner")
  for ch in ("stdout","stderr"):need(pin((d/("runner."+ch)).read_bytes())==dict(bytes=receipt[ch+"_bytes"],sha256=receipt[ch+"_sha256"]),"whole original stream")
  print(json.dumps(dict(stage=name,exit_code=receipt["exit_code"],stdout_bytes=receipt["stdout_bytes"],stderr_bytes=receipt["stderr_bytes"],stdout_EOF=receipt["stdout_EOF"],stderr_EOF=receipt["stderr_EOF"])),flush=True)
 try:
  stage("native352",[sys.executable,"-I","-S","-B",str(R/"prepared/observer/probe.py"),"--build",str(BUILD),"--source-index-sha256","96fc250ae1f8cc71cedf5c83569189480f4b77355f7e22136ea932ba19e104d7","--output",str(R/"native352")],10800)
  nraw=(R/"native352/report.json").read_bytes();native=json.loads(nraw)
  need(native["status"]=="PASS_ALL352_FLOATING_MATMUL_CASES_AND_COMPLETE_OWNER" and native["cases"]==352 and native["failed_cases"]==[],"whole native352")
  native_pin=pin(nraw);native_frames=native["frames"];native_endpoints=native["complete_Owner_endpoints"]
  save(PERSIST/"native352-immediate-outcome.json",dict(new_scope="r113",original_report=native_pin,cases=352,frames=native_frames,Owner_endpoints=native_endpoints,actual_receipt=report["stages"]["native352"],strict_fixed344_pending=True,prior_cloud_raw_remains_lost=True))
  del native,nraw;gc.collect()
  stage("capture-native352",[sys.executable,"-I","-S","-B",str(PERSIST/"capture.py"),"--selection",str(PERSIST/"native-selection.json"),"--output",str(PERSIST/"native352-complete-v1"),"--restore-output","/dev/shm/heptatorch-rankn3112-r113-native352-restored-v1"],3600)
  stage("pure352",[sys.executable,"-I","-S","-B",str(R/"bounded-pure/pure.py"),"--native-directory",str(R/"native352"),"--observer-directory",str(R/"prepared/observer"),"--build-directory",str(BUILD),"--output",str(R/"pure352")],10800)
  qraw=(R/"pure352/report.json").read_bytes();pure=json.loads(qraw)
  need(pure["status"]=="PASS_ALL352_COMPLETE_RAW_NUMERICAL_METADATA_OWNER_REPLAY" and pure["cases"]==352 and pure["audit"]==dict(process_attempts=0,torch_import_attempts=0),"whole independent pure352")
  stage("capture-native-pure352",[sys.executable,"-I","-S","-B",str(PERSIST/"capture.py"),"--selection",str(PERSIST/"native-pure-selection.json"),"--output",str(PERSIST/"native-pure352-complete-v1"),"--restore-output","/dev/shm/heptatorch-rankn3112-r113-native-pure352-restored-v1"],3600)
  for path,w in inputs.items():need(pin(Path(path).read_bytes())==w,"all complete runner source inputs unchanged")
  report.update(status="PASS_EXACT3112_ALL352_NORMAL_AND_COMPLETE_ZERO_PROCESS_REPLAY",cases=352,normal_forwards=312,reference_cases=344,shape_dtype_refusals=24,AD_refusals=8,resource_refusals=8,native=native_pin,pure=pin(qraw),frames=native_frames,Owner_endpoints=native_endpoints,all_inputs_unchanged=True)
 except BaseException:report["error"]=traceback.format_exc()
 save(R/"report.json",report)
 save(PERSIST/"actual-r113-suite-report.json",report)
 print(json.dumps({k:report.get(k) for k in ("status","cases","normal_forwards","frames","Owner_endpoints","error")}),flush=True)
 return int(report["status"]!="PASS_EXACT3112_ALL352_NORMAL_AND_COMPLETE_ZERO_PROCESS_REPLAY")
if __name__=="__main__":raise SystemExit(main())
