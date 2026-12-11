#!/usr/bin/env python3
"""Record the exact immutable HIA native transaction/error-response path."""
import hashlib,importlib.util,json,stat,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
C=B/"targeted-grad-subset-leaves-draft-v1/compiler-single-owner-v1/source"
O=B/"targeted-grad-subset-leaves-draft-v1/native-error-response-contract-v1"
WATCH={}
def sha(x):return hashlib.sha256(x).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
def read(p,pin=None):
 a=p.lstat();raw=p.read_bytes();z=p.lstat();sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"complete stable source")
 need(pin is None or sha(raw)==pin,"complete source SHA")
 need(str(p)not in WATCH or WATCH[str(p)]==dict(bytes=len(raw),sha256=sha(raw)),"unchanged input")
 WATCH[str(p)]=dict(bytes=len(raw),sha256=sha(raw));return raw
def write(p,raw):
 with p.open("xb")as f:f.write(raw)
def save(p,x):write(p,(json.dumps(x,sort_keys=True,indent=2)+"\n").encode())
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated original semantics")
 O.mkdir(parents=True,exist_ok=False);(O/"functions").mkdir();read(Path(__file__).resolve())
 bp=B/"HeptaTorch/tools/current_runtime/build.py";br=read(bp,"9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d")
 spec=importlib.util.spec_from_file_location("error_contract_original_build",bp);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;exec(compile(br,str(bp),"exec"),m.__dict__)
 runtime=read(C/"runtime.hepta","5bc91c0cf280169c5207b4012ee1cc6bc24f0b6b891b9f76d978e8c4e4a2a05b")
 owners=read(C/"units/owners.hepta","867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86")
 parsed=m.parse_source(runtime);support=m.parse_source(owners,unit=True)
 need(parsed["functions"]==1251 and support["exports"]==["step","close"],"complete actual linked source families")
 all_def=dict(parsed["definitions"]);need(not(all_def.keys()&support["definitions"].keys()),"unique native definitions");all_def.update(support["definitions"])
 calls=dict(parsed["calls"]);calls.update(support["calls"])
 selected={"step","tensor_step","step_impl","make_trial","entry","reply_error","mux_request_kind","mux_refuse_tensor"}
 closure={"reply_error"};pending=["reply_error"]
 while pending:
  name=pending.pop()
  for callee in calls[name]:
   need(callee in all_def,"all reply-error callees resolve")
   if callee not in closure:closure.add(callee);pending.append(callee)
 selected|=closure;records={}
 for name in sorted(selected):
  raw=all_def[name];write(O/"functions"/(name+".hepta"),raw)
  records[name]=dict(path=str(O/"functions"/(name+".hepta")),bytes=len(raw),sha256=sha(raw),callees=sorted(calls[name]))
 write(O/"complete-original-owners.hepta",owners)
 for p,v in list(WATCH.items()):need(len(read(Path(p),v["sha256"]))==v["bytes"],"all full originals unchanged")
 report=dict(status="PASS_COMPLETE_ORIGINAL_NATIVE_ERROR_PATH_SOURCE_READ_ONLY",source_sha256=sha(runtime),owners_sha256=sha(owners),functions=records,reply_error_complete_callee_closure=sorted(closure),inputs=WATCH,source_modified=False,native_executed=False,model_executed=False,qualification=False)
 save(O/"report.json",report);print(json.dumps(dict(status=report["status"],functions=len(records),reply_error_closure=sorted(closure))),flush=True)
if __name__=="__main__":main()
