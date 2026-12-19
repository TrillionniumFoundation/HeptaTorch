"""Run the unmodified complete retained800 projector and capacity partition."""
from pathlib import Path
import hashlib,importlib.util,json,os,sys,traceback
ROOT=Path("/tmp/HeptaTorch-scan3920-native-H-v1")
BASE=Path("/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis")
SOURCE=Path("/tmp/HeptaTorch-scanad3920-common-graph-H-v1/generated/aggregate.hepta")
CANONICAL=Path("/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/canonical800.hepta")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(x,m):
 if not x:raise ValueError(m)
def save(p,x):
 with p.open("x")as f:f.write(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n")
def mod(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original checked interpreter");os.umask(0o022)
 control=ROOT/"source-phases";control.mkdir(exist_ok=False)
 supervisor=ROOT/"projection-package/basis-process.py";need(pin(supervisor.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original supervisor");P=mod(supervisor,"scan3920_original_supervisor")
 need(pin(SOURCE.read_bytes())==dict(bytes=12840896,sha256="ad05696fb4ec1e0f7908d2d8a9eb7c8f62d7a8c353a3b96df90000f8cc2c2588"),"complete successor source")
 frozen=BASE/"package/capacity/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1";phases=[]
 report=dict(status="CHECKING",native_executed=False,Torch_executed=False,numerical_qualification=False,original_phase_seconds=1200)
 def run(label,args):
  d=control/label;d.mkdir();argv=[sys.executable,"-I","-S","-B",*map(str,args)];save(d/"request-intent.json",dict(argv=argv,timeout_seconds=1200))
  receipt=P.execute(argv,d,1200,cwd=ROOT,mirror_stderr=False);phases.append(dict(label=label,receipt=receipt))
  need(receipt.get("exit_code")==0 and receipt.get("stdout_EOF")and receipt.get("stderr_EOF")and not receipt.get("timed_out")and not receipt.get("forced_cleanup")and not receipt.get("cleanup_errors")and not receipt.get("running_descendants_after_cleanup"),"original whole phase "+label)
 try:
  run("project",[ROOT/"projection-package/project.py","--source",SOURCE,"--source-sha256","ad05696fb4ec1e0f7908d2d8a9eb7c8f62d7a8c353a3b96df90000f8cc2c2588","--builder",frozen/"build_portable.py","--output",ROOT/"reachable","--canonical-source",CANONICAL,"--expected-source-lock-sha256","851f2a67693c196af283caa72d8afdd0d96ad17e2c937d75c9dd7ae6b806e9b6"])
  run("partition",[BASE/"package/capacity/partition.py","--runtime",ROOT/"reachable/aggregate.hepta","--rng",frozen/"rng03.hepta","--owners",frozen/"owners.hepta","--name","scan3920_retain800_original_capacity_v1","--prefix","scan3920v1","--output",ROOT/"original-partition"])
  projected=(ROOT/"reachable/aggregate.hepta").read_bytes();partition_raw=(ROOT/"original-partition/partition.json").read_bytes();part=json.loads(partition_raw);cap=part["partition_capacity"]
  need(cap["global_patch_capacity"]==32768 and cap["conservative_instruction_ceiling"]==7000 and cap["complete_original_partition_source_inverse"]and cap["all_original_unit_limits_preserved"],"unchanged complete capacity gates")
  report.update(status="PASS_UNMODIFIED_PROJECT_AND_ORIGINAL_CAPACITY_PARTITION_ONLY",projected_source=pin(projected),partition_report=pin(partition_raw),functions=part["functions"],units=cap["units"],external_calls=cap["external_call_sites"],original_units=cap["original_units"],frontier=cap["frontier"],original_unit_limits=cap["original_unit_limits"])
 except BaseException as e:report.update(status="FAIL",failure=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 report["phases"]=phases;save(control/"report.json",report);print(json.dumps({k:v for k,v in report.items()if k not in("phases","frontier")},sort_keys=True),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
