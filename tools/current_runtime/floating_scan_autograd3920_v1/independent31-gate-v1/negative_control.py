"""Exercise the unchanged strict31 boundary against the preserved diagnostic32 candidate."""
from pathlib import Path
import hashlib,importlib.util,json,os,sys
ROOT=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original checked interpreter");os.umask(0o022)
 source=(ROOT/"check.py").read_bytes();inverse_raw=(ROOT/"whole-inverse.json").read_bytes();inverse=json.loads(inverse_raw)
 need(pin(source)==inverse["derived"],"complete checker")
 recovered=source
 for e in reversed(inverse["edits"]):
  before=e["before"].encode();after=e["after"].encode();need(recovered.count(after)==1,"unique inverse");recovered=recovered.replace(after,before,1)
 need(pin(recovered)==inverse["basis"]and recovered==Path("/tmp/HeptaTorch-scan3920-native-H-v1/diagnostic32-package/check_strict31.py").read_bytes(),"whole original strict31 checker inverse")
 compile(source,str(ROOT/"check.py"),"exec")
 helper=Path("/tmp/HeptaTorch-scan3920-native-H-v1/projection-package/basis-process.py")
 need(pin(helper.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"unchanged original supervisor")
 sp=importlib.util.spec_from_file_location("scan3920_independent31_supervisor",helper);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
 out=ROOT/"reject-diagnostic32";out.mkdir(exist_ok=False)
 args=[sys.executable,"-I","-S","-B",str(ROOT/"check.py"),"--partition","/tmp/HeptaTorch-scan3920-native-H-v1/repaired31","--manifest-sha256","7a46d9360f6551dbc992a945cba993cb6942a66d095acd6e9f7b1bbb6aab16fe","--external-calls","31757","--output",str(out/"forbidden-pass.json")]
 receipt=P.execute(args,out,1200,cwd=ROOT,mirror_stderr=False)
 error=(out/"runner.stderr").read_bytes()
 need(receipt.get("exit_code")==1 and receipt.get("stdout_EOF")and receipt.get("stderr_EOF")and not receipt.get("timed_out")and not receipt.get("forced_cleanup")and not receipt.get("cleanup_errors")and not receipt.get("running_descendants_after_cleanup"),"complete expected rejected source process")
 need(error.endswith(b"ValueError: original31 boundary\n")and not(out/"forbidden-pass.json").exists(),"reject32 without accepting a source proof")
 need((ROOT/"check.py").read_bytes()==source and(ROOT/"whole-inverse.json").read_bytes()==inverse_raw,"whole source unchanged")
 report=dict(status="PASS_STRICT31_REJECTS_DIAGNOSTIC32",checker=pin(source),whole_original_checker_inverse=True,negative_control=dict(expected="original31 boundary",actual_stderr=pin(error),receipt=receipt),public31_candidate_qualified=False,native_executed=False,compiler_executed=False,Torch_executed=False)
 raw=(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
 with(ROOT/"negative-control-report.json").open("xb")as f:f.write(raw)
 print(json.dumps(dict(status=report["status"],checker=pin(source),report=pin(raw)),sort_keys=True),flush=True)
if __name__=="__main__":main()
