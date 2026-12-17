#!/usr/bin/env python3
import hashlib,importlib.util,inspect,json,os,shutil,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
R=HERE/"actual-v1"
SOURCE=HERE/"source"
OBSERVER=HERE/"observer"
PROJECT=HERE/"project"
BUILD=Path("/data/heptatorch-f64-computed-clone3130-r120-v1/paired/native-first")
REFERENCE=Path("/data/heptatorch-f64-mixed48-reference-r114-v1/actual-v1")
REFPINS=HERE/"reference-pins.json"
def need(v,m):
 if not v:raise ValueError(m)
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
def pin(p):
 h=hashlib.sha256();n=0
 with p.open("rb") as f:
  while b:=f.read(1<<20):h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
need(not R.exists() and shutil.disk_usage(R.parent).free>=2<<30,"new normal48 cohort with original reserve")
need(pin(BUILD/"runtime.hepta")==dict(bytes=10224532,sha256="5529ce5ab07985929b78107e43d0bd2d149fe345a357e62aea0de6286ed2733e"),"exact shared3130 complete HIA")
need(pin(BUILD/"heptatorch")==dict(bytes=11706368,sha256="87fb98063d078a6ac459fc78890df2307c143ada0fa955a6c8469abc4447a202"),"exact shared3130 complete ELF")
need(pin(BUILD/"build.json")==dict(bytes=96890,sha256="60ff259661b6561d666630931c4724d7449323485267ec48bb8e2260a5f8771c"),"whole actual build record")
SUP=PROJECT/"tests/current_runtime_process.py";need(pin(SUP)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original9586 process")
s=importlib.util.spec_from_file_location("mixed48_original_supervisor",SUP);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
R.mkdir();stages=[]
def execute(name,command,timeout):
 d=R/(name+"-process");d.mkdir();inspect.signature(m.execute).bind(command,d,timeout,cwd=SOURCE)
 result=m.execute(command,d,timeout,cwd=SOURCE);stages.append(dict(name=name,receipt=result));dump(R/"stages.json",stages)
 need(result["exit_code"]==0 and result["stdout_EOF"] and result["stderr_EOF"] and result["stderr_bytes"]==0 and not result["forced_cleanup"] and not result["cleanup_errors"],"complete original supervisor "+name)
 return result
common=["--observer",str(OBSERVER),"--project",str(PROJECT),"--reference",str(REFERENCE),"--reference-pins",str(REFPINS)]
error=None
try:
 execute("native48",["/usr/bin/python3","-I","-S","-B",str(SOURCE/"native.py"),*common,"--build",str(BUILD),"--output",str(R/"native48"),"--source-sha256","5529ce5ab07985929b78107e43d0bd2d149fe345a357e62aea0de6286ed2733e","--native-sha256","87fb98063d078a6ac459fc78890df2307c143ada0fa955a6c8469abc4447a202","--functions","3130"],1800)
 execute("pure48",["/usr/bin/python3","-I","-S","-B",str(SOURCE/"pure.py"),*common,"--native",str(R/"native48"),"--output",str(R/"pure48")],1800)
except BaseException as e:
 error=repr(e)
report=dict(schema="heptatorch.mixed48.current3130.actual-controller.v1",source=pin(BUILD/"runtime.hepta"),native=pin(BUILD/"heptatorch"),stages=stages,error=error,old_standalone_original48_unknown_preserved=True,full_rewrite_complete=False)
for name in ("native48","pure48"):
 p=R/name/"report.json"
 if p.is_file():
  value=json.loads(p.read_bytes());report[name]=dict(report=pin(p),status=value["status"],failed=value.get("failed",value.get("original_native_failures_preserved")),gaps=value.get("observed_gaps",value.get("original_observed_gaps")),cases=value["cases"])
dump(R/"summary.json",report)
archive=HERE/"HeptaTorch_F64_Mixed48_ComputedClone3130_r121_v1.zip"
ad=HERE/"archive-process";ad.mkdir()
cmd=["/usr/bin/python3","-I","-S","-B",str(OBSERVER/"archive.py"),"--root",str(R),"--output",str(archive)]
for p in (SOURCE,OBSERVER,PROJECT,REFERENCE,REFPINS,Path(__file__),HERE/"basis-run3128.py",HERE/"run-inverse.json",HERE/"input-manifest.json",HERE/"restore-project.py",HERE/"restore-project-report.json",HERE/"pure-v2-source-map.json",BUILD/"runtime.hepta",BUILD/"heptatorch",BUILD/"build.json",BUILD.parent/"report.json"):
 cmd+=["--include",str(p)]
inspect.signature(m.execute).bind(cmd,ad,600,cwd=HERE);capture=m.execute(cmd,ad,600,cwd=HERE);dump(HERE/"capture-terminal.json",capture)
need(capture["exit_code"]==0 and capture["stdout_EOF"] and capture["stderr_EOF"] and capture["stderr_bytes"]==0 and not capture["forced_cleanup"],"complete finished48 capture")
print(json.dumps(dict(summary=report,archive=pin(archive),complete_raw_capture=True)),flush=True)
if error:raise RuntimeError(error)
