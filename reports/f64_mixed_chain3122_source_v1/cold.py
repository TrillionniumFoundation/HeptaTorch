#!/usr/bin/env python3
"""Fresh mixed3122 paired cold build with immediate full physical capture."""
import importlib.util,inspect,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPO=HERE/"repository"
BASIS=Path("/tmp/heptatorch-native-f64chain3118-actual-r113-v2/paired/native-first")
PROJECT=Path("/tmp/heptatorch-native-f64chain3118-reference-r113-v2")
OBSERVER=Path("/workspace/scratch/26f138161a0c/heptatorch-native-f64chain3118-r113-v2/observer")
OUT=Path("/tmp/heptatorch-f64-mixed3122-r114-cold-v1")
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 c=load(OBSERVER/"core.py","mixed_cold_original_core");original=PROJECT/"tests/current_runtime_process.py"
 c.need(c.pin(original)["sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","whole original9586")
 process=load(original,"mixed_cold_original_process");c.need(not OUT.exists(),"new exact paired cohort");OUT.mkdir()
 command=[sys.executable,"-I","-S","-B",str(REPO/"tools/current_runtime/f64_mixed_chain3122_v1/build.py"),"--project",str(REPO),"--parent",str(BASIS/"runtime.hepta"),"--compiler",str(BASIS/"toolchain/stack-module-compiler"),"--linker-image16",str(BASIS/"toolchain/stack-linker-session"),"--output",str(OUT/"paired"),"--timeout","900"]
 directory=OUT/"cold-process";directory.mkdir();kw=dict(cwd=REPO,mirror_stderr=False)
 inspect.signature(process.execute).bind(command,directory,2400,**kw)
 c.dump(OUT/"cold-request.json",dict(command=command,cwd=str(REPO),timeout_seconds=2400))
 receipt=process.execute(command,directory,2400,**kw);c.dump(OUT/"cold-receipt.json",receipt)
 archive=HERE/"HeptaTorch_F64_MixedChain3122_Cold_r114_v1.zip"
 ac=[sys.executable,"-I","-S","-B",str(OBSERVER/"archive.py"),"--root",str(OUT/"paired"),"--output",str(archive)]
 for p in (REPO,HERE/"cold.py",HERE/"setup.py",HERE/"source-setup.json",HERE/"graft.py",BASIS/"runtime.hepta",original,OUT/"cold-process",OUT/"cold-request.json",OUT/"cold-receipt.json"):
  ac+=["--include",str(p)]
 ad=OUT/"archive-process";ad.mkdir();inspect.signature(process.execute).bind(ac,ad,900,**kw)
 ar=process.execute(ac,ad,900,**kw);c.dump(OUT/"archive-receipt.json",ar)
 good=lambda r:r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"] and r["stderr_bytes"]==0 and not r["forced_cleanup"] and not r["cleanup_errors"]
 c.need(good(ar),"complete original cold archive/readback");c.need(good(receipt),"actual paired cold result")
 pair=json.loads((OUT/"paired/report.json").read_bytes())
 c.need(pair["status"]=="PASS_F64_MIXED_CHAIN3122_PAIRED_COLD_BUILD_ONLY" and pair["complete_products_identical"] and pair["complete_parent_inverse"] and pair["all_inputs_unchanged"] and pair["functions"]==3122,"whole new paired predicates")
 summary=dict(schema="heptatorch.f64-mixed-chain3122.actual-cold.v1",source=pair["source"],native_sha256=pair["native_sha256"],functions=3122,units={k:v["units"] for k,v in pair["builds"].items()},paired_artifacts=pair["paired_artifacts"],pair_report=c.pin(OUT/"paired/report.json"),cold_receipt=receipt,archive_receipt=ar,archive=c.pin(archive),manifest=c.pin(archive.with_suffix(".manifest.json")),readback=c.pin(archive.with_suffix(".readback.json")),numerical_qualification_transferred=False)
 c.dump(OUT/"summary.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
if __name__=="__main__":main()
