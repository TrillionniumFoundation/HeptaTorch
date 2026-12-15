#!/usr/bin/env python3
"""Six-dtype source regeneration and the unchanged pinned Python partitioner."""
import argparse,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
PARENT={"bytes":7420722,"sha256":"741f0cba373884735f6324eac63e0288c57783d8df207b858312662baf735d5b","git_blob_sha1":"17a1ae4f7099c4878c27105e604e8715aa3c6bff"}
CANDIDATE={"bytes":7420955,"git_blob_sha1":"806a554770ce3d90a588411eabe1efc9856610fc","sha256":"a3db78b30af433974d357309e38810144ea5c16c607f892eff353436f8073df0"}
TOOLS={
 "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py":"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de",
 "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py":"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead",
 "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
 "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta":"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
 "tests/current_runtime_process.py":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def sig(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 p=Path(p).absolute();s=p.lstat()
 need(p.resolve(strict=True)==p and stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular exact input")
 with p.open("rb") as f:
  need(sig(os.fstat(f.fileno()))==sig(s),"opened same input");b=f.read()
  need(sig(os.fstat(f.fileno()))==sig(s),"stable fd")
 need(sig(p.lstat())==sig(s),"stable path")
 return b,dict(**pin(b),physical=sig(s))
def mod(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def save(p,v):
 b=(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
 with Path(p).open("xb") as f:f.write(b)
 need(read(p)[0]==b,"whole generated readback");return pin(b)
def main():
 a=argparse.ArgumentParser();a.add_argument("--root",type=Path,required=True);a.add_argument("--output",type=Path,required=True);args=a.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"-I -S -B")
 root=args.root.absolute();out=args.output.absolute();need(not out.exists() and out.parent.resolve(strict=True)==out.parent,"new SOURCE output")
 bound={}
 def bind(rel):
  v=read(root/rel);bound[rel]=v;return v[0]
 raw=bind("generated-v1/aggregate.hepta");parent=bind("inputs/aggregate2387-f32.hepta")
 need(all(pin(raw)[k]==v for k,v in CANDIDATE.items()),"candidate whole")
 need(all(pin(parent)[k]==v for k,v in PARENT.items()),"parent whole")
 bind("compose.py");bind("source_gate.py")
 lock=json.loads(bind("source-lock.json"))
 need(lock["schema"]=="heptatorch.select-scatter60006.sixdtype-source-lock.v2" and lock["candidate"]==CANDIDATE and lock["parent"]==PARENT,"complete source lock")
 for rel,expected in lock["files"].items():need(pin(bind(rel))==expected,"source-lock full body "+rel)
 for rel,sha in TOOLS.items():need(pin(bind("repository/"+rel))["sha256"]==sha,"original tool "+rel)
 composer=mod(root/"compose.py","select_scatter_source_composer")
 candidate,bodies,proof,report=composer.compose(parent)
 need(candidate.encode()==raw,"full regeneration")
 for n,s in bodies.items():need(bind("generated-v1/authored/"+n+".hepta")==s.encode(),"authored "+n)
 for name,value in [("whole-inverse.json",proof),("source-report.json",report)]:
  need(bind("generated-v1/"+name)==(json.dumps(value,sort_keys=True,indent=2)+"\n").encode(),"whole deterministic "+name)
 for rel in bound:
  if rel.endswith(".py"):compile(bound[rel][0],str(root/rel),"exec",dont_inherit=True,optimize=0)
 out.mkdir();(out/"process").mkdir()
 supervisor=mod(root/"repository/tests/current_runtime_process.py","original_source_supervisor")
 base=root/"repository/tools/current_runtime/integrated_is_set_to1317_v1"
 command=[sys.executable,"-I","-S","-B",str(base/"partition_portable.py"),
          "--runtime",str(root/"generated-v1/aggregate.hepta"),"--rng",str(base/"rng03.hepta"),"--owners",str(base/"owners.hepta"),
          "--name","select-scatter60006-sixdtype-v2","--prefix","select_scatter60006_sixdtype_v2","--output",str(out/"partition")]
 receipt=supervisor.execute(command,out/"process",120,cwd=root/"repository")
 need(receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0
      and not any(receipt.get(k) for k in ["forced_cleanup","execution_error","cleanup_errors","running_descendants_after_cleanup"]),"original bounded SOURCE success")
 partition=json.loads(read(out/"partition/partition.json")[0])
 need(partition["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN" and partition["functions"]==2387
      and partition["complete_core_bodies_matched"]==2387 and not partition["compiler_executed"]
      and not partition["runtime_executed"],"own SOURCE facts")
 outputs={}
 for path in sorted(out.rglob("*")):
  mode=path.lstat().st_mode
  if stat.S_ISDIR(mode):continue
  need(stat.S_ISREG(mode),"SOURCE output is a regular file or directory")
  outputs[str(path.relative_to(out))]=read(path)[1]
 for rel,prior in bound.items():need(read(root/rel)==prior,"entire input unchanged "+rel)
 result={"schema":"heptatorch.select-scatter60006.sixdtype-own-source.v2","status":"PASS_SOURCE_ONLY",
         "candidate":pin(raw),"parent":pin(parent),"composer_inverse":True,"unchanged_full_bodies":2385,
         "partition":partition,"original_process":receipt,"outputs":outputs,
         "inputs":{k:v[1] for k,v in bound.items()},"compiler_executed":False,"native_executed":False,
         "Torch_executed":False,"qualification":{"cold":None,"native":None,"pure":None,"official":None},
         "argv":sys.argv,"orig_argv":sys.orig_argv,"python":sys.version}
 save(out/"report.json",result)
 print(json.dumps({"status":result["status"],"candidate":result["candidate"],
                   "functions":partition["functions"],"blocks":partition["blocks"],"instructions":partition["instructions"],
                   "units":partition["units_planned"],"native_executed":False},sort_keys=True))
if __name__=="__main__":main()
