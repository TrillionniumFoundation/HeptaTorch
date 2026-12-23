#!/usr/bin/env python3
"""Restore exact source assets and execute the original resource domain proof."""
import argparse,gzip,hashlib,io,json,stat,sys,tarfile,traceback,types
from pathlib import Path,PurePosixPath
MANIFEST_SHA='4b03ca879501303a24b8dd0468cfeb649cc84fd6b7f38627572a480fc74c0e33'
ROOT=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError("complete resource source restore: "+m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def js(v):return(json.dumps(v,indent=2,sort_keys=True)+"\n").encode()
def stable(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"ordinary complete public input");raw=p.read_bytes();t=p.stat()
 fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 need(tuple(getattr(s,k)for k in fields)==tuple(getattr(t,k)for k in fields),"public source input changed");return raw
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",required=True,type=Path);a=ap.parse_args()
 need(not sys.flags.optimize,"original assertions remain enabled")
 out=a.output.resolve();need(out!=ROOT and not ROOT.is_relative_to(out),"fresh output cannot contain frozen publication");out.mkdir(parents=True,exist_ok=False)
 result=dict(schema="heptatorch.complete-resource-source-public-entry.v1",status="RUNNING",native_executed=False,Torch_executed=False,original35_qualified=False,F64_1124_qualified=False,full_pytorch_rewrite_complete=False)
 try:
  mr=stable(ROOT/"MANIFEST.json");need(sha(mr)==MANIFEST_SHA,"exact complete public manifest");m=json.loads(mr)
  ar=stable(ROOT/m["archive"]["path"]);need(pin(ar)=={k:m["archive"][k]for k in("bytes","sha256")},"whole public source archive")
  rows=m["files"];need(len(rows)==m["file_count"],"complete source member denominator");repo=out/"component";repo.mkdir();seen=set();total=0
  with tarfile.open(fileobj=io.BytesIO(ar),mode="r:gz")as packet:
   for member in packet:
    rel=PurePosixPath(member.name);need(member.isfile()and not member.issym()and not member.islnk()and not rel.is_absolute()and".."not in rel.parts and str(rel)==member.name and member.name not in seen and member.name in rows,"exact unique regular public member")
    b=packet.extractfile(member).read();want=rows[member.name];need(dict(**pin(b),mode=member.mode)==want and len(b)==member.size,"every complete member byte and mode")
    p=repo/rel;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b)
    p.chmod(member.mode);need(stable(p)==b and stat.S_IMODE(p.stat().st_mode)==member.mode and p.stat().st_nlink==1,"independent full restored member")
    seen.add(member.name);total+=len(b)
  need(seen==set(rows)and total==m["payload_bytes"],"all archive members and payload bytes")
  sp=repo/"tests/current_runtime_process.py";sr=stable(sp);need(sha(sr)=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","original complete process supervisor")
  P=types.ModuleType("public_resource_source_supervisor");P.__file__=str(sp);sys.modules[P.__name__]=P;exec(compile(sr,str(sp),"exec",dont_inherit=True,optimize=0),P.__dict__)
  control=out/"process";control.mkdir();argv=[sys.executable,"-I","-S","-B",str(repo/"qualify_source.py"),"--output",str(out/"qualification")]
  terminal=P.execute(argv,control,1800,cwd=repo,mirror_stderr=False);(out/"terminal.json").write_bytes(js(terminal))
  bad=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
  need(terminal["started"]and terminal["exit_code"]==0 and terminal["stdout_EOF"]and terminal["stderr_EOF"]and terminal["stderr_bytes"]==0 and not any(terminal.get(k)for k in bad),"complete successful original supervisor terminal")
  rp=out/"qualification/REPORT.json";rr=stable(rp);r=json.loads(rr);need(r["status"]=="PASS_COMPLETE_ORIGINAL_RESOURCE_SOURCE_ONLY"and r["all_inputs_unchanged"]is True and r["native_executed"]is False,"actual complete source proof")
  need(stable(ROOT/"MANIFEST.json")==mr and stable(ROOT/m["archive"]["path"])==ar,"complete public inputs unchanged")
  result.update(status="PASS_PUBLIC_COMPLETE_RESOURCE_SOURCE_ONLY",archive=m["archive"],restored_members=len(seen),restored_bytes=total,terminal=terminal,proof_report=dict(path="qualification/REPORT.json",**pin(rr)),complete_source_proof=r["source_proof"],source_sha256=r["source_sha256"],functions=r["functions"],original_groups=35,original_cases=16365,F64_cases=1124,F64_sessions=1175)
 except BaseException as e:result.update(status="FAIL_PUBLIC_COMPLETE_RESOURCE_SOURCE",error=repr(e),traceback=traceback.format_exc())
 (out/"REPORT.json").write_bytes(js(result));print(json.dumps({k:result.get(k)for k in("status","restored_members","restored_bytes","proof_report","error")}),flush=True)
 return 0 if result["status"]=="PASS_PUBLIC_COMPLETE_RESOURCE_SOURCE_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
