"""Build one bounded diagnostic image while the unchanged public31 acceptance gate remains open."""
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
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"checked original interpreter");os.umask(0o022)
 indexraw=(HERE/"source-index.json").read_bytes();index=json.loads(indexraw);need({p.name for p in HERE.iterdir()}==set(index["files"])|{"source-index.json"},"complete diagnostic package")
 inputs={n:(HERE/n).read_bytes()for n in index["files"]}
 for n,b in inputs.items():need(pin(b)==index["files"][n],"whole diagnostic source "+n)
 helper=ROOT/"projection-package/basis-process.py";need(pin(helper.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"original supervisor")
 sp=importlib.util.spec_from_file_location("scan3920_diagnostic_supervisor",helper);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
 control=ROOT/"diagnostic32-phases";control.mkdir(exist_ok=False);phases=[];report=dict(status="CHECKING",diagnostic_only=True,public31_gate_passed=False,numerical_qualification=False,full_pytorch_rewrite_complete=False)
 def run(label,args):
  d=control/label;d.mkdir();argv=[sys.executable,"-I","-S","-B",*map(str,args)];save(d/"request-intent.json",dict(argv=argv,timeout_seconds=1200,public31_gate_passed=False))
  receipt=P.execute(argv,d,1200,cwd=ROOT,mirror_stderr=False);phases.append(dict(label=label,receipt=receipt));need(receipt.get("exit_code")==0 and receipt.get("stdout_EOF")and receipt.get("stderr_EOF")and not receipt.get("timed_out")and not receipt.get("forced_cleanup")and not receipt.get("cleanup_errors")and not receipt.get("running_descendants_after_cleanup"),"whole original supervised diagnostic phase "+label)
 try:
  run("source-check",[HERE/"check_diagnostic32.py"])
  source=json.loads((ROOT/"diagnostic32-complete-source.json").read_bytes());need(source["status"]=="PASS_DIAGNOSTIC32_SOURCE_WITH_PUBLIC31_GATE_OPEN"and source["unit_count"]==32 and source["public31_gate_passed"]is False,"explicit diagnostic population")
  portable=BASE/"package/capacity/frozen-builder/tools/current_runtime/linker_image16_v1/portable.py"
  need(pin(portable.read_bytes())=={"bytes":3844,"sha256":"26aa32b28074b19b30a89ab8e529869e9373bb97e70d55c4d1800dc27c44bd0c"},"whole unchanged image16 portable wrapper")
  run("native",[portable,"--manifest",ROOT/"repaired31/manifest.json","--source-root",ROOT/"repaired31","--compiler",BASE/"inputs/toolchain/stack-module-compiler","--linker",BASE/"inputs/toolchain/stack-linker-session","--output",ROOT/"diagnostic32-native"])
  raw=(ROOT/"diagnostic32-native/build.json").read_bytes();built=json.loads(raw);image=ROOT/"diagnostic32-native/heptatorch"
  need(built["status"]=="PASS_NATIVE_BUILD_ONLY"and built["all_inputs_unchanged"]and not built["objects_reused"]and built["link_exit"]==0 and built["units_planned"]==32,"complete original native tool gate")
  need(pin(image.read_bytes())==dict(bytes=built["native_bytes"],sha256=built["native_sha256"])and built["native_bytes"]<=16777216,"full original image16 envelope")
  report.update(status="PASS_DIAGNOSTIC32_BUILD_PUBLIC31_GATE_OPEN",native=pin(image.read_bytes()),binary=str(image),build_report=pin(raw),complete_source_report=pin((ROOT/"diagnostic32-complete-source.json").read_bytes()),units=32,tool_processes=len(built["processes"]),source=built["source_sha256"],result_executable_executed=False)
 except BaseException as e:report.update(status="FAIL",failure=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 need(all((HERE/n).read_bytes()==b for n,b in inputs.items())and(HERE/"source-index.json").read_bytes()==indexraw,"diagnostic complete source unchanged")
 report["phases"]=phases;report["source_index"]=pin(indexraw);save(control/"report.json",report);print(json.dumps({k:v for k,v in report.items()if k!="phases"},sort_keys=True),flush=True);return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
