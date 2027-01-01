#!/usr/bin/env python3
"""Run only exact original source/parsing gates and the typed projection; never a HIA model."""
import argparse,hashlib,json,os,resource,signal,sys,time
from pathlib import Path
COMMON={"bytes":17951,"sha256":"28aef3bba3cccb07ffc7d2159a5e7a943c2ba5819a19f9d714487176e96e28e4"}
ADMIT={"bytes":13784,"sha256":"ebb31ae5ba891615919e9d6e97fcab979657f449eb592e0f04eb3cc07688dab1"}

def blocked(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn","os.posix_spawn")):raise AssertionError("source-only check forbids native children and network")
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("source-only30s alarm")));signal.alarm(30);sys.addaudithook(blocked)
 t=time.monotonic();c=time.process_time();raw=(a.root/"COMMON.py").read_bytes();assert len(raw)==COMMON["bytes"]and hashlib.sha256(raw).hexdigest()==COMMON["sha256"]
 C=type(sys)("original_private_common");C.__file__=str(a.root/"COMMON.py");exec(compile(raw,C.__file__,"exec"),C.__dict__)
 C.need(not a.output.exists(),"fresh create-only source review");a.output.mkdir(parents=True)
 inputs,Old,M,T,F,promotion,cpp,original_source=C.sources(a.root)
 N=C.module(C.read(a.root/"ADMIT_NATIVE_TYPED_PROJECTION.py",ADMIT),a.root/"ADMIT_NATIVE_TYPED_PROJECTION.py","actual_typed_projection_source_only")
 candidate,review,names=N.admit(C,a.root,inputs)
 C.emit(a.output/"COMPLETE_ORIGINAL_SOURCE_ADMISSION.json",original_source);C.emit(a.output/"COMPLETE_NATIVE_TYPED_ADMISSION.json",review)
 C.need(C.all_inputs(a.root)==inputs,"entire original source unchanged")
 report=dict(status="PASS_ORIGINAL_SOURCE_GATES_AND_EXACT_NATIVE_TYPED_PROJECTION",controller=C.pin(C.read(Path(__file__))),typed_admit=ADMIT,candidate=C.pin(candidate),functions=len(names),source_counts=review["source_counts"],original14_limits=C.LIMITS,elapsed_seconds=time.monotonic()-t,CPU_seconds=time.process_time()-c,verification_only_limits=dict(CPU_seconds=15,alarm_seconds=30,address_space_bytes=268435456),original_VM_executed=False,native_compiler_executed=False,native_linker_executed=False,native_application_executed=False,Core_or_fullSOURCE_or_runtime_qualification=False)
 C.emit(a.output/"REPORT.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
