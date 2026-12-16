import concurrent.futures,hashlib,json,subprocess,sys,time
from pathlib import Path
B=Path("/data/heptatorch-26f138-recovery/native_gap");C=Path("/data/heptatorch-26f138-recovery/native_gap/retained2478-candidate01")
D=Path("/data/heptatorch-26f138-retained2478-original4984-v1");R=D/"source/tests"
N=D/"regressions3292-v1"
original=json.loads((N/"report.json").read_bytes())
assert original["status"]=="PASS_UNCHANGED_ORIGINAL3292_NATIVE_REGRESSIONS"
assert original["totals"]==dict(cases=3292,backward_success=13168)
O=D/"regressions3292-readback-v1";O.mkdir(exist_ok=False)
def identity(p):
 raw=Path(p).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
source="bc4961f840f453372c9a8e5d2d05d93ab56d188e3511f54f8d67c39b7db4e2b7"
elf="6dc0901546bd53d49c0fba0d8b36f417f8e3f289bffdf3fee3685564b031b83d"
sources=original["source_files"]
assert all(identity(p)==pin for p,pin in sources.items())
reference_root=Path("/data/heptatorch-26f138-build-integration-ci/strided2398-reference-v1/complete-reference/evidence")
plans=[]
for mode in ("pure","negative"):
 for label in ("legacy1032","original2088","layout112","version60"):
  if label=="legacy1032":
   package=R/"rankn_strided_chained_layout_legacy_v1"
   entry="replay.py" if mode=="pure" else "negative.py";reference=B/"actual-reference-v1/reference"
  else:
   package=R/"rankn_strided_chained_layout_regression_v1";reference=reference_root/(label+"-reference")
   entry=("replay.py" if mode=="pure" else "negative.py") if label=="original2088" else (
    "targeted_replay.py" if mode=="pure" else "targeted_negative.py")
  name=label+"-"+mode
  argv=[sys.executable,"-I","-S","-B",str(package/entry),"--native",str(N/(label+"-native")),
   "--runtime",str(C/"paired-v1/native-first/heptatorch"),"--build-report",str(C/"paired-v1/report.json"),
   "--reference",str(reference),"--output",str(O/name)]
  if label!="legacy1032" or mode=="negative":argv+=["--source-sha256",source,"--native-sha256",elf]
  if label in ("layout112","version60"):argv+=["--population",label]
  plans.append((name,argv))
dump(O/"plan.json",dict(argv=plans,producer=identity(__file__),all_original_native=identity(N/"report.json"),
 original_numeric_or_owner_predicates_changed=False,max_concurrent_readers=2))
def run(plan):
 name,argv=plan;start=time.monotonic()
 with (O/(name+".stdout.bin")).open("xb") as out,(O/(name+".stderr.bin")).open("xb") as err:
  p=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=7200,check=False)
 value=dict(label=name,argv=argv,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,
  elapsed_seconds=time.monotonic()-start,stdout=identity(O/(name+".stdout.bin")),stderr=identity(O/(name+".stderr.bin")))
 path=O/name/"report.json"
 if path.exists():
  report=json.loads(path.read_bytes());value.update(status=report["status"],report=identity(path))
  for key in ("counts","complete_original_files","complete_owner_bytes_read","frames","owner_observations","rollback_frames"):
   if key in report:value[key]=report[key]
  if "controls" in report:value["controls"]=len(report["controls"])
 dump(O/(name+".process.json"),value);return value
results=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 for future in concurrent.futures.as_completed([pool.submit(run,p) for p in plans]):
  value=future.result();results.append(value);print(json.dumps(value),flush=True)
assert all(identity(p)==pin for p,pin in sources.items()),"every complete original/native reader source preserved"
passed=all(x["exit_code"]==0 and x["stderr"]["bytes"]==0 for x in results)
dump(O/"report.json",dict(status="PASS_COMPLETE_ORIGINAL3292_PURE_AND_NEGATIVES" if passed else "FAIL_ORIGINAL3292_READBACK",
 results=sorted(results,key=lambda x:x["label"]),original_native=identity(N/"report.json"),
 native_executed_by_readers=False,torch_executed_by_readers=False,original_numerical_or_owner_predicates_changed=False))
assert passed,"every original reader or negative failure stream retained"
