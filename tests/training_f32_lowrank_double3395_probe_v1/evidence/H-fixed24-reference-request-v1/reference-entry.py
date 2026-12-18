#!/usr/bin/env python3
"""Execute all new lowrank24 with the complete original fixed reference custody."""
import hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
S=Path("/tmp/HeptaTorch-lowrank-f32-double3395-baseline24-source-v1/prepared")
ENV=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json")
ENV_SHA="0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0"
INDEX={"bytes":4213,"sha256":"166ad07d33123307baa08c9c48630e5b2c665467719d3973e19891b9f7359cc5"}
CHECK={"bytes":10142,"sha256":"6bec54f8ba6411ed2a778b595abb91ea49ce69b61705e942c151be06bd594d59"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input");return b
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated original reference supervisor")
 own=read(Path(__file__));check=read(S/"check.py");need(pin(check)==CHECK,"frozen whole lowrank source reader")
 M=load(S/"check.py","lowrank24_reference_complete_source")
 before=M.verify();save(HERE/"complete-source-before.json",before)
 index=read(S/"reference/source-index.json");need(pin(index)==INDEX,"actual frozen source population")
 environment=read(ENV);need(pin(environment)==dict(bytes=1744,sha256=ENV_SHA),"same complete actual environment")
 sp=S/"native/observer-basis/process.py";pr=read(sp);need(pin(pr)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original process")
 P=load(sp,"lowrank24_reference_original_process")
 directory=HERE/"control";directory.mkdir();out=HERE/"reference"
 argv=[sys.executable,"-I","-S","-B",str(S/"reference/run.py"),"--environment",str(ENV),"--environment-sha256",ENV_SHA,"--source-manifest-sha256",INDEX["sha256"],"--output",str(out)]
 save(directory/"request.json",dict(argv=argv,cwd=str(HERE),timeout_seconds=1800))
 terminal=P.execute(argv,directory,1800,cwd=HERE,mirror_stderr=False);save(directory/"terminal.json",terminal)
 after=M.verify();save(HERE/"complete-source-after.json",after)
 result=dict(schema="heptatorch.lowrank-double3395.reference24-supervised.v1",status="FAIL_FIXED_REFERENCE24",actual_process=terminal,cases=24,native_executed=False,numerically_qualified=False,error=None)
 try:
  need(terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in ("timed_out","forced_cleanup","cleanup_errors","execution_error","terminated_process_groups","running_descendants_after_cleanup")),"whole original reference supervisor completed")
  for ch in ("stdout","stderr"):need(pin(read(directory/("runner."+ch)))==dict(bytes=terminal[ch+"_bytes"],sha256=terminal[ch+"_sha256"]),"entire reference streams")
  report_raw=read(out/"report.json");report=json.loads(report_raw)
  need(report["status"]=="PASS_COMPLETE_FIXED_TORCH24_LOWRANK_F32_CHAINS_AND_FULL_CUSTODY" and report["cases"]==24 and report["private_files"]==17467 and report["official_members"]==12567 and report["entire_before_after_custody_equal"] and report["all_inputs_unchanged"],"all24 and complete original11/private custody")
  raw=read(out/"actual-provenance/native-reference.json");rows=json.loads(raw)
  need(pin(raw)==report["actual_native_reference"] and rows["status"]=="PASS" and rows["cases"]==len(rows["rows"])==24 and not rows["failed"],"entire new actual24 observations")
  need(before==after and read(S/"check.py")==check and read(S/"reference/source-index.json")==index and read(sp)==pr and read(ENV)==environment and read(Path(__file__))==own,"all complete source/environment inputs unchanged")
  result.update(status="PASS_COMPLETE_NEW_FIXED_REFERENCE24",reference_report=pin(report_raw),native_reference=pin(raw),source_before=pin(read(HERE/"complete-source-before.json")),source_after=pin(read(HERE/"complete-source-after.json")),entire_source_before_after_equal=True,environment=pin(environment),private_files=17467,official_members=12567,actual_Torch_executed=True)
 except BaseException:result["error"]=traceback.format_exc()
 save(HERE/"report.json",result);print(json.dumps({k:result.get(k) for k in ("status","cases","native_reference","private_files","official_members","error")}),flush=True)
 return result["status"]!="PASS_COMPLETE_NEW_FIXED_REFERENCE24"
if __name__=="__main__":raise SystemExit(main())
