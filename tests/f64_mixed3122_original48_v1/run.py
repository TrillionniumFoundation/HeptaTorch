#!/usr/bin/env python3
"""Run the frozen original48 and its whole pure replay on the new exact mixed3122 image."""
import importlib.util,inspect,json,shutil,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
OBSERVER=Path("/workspace/scratch/26f138161a0c/heptatorch-native-f64chain3118-r113-v2/observer")
PROJECT=Path("/tmp/heptatorch-native-f64chain3118-reference-r113-v2")
PAIR=Path("/tmp/heptatorch-f64-mixed3122-r114-cold-v1/paired")
OUT=Path("/dev/shm/heptatorch-f64-mixed3122-original48-r114-v1")
SOURCE="6a5dce7ae5e6f3a2026a912d6b8d7c274ec8293529c31d8fc527f06382da1788"
NATIVE="82847d990cc8011294be4e1856951c9cd0d1b0149eebdf370c08789d3258db5f"
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 c=load(OBSERVER/"core.py","mixed_original48_core")
 original=PROJECT/"tests/current_runtime_process.py";c.need(c.pin(original)["sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","whole9586")
 process=load(original,"mixed_original48_supervisor");c.need(not OUT.exists() and shutil.disk_usage(OUT.parent).free>=2<<30,"fresh cohort and unchanged original disk floor")
 manifest=Path("/workspace/scratch/26f138161a0c/heptatorch-native-f64chain3118-r113-v2/driver-v2/observer15-inputs.json")
 wanted=json.loads(manifest.read_bytes());c.need(len(wanted)==15 and set(q.name for q in OBSERVER.iterdir())==set(wanted),"all15 unmodified sources")
 for name,p in wanted.items():c.need(c.pin(OBSERVER/name)==p,"whole original observer "+name)
 pair=json.loads((PAIR/"report.json").read_bytes());build=PAIR/"native-first"
 c.need(pair["status"]=="PASS_F64_MIXED_CHAIN3122_PAIRED_COLD_BUILD_ONLY" and pair["source"]["sha256"]==SOURCE and pair["native_sha256"]==NATIVE and pair["complete_products_identical"],"whole current doublecold identity")
 OUT.mkdir();receipts=[]
 def child(label,script,args,timeout):
  d=OUT/(label+"-process");d.mkdir();command=[sys.executable,"-I","-S","-B",str(script),*map(str,args)];kw=dict(cwd=HERE,mirror_stderr=False)
  inspect.signature(process.execute).bind(command,d,timeout,**kw)
  c.dump(OUT/(label+"-request.json"),dict(command=command,cwd=str(HERE),timeout_seconds=timeout))
  receipt=process.execute(command,d,timeout,**kw);c.dump(OUT/(label+"-receipt.json"),receipt);receipts.append(dict(label=label,receipt=receipt));return receipt
 def good(r):return r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"] and r["stderr_bytes"]==0 and not r["forced_cleanup"] and not r["cleanup_errors"]
 def capture(label,root,includes):
  archive=HERE/("HeptaTorch_F64_MixedChain3122_"+label+"_r114_v1.zip");args=["--root",root,"--output",archive]
  for q in includes:args+=["--include",q]
  receipt=child(label+"-archive",OBSERVER/"archive.py",args,900);c.need(good(receipt),"full physical "+label+" archive")
  return dict(archive=c.pin(archive),manifest=c.pin(archive.with_suffix(".manifest.json")),readback=c.pin(archive.with_suffix(".readback.json")))
 args=["--project",PROJECT,"--build",build,"--reference",PROJECT/"reference/observations.jsonl.gz","--reference-report",PROJECT/"reference/report.json","--output",OUT/"native","--source-sha256",SOURCE,"--native-sha256",NATIVE,"--functions","3122"]
 native=child("native48",OBSERVER/"native.py",args,2400)
 na=capture("Original48",OUT/"native",[HERE/"run.py",OBSERVER,PROJECT/"tests",PROJECT/"tools",PROJECT/"reference",build/"runtime.hepta",build/"heptatorch",build/"build.json",PAIR/"report.json",OUT/"native48-process",OUT/"native48-request.json",OUT/"native48-receipt.json"])
 c.need(good(native),"original native48 physical termination")
 report=json.loads((OUT/"native/report.json").read_bytes())
 pure=child("pure48",OBSERVER/"pure.py",["--project",PROJECT,"--native",OUT/"native","--reference",PROJECT/"reference/observations.jsonl.gz","--reference-report",PROJECT/"reference/report.json","--output",OUT/"pure"],2400)
 pa=capture("Pure48",OUT/"pure",[HERE/"run.py",OUT/"pure48-process",OUT/"pure48-request.json",OUT/"pure48-receipt.json"])
 c.need(good(pure),"original zero-child replay termination");replay=json.loads((OUT/"pure/report.json").read_bytes())
 c.need(report["cases"]==48 and replay["cases"]==48 and replay["frames"]==report["frames"] and replay["original_observed_gaps"]==report["observed_gaps"] and replay["original_native_failures_preserved"]==report["failed"] and replay["process_events"]==replay["Torch_import_events"]==replay["native_children_started"]==0,"whole unchanged replay decision population")
 summary=dict(schema="heptatorch.f64-mixed-chain3122.original48.v1",cases=48,failed=report["failed"],observed_gaps=report["observed_gaps"],frames=report["frames"],complete_Owner_observations=report["complete_Owner_observations"],source=report["source"],native=report["native"],native_report=c.pin(OUT/"native/report.json"),pure_report=c.pin(OUT/"pure/report.json"),native_archive=na,pure_archive=pa,processes=receipts,all_original15_unchanged=True,new_mixed_reference_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 c.dump(OUT/"summary.json",summary);print(json.dumps({k:v for k,v in summary.items() if k!="processes"},sort_keys=True),flush=True)
 c.need(not report["failed"],"finite original48 differences retained")
if __name__=="__main__":main()
