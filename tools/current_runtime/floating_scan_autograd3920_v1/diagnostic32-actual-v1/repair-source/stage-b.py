"""Refine whole functions and replay the original capacity DP with every original budget."""
from pathlib import Path
import hashlib,importlib.util,json,os,sys,traceback
ROOT=Path("/tmp/HeptaTorch-scan3920-native-H-v1")
HERE=Path(__file__).resolve().parent
BASE=Path("/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(x,m):
 if not x:raise ValueError(m)
def save(p,x):
 with p.open("x")as f:f.write(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n")
def mod(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated interpreter");os.umask(0o022)
 indexraw=(HERE/"source-index.json").read_bytes();index=json.loads(indexraw)
 need({p.name for p in HERE.iterdir()}==set(index["files"])|{"source-index.json"},"closed complete source package")
 before={n:(HERE/n).read_bytes()for n in index["files"]}
 for n,b in before.items():need(pin(b)==index["files"][n],"whole source member "+n)
 inverse=json.loads(before["repack-whole-inverse.json"]);recovered=before["repack.py"]
 need(pin(recovered)==inverse["derived"]and pin(before["basis-repack3845.py"])==inverse["original"],"complete repack pins")
 for e in reversed(inverse["edits"]):
  a=e["before"].encode();b=e["after"].encode();need(recovered.count(b)==e["occurrences"]==1,"whole exact inverse edit");recovered=recovered.replace(b,a,1)
 need(recovered==before["basis-repack3845.py"],"complete unchanged capacity algorithm inverse")
 control=ROOT/"repair-phases";control.mkdir(exist_ok=False);phases=[]
 supervisor=ROOT/"projection-package/basis-process.py";need(pin(supervisor.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"original complete supervisor");P=mod(supervisor,"scan3920_original_repair_supervisor")
 report=dict(status="CHECKING",native_executed=False,Torch_executed=False,original_phase_seconds=1200,numerical_qualification=False)
 def run(label,args):
  d=control/label;d.mkdir();argv=[sys.executable,"-I","-S","-B",*map(str,args)];save(d/"request-intent.json",dict(argv=argv,timeout_seconds=1200))
  receipt=P.execute(argv,d,1200,cwd=ROOT,mirror_stderr=False);phases.append(dict(label=label,receipt=receipt))
  need(receipt.get("exit_code")==0 and receipt.get("stdout_EOF")and receipt.get("stderr_EOF")and not receipt.get("timed_out")and not receipt.get("forced_cleanup")and not receipt.get("cleanup_errors")and not receipt.get("running_descendants_after_cleanup"),"whole original phase "+label)
 try:
  run("refine",[HERE/"refine_partition_v3.py","--input",ROOT/"original-partition","--runtime",ROOT/"reachable/aggregate.hepta","--output",ROOT/"refined32","--max-moves","512","--builder",BASE/"package/capacity/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"])
  run("repack",[HERE/"repack.py","--input",ROOT/"refined32","--output",ROOT/"repaired31","--basis",BASE/"package/capacity"])
  raw=(ROOT/"repaired31/report.json").read_bytes();r=json.loads(raw)
  need(r["units"]==31 and r["functions"]==3716 and r["source"]==dict(bytes=11699917,sha256="73f9fc8fab5c74dad2ba6f11bfe2fb26a2cb56d43a367d9d8195b765b5f86045")and r["external_calls"]<=32768 and r["additional_instruction_limit"]==7000 and r["all_current_aggregate_and_function_bytes_unchanged"],"complete unchanged budgets")
  report.update(status="PASS_ORIGINAL31_REFINED_PARTITION_ONLY",report=pin(raw),units=r["units"],functions=r["functions"],external_calls=r["external_calls"],source=r["source"],all_whole_input_unit_inverses=all(v["whole_original_unit_inverse"]for v in r["whole_input_unit_inverse"].values()))
 except BaseException as e:report.update(status="FAIL",failure=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 need(all((HERE/n).read_bytes()==b for n,b in before.items())and(HERE/"source-index.json").read_bytes()==indexraw,"all complete source unchanged")
 report["phases"]=phases;report["source_index"]=pin(indexraw);save(control/"report.json",report);print(json.dumps({k:v for k,v in report.items()if k!="phases"},sort_keys=True),flush=True);return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
