#!/usr/bin/env python3
"""Run the complete fixed v2 semantic checker in a new temporary evidence directory."""
import argparse,hashlib,json,os,runpy,stat,sys
from pathlib import Path
CHECKER = {'bytes': 14971, 'sha256': '4b57104dc1a0924c68651f92ad067aba502f4dfb7eb6377e2596acfc39dec9f2'}
FIXED = {
"source/FUNCTION.before.hepta":{"bytes":12384,"sha256":"22e2b2a6b5ad88bfd55003669817103c005b2a20e75f3568331020846480d929"},
"source/FUNCTION.after.hepta":{"bytes":6586,"sha256":"0d8f60eab66d580a8d8173295ef08f333ee6123252171353238398b9ecd2fbf4"},
"source/UNIT00.before.hepta":{"bytes":361229,"sha256":"20b5526ca437ccf33e737d5d520d194fcf684879a3a58b0de724496c160793fb"},
"original/build.py":{"bytes":18797,"sha256":"1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717"}}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def clean(v):
 p=Path(os.path.abspath(v));need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary path");return p
def version(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p,e):
 p=clean(p)
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and a.st_size==e["bytes"],"exact regular input")
  b=f.read();z=os.fstat(f.fileno())
 need(version(a)==version(z)==version(p.lstat())and pin(b)==e,"whole fixed stable input");return b,version(a)
def audit(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("pure checker cannot launch native/network")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated assertion-enabled Python")
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in("assets","package","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();assets=clean(a.assets);package=clean(a.package);out=clean(a.output)
 need(not out.exists(),"fresh evidence directory")
 for x in(assets,package):need(out!=x and out not in x.parents and x not in out.parents,"separate evidence directory")
 inputs={n:assets/n for n in("source/FUNCTION.before.hepta","source/FUNCTION.after.hepta")}
 inputs.update({"CHECK_SEMANTICS.py":assets/"CHECK_SEMANTICS.py",
 "source/UNIT00.before.hepta":package/"source82/tools/current_runtime/source/units/scan3920v1_00.hepta",
 "original/build.py":package/"tools/current_runtime/build.py"})
 expected=dict(FIXED,**{"CHECK_SEMANTICS.py":CHECKER});data={};versions={}
 for n,path in inputs.items():data[n],versions[n]=read(path,expected[n])
 out.mkdir(parents=True,exist_ok=False)
 for n,b in data.items():
  q=out/n;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(q.read_bytes()==b,"whole copied checker input")
 old=sys.argv[:];sys.addaudithook(audit)
 try:sys.argv=[str(out/"CHECK_SEMANTICS.py")];runpy.run_path(sys.argv[0],run_name="__main__")
 finally:sys.argv=old
 report=(out/"checked-v2/REPORT.json").read_bytes();r=json.loads(report)
 need(r["status"]=="PASS_NEW_V2_FULL_TYPED_BOUNDARY_CHECK"and r["concrete_cases"]==4271
      and r["whole_function_trap_prefixes"]==68 and r["symbolic_read_trap_prefixes"]==61
      and r["typed_mutants_rejected"]==13 and r["after"]==FIXED["source/FUNCTION.after.hepta"]
      and r["native_executed"]is False and r["old_v1_checks_inherited"]is False,"complete new semantic checks")
 for n,path in inputs.items():
  b,v=read(path,expected[n]);need(b==data[n]and v==versions[n],"all input bytes/versions unchanged")
 result={"schema":"heptatorch.capacity-ci.semantic-runner.v2","status":"PASS_FULL_NEW_V2_SEMANTIC_CHECKER",
 "checker":CHECKER,"inputs":{n:{"path":str(inputs[n]),**expected[n]}for n in inputs},"versions":versions,
 "actual_report":{"path":str(out/"checked-v2/REPORT.json"),**pin(report)},"native_execution":False,"qualification":None}
 with(out/"RUNNER_REPORT.json").open("xb")as f:f.write(enc(result));f.flush();os.fsync(f.fileno())
 print(json.dumps({"status":result["status"],"report":result["actual_report"]},sort_keys=True))
if __name__=="__main__":main()
