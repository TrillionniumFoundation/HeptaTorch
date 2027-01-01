"""Bounded exact49ca inter-block proposal/independent-proof census; no native."""
import argparse,collections,hashlib,importlib.util,json,os,resource,time,zlib
from pathlib import Path
BASE=Path("/workspace/library-files/heptatorch-execution-cp175")
SOURCE=BASE/"source"
PARENT=SOURCE/"guarded-fixed-scalar-combination-v1/actual-v2/package"
PINS={
 "runtime":{"bytes":15729781,"sha256":"49ca21e7e9408395fd35d8883befeda6a5ff2a1f794d67299504265def701460"},
 "profile":{"bytes":59849,"sha256":"dce6cd78ec1ec60c42f266e17e725e1f8969026f0bbe24a499e0274180c65759"},
 "vm":{"bytes":7092,"sha256":"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"},
 "producer":{"bytes":2345,"sha256":"c8fa18763d8a3d95d14a5f6ca72a24e36fa118d9e0608a773a2d5b9692cc157d"},
 "checker":{"bytes":7368,"sha256":"063cd198ad5b8e4f091068a9e7820d5c45a8d1c36b7ee03de271c57651cee227"}
}
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encoded(o):return (json.dumps(o,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def load(name,p,want=None):
 raw=p.read_bytes()
 if want:assert pin(raw)==want
 m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,p));exec(compile(raw,str(p),"exec"),m.__dict__);return m
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 out=a.output;out.mkdir(parents=True,exist_ok=False);start=time.monotonic();cpu=time.process_time()
 report={"schema":"heptatorch.exact49ca.exact-block-coalescing-census.v1","native_executed":False,"SOURCE_executed":False,"candidate_package_admitted":False}
 try:
  pr=(PARENT/"PROFILE.json").read_bytes();assert pin(pr)==PINS["profile"];profile=json.loads(pr)
  for name,want in profile["files"].items():assert pin((PARENT/name).read_bytes())==want
  runtime_path=PARENT/profile["source_manifest"];man=json.loads(runtime_path.read_bytes())
  raw=(runtime_path.parent/man["runtime"]["path"]).read_bytes();assert pin(raw)==PINS["runtime"]
  B=load("B",PARENT/"tools/current_runtime/build.py")
  parsed=B.parse_source(raw);definitions=parsed["definitions"];assert len(definitions)==4525
  V=load("V",BASE/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py",PINS["vm"])
  T=load("T",SOURCE/"af72-total-constants-v1/controls/TOTAL_CONSTANTS_OPTIMIZER.py")
  O=load("O",SOURCE/"exact-block-coalescing-v1/controls/EXACT_BLOCK_COALESCING.py",PINS["producer"])
  C=load("C",SOURCE/"exact-block-coalescing-v1/controls/CHECK_BLOCK_BISIMULATION.py",PINS["checker"])
  changed={};rows=[];counts=collections.Counter();opcounts=collections.Counter();opaque_removed=collections.Counter()
  for name,before in definitions.items():
   after,cert=O.propose(before,V,T)
   if after!=before:
    proof=C.verify(before,after,cert,[pin(before),pin(after)],V)
    changed[name]={"before_text":before.decode(),"after_text":after.decode(),"certificate":cert,"independent_proof":proof}
    counts["functions"]+=1;counts["blocks_merged"]+=len(proof["removed_blocks"])
    f=V.parse(before.decode())
    for label in proof["removed_blocks"]:
     for i in f["blocks"][label]["code"]:
      if i[0]=="op":opcounts[i[2]]+=1
    counts["static_operations_removed"]+=before.count(b" = ")-after.count(b" = ")
   rows.append({"name":name,"before":pin(before),"after":pin(after),"changed":before!=after})
  complete={"parent_profile":pin(pr),"parent_runtime":pin(raw),"all4525_bodies":rows,"changed_bodies":changed,"fixed_pins":PINS}
  full=encoded(complete);packed=zlib.compress(full,9);(out/"COMPLETE_CENSUS.json.zlib").write_bytes(packed)
  report.update(status="PASS_INDEPENDENT_BLOCK_BISIMULATION_CENSUS_SOURCE_ONLY",counts=dict(counts),
   merged_static_operation_counts=dict(opcounts),unused_legacy_counter=dict(opaque_removed),
   complete_relation={"compressed":pin(packed),"decoded":pin(full)},all4525=len(rows),fixed_pins=PINS,
   all113_parent_inputs_rechecked=True)
  for name,want in profile["files"].items():assert pin((PARENT/name).read_bytes())==want
 except BaseException as e:
  report.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  report.update(elapsed_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu,RLIMIT_CPU=resource.getrlimit(resource.RLIMIT_CPU),RLIMIT_AS=resource.getrlimit(resource.RLIMIT_AS))
  (out/"REPORT.json").write_bytes(encoded(report))
 print(json.dumps(report))
if __name__=="__main__":main()
