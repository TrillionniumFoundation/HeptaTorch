#!/usr/bin/env python3
"""Run one fresh complete cold with the frozen original resource limits."""
import argparse,hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
RUNTIME="902d0b4aad6db4500b1e6f0d72de63f4b2d1bab433a1a51f0993b91465572d65"
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
def snap(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()
 identity=lambda z:(z.st_dev,z.st_ino,z.st_mode,z.st_nlink,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 b=p.read_bytes();assert identity(s)==identity(p.lstat())
 return dict(path=str(p),bytes=len(b),sha256=sha(b),device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),nlink=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--materialization",type=Path,required=True);p.add_argument("--controls",type=Path,required=True);p.add_argument("--toolchain",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 assert not sys.flags.optimize;M=a.materialization.resolve(strict=True);C=M/"candidate";S=C/"tools/current_runtime/source";T=a.toolchain.resolve(strict=True);O=a.output.resolve();O.mkdir(parents=True,exist_ok=False)
 source=json.loads((M/"source-report.json").read_bytes());controls=json.loads((a.controls/"report.json").read_bytes());manifest=json.loads((S/"manifest.json").read_bytes())
 assert source["status"]=="PASS_COMPLETE_COMPLEX_CONSTRUCTION_SOURCE"and source["source_sha256"]==RUNTIME and source["external_calls"]<32000
 assert controls["status"]=="PASS_FINITE_CONSTRUCTION"and controls["backend"]=="torch"and controls["cases"]==55 and controls["failed"]==0 and controls["inputs_unchanged"]and source["whole_source_inverse"]and source["whole_unit_inverse"]
 assert manifest["runtime"]["sha256"]==RUNTIME
 paths=[C/"tools/current_runtime/build.py",C/"tools/stack_budget/inspect_stack.py",S/"manifest.json",S/"runtime.hepta"]+[S/e["path"]for e in manifest["units"]]+[T/"stack-module-compiler",T/"stack-linker-session"];assert len(paths)==37
 before=[snap(x)for x in paths];save(O/"inputs-before.json",enc(before));admission=[snap(Path(__file__).resolve()),snap(M/"source-report.json"),snap(a.controls/"report.json")];save(O/"admission-inputs.json",enc(admission))
 argv=["/usr/bin/python3","-I","-S","-B",str(C/"tools/current_runtime/build.py"),"--manifest",str(S/"manifest.json"),"--source-root",str(S),"--compiler",str(T/"stack-module-compiler"),"--linker",str(T/"stack-linker-session"),"--output",str(O/"native")]
 save(O/"builder-request.json",enc(dict(argv=argv,cwd=str(M),timeout_seconds=150,original_builder_per_tool_timeout_seconds=120,outer_process_timeout_seconds=180,outer_memory_max_bytes=1073741824)))
 start=time.monotonic();stdout=b"";stderr=b"";code=None;timedout=False;error=None
 try:
  result=subprocess.run(argv,cwd=M,capture_output=True,timeout=150);stdout=result.stdout;stderr=result.stderr;code=result.returncode
 except subprocess.TimeoutExpired as exc:
  stdout=exc.stdout or b"";stderr=exc.stderr or b"";timedout=True;error=dict(type=type(exc).__name__,message=str(exc))
 elapsed=time.monotonic()-start
 save(O/"controller-stdout.bin",stdout);save(O/"controller-stderr.bin",stderr);after=[snap(x)for x in paths];save(O/"inputs-after.json",enc(after));admission_after=[snap(Path(r["path"]))for r in admission];save(O/"admission-inputs-after.json",enc(admission_after))
 report=dict(schema="heptatorch.whole-function-capacity.cold-controller.v1",argv=argv,exit_code=code,timed_out=timedout,error=error,elapsed_seconds=elapsed,stdout_EOF=not timedout,stderr_EOF=not timedout,stdout_bytes=len(stdout),stdout_sha256=sha(stdout),stderr_bytes=len(stderr),stderr_sha256=sha(stderr),input_count=37,all_inputs_physically_unchanged=before==after,all_admission_inputs_physically_unchanged=admission==admission_after,build_path=str(O/"native/build.json"),native_executed=False,torch_executed=False,source33_qualified=False,original35_qualified=False,default_promoted=False)
 save(O/"report.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True);sys.stdout.buffer.write(stdout);sys.stdout.flush();sys.stderr.buffer.write(stderr);sys.stderr.flush()
 return 124 if timedout else(code if before==after and admission==admission_after else 2)
if __name__=="__main__":raise SystemExit(main())
