"""Prepare the complete successor and run its unchanged double cold-build admission."""
from pathlib import Path
import hashlib,importlib.util,json,os,sys
ROOT=Path("/tmp/HeptaTorch-scan3924-f64-audit-tail-H-v2")
OLD=Path("/tmp/HeptaTorch-scan3924-native-H-v2")
HERE=Path(__file__).resolve().parent
CONTROL=HERE/"primary-pair-controller-v2"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def save(p,v):
 with p.open("xb") as s:s.write(enc(v))
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
sup=OLD/"projection-package/basis-process.py"
assert pin(sup.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
spec=importlib.util.spec_from_file_location("fixed_original_native_supervisor",sup)
P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
CONTROL.mkdir(exist_ok=False);phases=[]
def run(name,arguments,seconds):
 directory=CONTROL/name;directory.mkdir()
 argv=[sys.executable,"-I","-S","-B",*map(str,arguments)]
 save(directory/"request.json",dict(argv=argv,timeout_seconds=seconds,cwd=str(OLD)))
 receipt=P.execute(argv,directory,seconds,cwd=OLD,mirror_stderr=False)
 phases.append(dict(name=name,receipt=receipt))
 save(CONTROL/("phases-through-"+name+".json"),phases)
 assert receipt.get("exit_code")==0 and receipt.get("stdout_EOF") and receipt.get("stderr_EOF") and not receipt.get("timed_out") and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup"),name
lock="5e5d70a49db446fd579ec2180e98910bbeba78adc38d8442dc607bc7341e6c90"
run("prepare-source",[ROOT/"source/check.py","--source-lock-sha256",lock,"--prepare","--output",ROOT/"prepared-source.json"],1200)
source=json.loads((ROOT/"prepared-source.json").read_bytes())
assert source["status"]=="PASS_COMPLETE_PARENT_AND_SINGLE_AUDIT_TAIL_SOURCE_ONLY" and source["external_calls"]==31897
assert source["candidate_manifest"]==dict(bytes=5578,sha256="bbe08b35bb66c1f6700bbe245d42a2201723bba48b48ef1d4bc4efddb8f90b30")
run("paired-native",[ROOT/"source/build-paired.py","--partition",ROOT/"partition",
 "--manifest-sha256","bbe08b35bb66c1f6700bbe245d42a2201723bba48b48ef1d4bc4efddb8f90b30",
 "--external-calls","31897","--source-lock-sha256",lock,"--output",ROOT/"paired-native-v2"],3600)
raw=(ROOT/"paired-native-v2/paired.json").read_bytes();report=json.loads(raw)
assert report["status"]=="PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY"
assert report["products_count"]==66 and report["tool_processes"]==64 and report["all_products_whole_bytes_and_modes_identical"]
final=dict(status="PASS_PRIMARY_COMPLETE_SOURCE_AND_DOUBLE_COLD_BUILD",paired_report=pin(raw),
 native=report["native"],phases=phases,original_phase_timeout_seconds=1200,
 paired_outer_timeout_seconds=3600,numerical_qualification=False,full_pytorch_rewrite_complete=False)
save(CONTROL/"report.json",final)
print(json.dumps({k:v for k,v in final.items() if k!="phases"},sort_keys=True),flush=True)
