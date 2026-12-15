#!/usr/bin/env python3
"""Regenerate and check the exact combined2393 source without executing a product."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys

CANDIDATE={"bytes":7436812,"sha256":"08133c683273462ef095fa0bbdb82dbd076fa7a50527ba4eb4a9b2dae41dd892","git_blob_sha1":"bc4be021d402e40c36e74bd778346fd2c09c0ec4"}
PARENT_PATHS={"ancestor":"inputs/ancestor2387.hepta","select":"inputs/select_scatter2387.hepta","slice":"inputs/slice_scatter2393.hepta"}
FIXED={
 "repository/tests/current_runtime_process.py":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
 "repository/tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py":"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de",
 "repository/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py":"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead",
 "repository/tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
 "repository/tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta":"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
}
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):
 return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}
def sig(s):
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(path):
 path=Path(path).absolute();before=path.lstat()
 need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1,"exact regular input "+str(path))
 with path.open("rb") as stream:
  need(sig(os.fstat(stream.fileno()))==sig(before),"opened same inode")
  raw=stream.read()
  need(sig(os.fstat(stream.fileno()))==sig(before),"unchanged opened input")
 need(sig(path.lstat())==sig(before),"unchanged input path")
 return raw,{**pin(raw),"physical":sig(before)}
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with path.open("xb") as f:f.write(raw)
 need(read(path)[0]==raw,"whole new report")
 return pin(raw)
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
 ap.add_argument("--node",type=Path,required=True);ap.add_argument("--source-lock-sha256",required=True)
 a=ap.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated Python without site or bytecode changes")
 root=a.root.absolute();out=a.output.absolute()
 need(root.resolve(strict=True)==root and not out.exists() and out.parent.resolve(strict=True)==out.parent,"exact source root and new output")
 bound={}
 def bind(name):
  path=Path(name);need(not path.is_absolute() and str(path)==name and all(x not in ("",".","..") for x in path.parts),"relative source path")
  raw,identity=read(root/path);bound[name]=(raw,identity);return raw
 lock_raw=bind("source-lock.json")
 need(pin(lock_raw)["sha256"]==a.source_lock_sha256,"externally fixed whole source lock")
 lock=json.loads(lock_raw)
 need(lock["schema"]=="heptatorch.combined-scatter2393.source-lock.v1" and lock["candidate"]==CANDIDATE and len(lock["files"])==25,"exact25 source lock")
 for name,expected in lock["files"].items():need(pin(bind(name))==expected,"complete source "+name)
 for name,expected in FIXED.items():need(pin(bound[name][0])["sha256"]==expected,"unchanged original tool "+name)
 need(pin(bound["generated-v1/aggregate.hepta"][0])==CANDIDATE,"complete candidate")
 composer=module(root/"compose.py","combined_scatter2393_source_composer")
 need(lock["parents"]==composer.PARENTS,"all three complete parent identities")
 candidate,bodies,proof,composition=composer.compose(*(bound[PARENT_PATHS[k]][0] for k in ("ancestor","select","slice")))
 need(candidate.encode()==bound["generated-v1/aggregate.hepta"][0],"whole exact regeneration")
 need(len(bodies)==9,"all nine affected bodies")
 for name,text in bodies.items():need(bound["generated-v1/authored/"+name+".hepta"][0]==text.encode(),"complete authored body "+name)
 for name,value in (("whole-inverse.json",proof),("source-report.json",composition)):
  need(bound["generated-v1/"+name][0]==composer.complete_json(value).encode(),"complete deterministic "+name)
 need(proof["whole_slice_parent_inverse"]==composer.PARENTS["slice"] and proof["whole_select_parent_inverse"]==composer.PARENTS["select"] and proof["whole_common_ancestor_inverse"]==composer.PARENTS["ancestor"],"all complete inverse identities")
 parsed=0
 for name,(raw,identity) in bound.items():
  if name.endswith(".py"):compile(raw,str(root/name),"exec",dont_inherit=True,optimize=0);parsed+=1
 out.mkdir();(out/"processes").mkdir()
 supervisor=module(root/"repository/tests/current_runtime_process.py","original_combined_scatter_source_supervisor")
 processes=[]
 def child(name,argv):
  directory=out/"processes"/name;directory.mkdir()
  receipt=supervisor.execute(argv,directory,120,cwd=root/"repository")
  processes.append({"name":name,"receipt":receipt})
  need(receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0,"original source child success "+name)
  need(not any(receipt.get(k) for k in ("forced_cleanup","execution_error","cleanup_errors","running_descendants_after_cleanup")),"clean original source child "+name)
 node=a.node.resolve(strict=True);need(node.is_file(),"explicit Node interpreter")
 child("typed",[str(node),str(root/"review/run_typed.cjs"),str(root),str(out/"typed-report.json")])
 typed=json.loads(read(out/"typed-report.json")[0])
 need(typed["schema"]=="heptatorch.combined-scatter2393.node-typed-receipt.v1" and typed["result"]["status"]=="PASS_STATIC_TYPED_SOURCE_ONLY" and typed["result"]["full_candidate_functions"]==2393 and typed["result"]["reviewed_bodies"]==9 and typed["result"]["maximum_block_parameters"]<=16,"complete9 typed result")
 original=root/"repository/tools/current_runtime/integrated_is_set_to1317_v1"
 child("partition",[sys.executable,"-I","-S","-B",str(original/"partition_portable.py"),"--runtime",str(root/"generated-v1/aggregate.hepta"),"--rng",str(original/"rng03.hepta"),"--owners",str(original/"owners.hepta"),"--name","combined-scatter2393-sixdtype-f32-v1","--prefix","combined_scatter2393_v1","--output",str(out/"partition")])
 partition=json.loads(read(out/"partition/partition.json")[0])
 need(partition["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN" and partition["functions"]==partition["complete_core_bodies_matched"]==2393 and partition["blocks"]==25343 and partition["instructions"]==103322 and partition["units_planned"]==43,"combined original SOURCE census")
 need(not partition["compiler_executed"] and not partition["runtime_executed"],"source scope only")
 outputs={}
 for path in sorted(out.rglob("*")):
  info=path.lstat()
  if stat.S_ISDIR(info.st_mode):continue
  need(stat.S_ISREG(info.st_mode),"ordinary source output");outputs[str(path.relative_to(out))]=read(path)[1]
 for name,previous in bound.items():need(read(root/name)==previous,"complete source input unchanged "+name)
 report={"schema":"heptatorch.combined-scatter2393.actual-source.v1","status":"PASS_SOURCE_ONLY","candidate":CANDIDATE,"parents":composer.PARENTS,"whole_parent_inverses":True,"typed":typed["result"],"partition":partition,"original_processes":processes,"python_AST":parsed,"inputs":{n:v[1] for n,v in bound.items()},"outputs":outputs,"source_lock":pin(lock_raw),"argv":sys.argv,"orig_argv":sys.orig_argv,"python":sys.version,"compiler_executed":False,"native_executed":False,"Torch_executed":False,"parent_qualifications_transferred":False,"qualification":{"cold":None,"native":None,"pure":None,"official":None}}
 report_pin=save(out/"report.json",report)
 print(json.dumps({"status":report["status"],"report":report_pin,"candidate":CANDIDATE,"functions":2393,"blocks":25343,"instructions":103322,"units":43,"typed_bodies":9,"typed_instructions":typed["result"]["instructions"],"inputs":len(bound),"outputs":len(outputs)+1,"native_executed":False},sort_keys=True))
if __name__=="__main__":main()
