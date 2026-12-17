#!/usr/bin/env python3
"""New persistent3130 double cold build with complete original-input and product capture."""
import hashlib,importlib.util,inspect,json,sys
from pathlib import Path
R=Path(__file__).resolve().parent
REPO=R/"repository"
PARENT=Path("/data/heptatorch-root26f138-unified3128-r119-v1/composed-mode-corrected-v2/aggregate.hepta")
TOOLS=Path("/data/heptatorch-root26f138-r33-native2743/new2743/paired/native-first/toolchain")
def need(v,m):
 if not v:raise ValueError(m)
def pin(p):
 h=hashlib.sha256();n=0
 with p.open("rb") as f:
  while b:=f.read(1<<20):h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated controller")
 sup=R/"process.py";need(pin(sup)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original9586")
 need(pin(PARENT)==dict(bytes=10215323,sha256="957b0f7dea1b1acfc70182a81a8f11dcf57781705129a6861513253176afb342"),"whole current3128")
 for name,want in (("stack-module-compiler",dict(bytes=729088,sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")),("stack-linker-session",dict(bytes=450560,sha256="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"))):
  need(pin(TOOLS/name)==want,"complete original tool "+name)
 s=importlib.util.spec_from_file_location("original_process",sup);process=importlib.util.module_from_spec(s);s.loader.exec_module(process)
 build=REPO/"tools/current_runtime/f64_computed_clone3130_v1/build.py"
 command=[sys.executable,"-I","-S","-B",str(build),"--project",str(REPO),"--parent",str(PARENT),"--compiler",str(TOOLS/"stack-module-compiler"),"--linker-image16",str(TOOLS/"stack-linker-session"),"--output",str(R/"paired"),"--timeout","900"]
 d=R/"cold-process";d.mkdir();kw=dict(cwd=REPO,mirror_stderr=False);inspect.signature(process.execute).bind(command,d,2400,**kw)
 dump(R/"cold-request.json",dict(command=command,cwd=str(REPO),timeout_seconds=2400,parent=pin(PARENT)))
 receipt=process.execute(command,d,2400,**kw);dump(R/"cold-receipt.json",receipt)
 output=R/"archive"/"HeptaTorch_F64_ComputedClone3130_Cold_r120_v1.zip";output.parent.mkdir()
 archive=R/"archive.py";need(pin(archive)==dict(bytes=3880,sha256="555fde8fa7066697560a6ad98953d369d8be335e5b0447d5e563f6b07661b128"),"whole original complete archive producer")
 ac=[sys.executable,"-I","-S","-B",str(archive),"--root",str(R/"paired"),"--output",str(output)]
 for p in (REPO,R/"controller.py",R/"source-materialization.json",R/"process.py",archive,PARENT,R/"cold-process",R/"cold-request.json",R/"cold-receipt.json"):ac+=["--include",str(p)]
 ad=R/"archive-process";ad.mkdir();inspect.signature(process.execute).bind(ac,ad,900,**kw)
 ar=process.execute(ac,ad,900,**kw);dump(R/"archive-receipt.json",ar)
 def good(r):return r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"] and r["stderr_bytes"]==0 and not r["forced_cleanup"] and not r["cleanup_errors"]
 need(good(ar),"complete all-original cold archive and readback")
 need(good(receipt),"actual source gate and double cold result")
 pair=json.loads((R/"paired/report.json").read_bytes());need(pair["status"]=="PASS_F64_COMPUTED_CLONE3130_PAIRED_COLD_BUILD_ONLY" and pair["complete_products_identical"] and pair["complete_parent_inverse"] and pair["all_inputs_unchanged"] and pair["functions"]==3130,"complete actual3130 paired predicates")
 summary=dict(schema="heptatorch.f64-computed-clone3130.persistent-cold.v1",status="PASS_COMPLETE_SOURCE_AND_PAIRED_COLD_ONLY",source=pair["source"],native_sha256=pair["native_sha256"],functions=3130,units={k:v["units"] for k,v in pair["builds"].items()},products=pair["paired_artifacts"],pair_report=pin(R/"paired/report.json"),cold_receipt=receipt,archive_receipt=ar,archive=pin(output),manifest=pin(output.with_suffix(".manifest.json")),readback=pin(output.with_suffix(".readback.json")),numerical_qualification_transferred=False,full_rewrite_complete=False)
 dump(R/"summary.json",summary);print(json.dumps({k:v for k,v in summary.items() if k not in ("cold_receipt","archive_receipt")},sort_keys=True),flush=True)
if __name__=="__main__":main()
