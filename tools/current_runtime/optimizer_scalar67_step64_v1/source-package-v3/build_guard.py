#!/usr/bin/env python3
"""One isolated paired build supervised by the unchanged original process runner."""
import hashlib,importlib.util,json,os,sys
from pathlib import Path
ROOT=Path("/run/heptatorch-optimizer-step64-workbench-v1")
BASE=Path("/run/heptatorch-scalar66-powcompat3811-portable-recovery-v2/actual-v1/restored-base")
SOURCE={"bytes":12532492,"sha256":"bd87beab1f2916bdd0335d06a451a36e07f33560ed5f1f0c434a605349a21406"}
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
 path.chmod(0o644)
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 os.umask(0o022)
 source=ROOT/"source-v3/aggregate.hepta";builder=ROOT/"build-v2.py";process=ROOT/"basis-process.py"
 assert pin(source.read_bytes())==SOURCE
 assert pin(builder.read_bytes())==dict(bytes=5220,sha256="f33f2b7811974a153be70acb362337e6e5f740815e04462f13848c045754121f")
 assert pin(process.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
 compiler=BASE/"inputs/toolchain/stack-module-compiler";linker=BASE/"inputs/toolchain/stack-linker-session"
 assert pin(compiler.read_bytes())==dict(bytes=729088,sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
 assert pin(linker.read_bytes())==dict(bytes=450560,sha256="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")
 preflight=ROOT/"plan-preflight-v3/report.json";p=json.loads(preflight.read_bytes())
 assert p["status"]=="PASS_UNCHANGED_PROJECT_AND_PARTITION" and p["source"]==SOURCE and p["units"]==31 and all(x["returncode"]==0 for x in p["phases"])
 ledger={str(p):pin(p.read_bytes()) for p in (source,builder,process,compiler,linker,preflight)}
 out=ROOT/"native-v2";out.mkdir(exist_ok=False);control=out/"control";control.mkdir()
 argv=[sys.executable,"-I","-S","-B",str(builder),"--source",str(source),"--base",str(BASE),"--output",str(out/"build"),"--compiler",str(compiler),"--linker",str(linker)]
 save(control/"request-intent.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=3600))
 spec=importlib.util.spec_from_file_location("scalar67_original_complete_process",process);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 receipt=P.execute(argv,control,3600,cwd=ROOT,mirror_stderr=False)
 assert receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in BAD)
 raw=(out/"build/paired.json").read_bytes();pair=json.loads(raw)
 assert pair["source"]==SOURCE and pair["status"]=="PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY" and pair["products_count"]==len(pair["products"])==66
 for path,wanted in ledger.items():assert pin(Path(path).read_bytes())==wanted
 report=dict(schema="heptatorch.scalar67.original-supervised-paired-build.v1",status="PASS_COMPLETE_PAIRED_NATIVE_BUILD_ONLY",source=SOURCE,native=pair["native"],paired_report=pin(raw),process=receipt,outer_timeout_seconds=3600,child_phase_timeout_seconds=1200,inputs=ledger,all_inputs_unchanged=True,old_unknown_jobs_replayed=False,new_numeric_qualification=False,Torch_executed=False,full_PyTorch_rewrite_complete=False)
 save(out/"report.json",report)
 print(json.dumps({k:report[k] for k in ("status","source","native","paired_report")}),flush=True)
if __name__=="__main__":main()
