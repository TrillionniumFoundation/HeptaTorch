import concurrent.futures,hashlib,importlib.util,json,subprocess,sys,time
from pathlib import Path
B=Path("/data/heptatorch-26f138-recovery/native_gap");C=Path("/data/heptatorch-26f138-recovery/native_gap/retained2478-candidate01")
D=Path("/data/heptatorch-26f138-retained2478-original4984-v1");G=D/"source/tests/rankn_strided_chained_layout_v1"
native_root=D/"native1692-v1"
original_report=json.loads((native_root/"report.json").read_bytes())
process=json.loads((D/"native1692-supervision-v1/process.json").read_bytes())
assert original_report["status"]=="PASS_NATIVE_ACTUAL_CHAIN_LAYOUT1692"
assert process["exit_code"]==0 and process["stdout_EOF"] is process["stderr_EOF"] is True and process["stderr"]["bytes"]==0
O=D/"readback1692-supervision-v1";O.mkdir(exist_ok=False)
def identity(p):
 raw=Path(p).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
spec=importlib.util.spec_from_file_location("layout2436_readback_source_census",G/"native.py")
native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
sources={str(p.resolve()):identity(p) for p in set(native.producer_paths())|
 {G/name for name in ("baseline_replay.py","replay.py","replay-edits.json","negative.py","negative-edits.json")}}
dump(O/"producers-before.json",sources)
plans=[]
for label,entry in (("pure1692","replay.py"),("negative1692","negative.py")):
 argv=[sys.executable,"-I","-S","-B",str(G/entry),"--native",str(native_root),
  "--runtime",str(C/"paired-v1/native-first/heptatorch"),"--build-report",str(C/"paired-v1/report.json"),
  "--reference",str(B/"chain-layout1692-referencefix-v2/actual-reference-v2/reference"),
  "--output",str(D/(label+"-v1"))]
 if label=="negative1692":argv+=["--source-sha256",native.SOURCE,"--native-sha256",native.NATIVE]
 plans.append((label,argv))
dump(O/"plan.json",dict(argv=plans,producer=identity(__file__),original_native_report=identity(native_root/"report.json")))
def run(plan):
 label,argv=plan;start=time.monotonic()
 with (O/(label+".stdout.bin")).open("xb") as out,(O/(label+".stderr.bin")).open("xb") as err:
  p=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=7200,check=False)
 result=dict(label=label,argv=argv,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,
  elapsed_seconds=time.monotonic()-start,stdout=identity(O/(label+".stdout.bin")),stderr=identity(O/(label+".stderr.bin")))
 report_path=D/(label+"-v1/report.json")
 if report_path.exists():
  report=json.loads(report_path.read_bytes());result.update(status=report["status"],report=identity(report_path))
  for key in ("counts","complete_original_files","complete_owner_bytes_read","frames","owner_observations","rollback_frames"):
   if key in report:result[key]=report[key]
  if "controls" in report:result["controls"]=len(report["controls"])
 dump(O/(label+".process.json"),result);return result
results=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 for future in concurrent.futures.as_completed([pool.submit(run,plan) for plan in plans]):
  result=future.result();results.append(result);print(json.dumps(result),flush=True)
assert all(identity(path)==pin for path,pin in sources.items()),"every complete reader producer unchanged"
passed=all(r["exit_code"]==0 and r["stderr"]["bytes"]==0 for r in results)
dump(O/"report.json",dict(status="PASS_COMPLETE1692_PURE_AND_NEGATIVE_CONTROLS" if passed else "FAIL1692_READBACK_OR_NEGATIVE",
 results=results,original_native_report=identity(native_root/"report.json"),
 native_executed_by_readers=False,torch_executed_by_readers=False,original_files_unchanged=True))
assert passed,"all complete pure and negative original process streams preserved"
