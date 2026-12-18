#!/usr/bin/env python3
"""Run one explicit SOURCE_ONLY Python stage and preserve its actual terminal."""
import argparse, hashlib, json, os, resource, signal, subprocess, sys, time
from pathlib import Path
def pin(raw): return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def save(path,value):
 raw=value if type(value)is bytes else (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with path.open("xb")as stream: stream.write(raw)
 path.chmod(0o644)
 if path.read_bytes()!=raw: raise AssertionError("whole receipt readback")
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--directory",type=Path,required=True)
 p.add_argument("--timeout",type=int,default=1200)
 p.add_argument("argv",nargs=argparse.REMAINDER)
 a=p.parse_args(); argv=a.argv[1:]if a.argv[:1]==["--"]else a.argv
 if not argv or argv[1:4]!=["-I","-S","-B"]or a.timeout!=1200: raise AssertionError("fixed source-stage isolation and original deadline")
 d=a.directory
 if not d.is_absolute()or d.parent.resolve(strict=True)!=d.parent or d.exists(): raise AssertionError("fresh canonical source execution receipt")
 d.mkdir()
 save(d/"executed-supervisor.py",Path(__file__).read_bytes())
 save(d/"request.json",{"argv":argv,"cwd":"/tmp","timeout_seconds":a.timeout,"scope":"SOURCE_ONLY","compiler_native_Torch_permitted":False})
 start=time.monotonic()
 child=subprocess.Popen(argv,cwd="/tmp",stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 timed=False
 try: stdout,stderr=child.communicate(timeout=a.timeout)
 except subprocess.TimeoutExpired:
  timed=True;os.killpg(child.pid,signal.SIGKILL);stdout,stderr=child.communicate(timeout=15)
 save(d/"stdout",stdout);save(d/"stderr",stderr)
 result={"argv":argv,"pid":child.pid,"exit_code":child.returncode,"timed_out":timed,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(stdout),"stderr":pin(stderr),"elapsed_seconds":time.monotonic()-start,"max_child_RSS_KiB":resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,"scope":"SOURCE_ONLY"}
 save(d/"terminal.json",result)
 print(json.dumps(result,sort_keys=True),flush=True)
 if child.returncode or timed or stderr: raise SystemExit(1)
if __name__=="__main__": main()

