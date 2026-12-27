"""Apply the bounded half real-cast candidate to the exact public 380a assembly.
Source reconstruction only: no compiler, native executable or Torch is run.
"""
import argparse,ast,hashlib,json,os,pathlib,stat,sys,types
def need(value,message):
 if not value: raise ValueError(message)
def pin(body):
 return {"bytes":len(body),"sha256":hashlib.sha256(body).hexdigest()}
def ident(row):
 return {k:row[k] for k in ("bytes","sha256")}
def unique(pairs):
 result={}
 for key,value in pairs:
  need(key not in result,"duplicate JSON key")
  result[key]=value
 return result
def parse(body):
 return json.loads(body,object_pairs_hook=unique)
def encode(value):
 return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def relative(name):
 p=pathlib.PurePosixPath(name)
 need(name and str(p)==name and not p.is_absolute() and ".." not in p.parts,"normalized relative member")
 return p
def read(path):
 p=pathlib.Path(path)
 need(not any(x.is_symlink() for x in (p,*p.parents)),"symbolic link")
 with p.open("rb") as f:
  first=os.fstat(f.fileno())
  need(stat.S_ISREG(first.st_mode) and first.st_nlink==1,"regular single-link input")
  body=f.read()
  last=os.fstat(f.fileno())
 need(all(getattr(first,k)==getattr(last,k)==getattr(p.lstat(),k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable read")
 return body
def write(path,body):
 p=pathlib.Path(path)
 need(not any(x.is_symlink() for x in (p,*p.parents)),"output symbolic link")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:
  f.write(body)
  f.flush()
  os.fsync(f.fileno())
 need(read(p)==body,"complete write readback")
 return {"path":str(p),**pin(body)}
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--base-assembly",required=True,type=pathlib.Path)
 ap.add_argument("--output",required=True,type=pathlib.Path)
 a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B")
 here=pathlib.Path(__file__).absolute().parent
 base=a.base_assembly.absolute()
 out=a.output.absolute()
 need(base.is_dir() and not any(x.is_symlink() for x in (base,*base.parents)),"real base assembly")
 need(not out.exists() and out!=base and base not in out.parents and out!=here and here not in out.parents,"fresh separate output")
 lock=parse(read(here/"LOCK.json"))
 mb=read(here/"PACKAGE_MANIFEST.json")
 need(pin(mb)==lock["manifest"],"complete manifest identity")
 M=parse(mb)
 physical={p.relative_to(here).as_posix() for p in here.rglob("*") if p.is_file()}
 need(physical==set(M["files"])|{"PACKAGE_MANIFEST.json","LOCK.json"},"complete exact package membership")
 for name,row in M["files"].items():
  need(pin(read(here/relative(name)))==row,"complete package member "+name)
 request=parse(read(here/"PATCH_REQUEST.json"))
 raw_index=read(here/"PARENT_SOURCE_INDEX.json")
 need(pin(raw_index)==ident(request["parent_source_index"]),"exact public 380a index")
 I=parse(raw_index)
 need(I["unit_count"]==64 and I["limits"]==request["limits"] and len(I["limits"])==14,"original64 and all14 limits")
 paths={request["parent_source_index"]["path"]:str(here/"PARENT_SOURCE_INDEX.json")}
 groups=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
 original={}
 for group,directory,count in groups:
  need(len(I[group])==count,"complete source/client population")
  root=base/directory
  need(root.is_dir() and not root.is_symlink(),"base member directory")
  actual={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
  need(actual==set(I[group]),"exact base member set "+group)
  original[group]={}
  for name,row in I[group].items():
   target=root/relative(name)
   body=read(target)
   need(pin(body)==ident(row),"whole parent bytes "+group+"/"+name)
   need(row["path"] not in paths,"one explicit historical input mapping")
   paths[row["path"]]=str(target)
   original[group][name]=pin(body)
 X=parse(read(here/"CONTROLLER_RELOCATION_INVERSE.json"))
 C=read(here/"STATIC_CONTROLLER.py")
 need(C==X["whole_after"].encode() and pin(C)==X["after"],"whole relocated controller")
 old=X["whole_before"]
 text=old
 for change in X["changes"]:
  need(text.count(change["before"])==1,"controller forward unique")
  text=text.replace(change["before"],change["after"],1)
 need(text.encode()==C,"controller full forward")
 for change in reversed(X["changes"]):
  need(text.count(change["after"])==1,"controller reverse unique")
  text=text.replace(change["after"],change["before"],1)
 need(text==old and pin(old.encode())==X["before"],"controller full reverse")
 ast.parse(C,str(here/"STATIC_CONTROLLER.py"))
 original_request=encode(request)
 request["output"]=str(out/"candidate")
 request["controller"]={"path":str(here/"STATIC_CONTROLLER.py"),**pin(C)}
 # The logical index and all110 input pins remain unchanged. Each old input
 # path has one mandatory explicit current path whose bytes were checked above.
 out.mkdir(parents=True)
 Q=write(out/"CURRENT_REQUEST.json",encode(request))
 write(out/"EXPLICIT_INPUT_RELOCATION.json",encode({"historical_index":I,"mapping":paths,"all110_original_identities":original,"original_request":parse(original_request),"current_request":request,"original_physical_identity_inherited":False}))
 def audit(event,args):
  if event in ("subprocess.Popen","os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):
   raise RuntimeError("source reconstruction never executes compiler, native or Torch")
 sys.addaudithook(audit)
 module=types.ModuleType("bounded_half_real_cast_source")
 module.__file__=str(here/"STATIC_CONTROLLER.py")
 module.PATH_RELOCATION=dict(paths)
 sys.modules[module.__name__]=module
 argv=sys.argv
 try:
  sys.argv=[module.__file__,Q["path"]]
  exec(compile(C,module.__file__,"exec"),module.__dict__)
 finally:
  sys.argv=argv
 need(module.PATH_RELOCATION==paths,"read mapping not changed")
 result=parse(read(out/"candidate"/"REPORT.json"))
 need(result["status"]=="STATIC_COMPLETE_REQUIRES_ACTUAL_NATIVE_QUALIFICATION","static result")
 need(result["counts"]=={"functions":4442,"blocks":45380,"instructions":214734,"external_calls":24953,"unit_count":64},"exact candidate source counts")
 need(len(result["changed_functions"])==15 and len(result["changed_owners"])==4,"exact15 functions in4 owners")
 need(result["canonical_client14_unchanged"] and result["whole_source_inverse"],"full source/client inverse")
 need(not result["actual_cold"] and not result["actual_native"] and not result["actual_full_SOURCE"] and not result["full_PyTorch_qualification"],"qualification remains unexecuted")
 index=parse(read(out/"candidate"/"STATIC_SOURCE_INDEX.json"))
 for group,directory,count in groups:
  need(len(index[group])==count,"complete output members")
  for name,row in index[group].items():
   need(pin(read(out/"candidate"/"assembly"/directory/relative(name)))==ident(row),"whole final member")
 for group,directory,count in groups:
  for name,row in I[group].items():
   need(pin(read(base/directory/relative(name)))==ident(row),"frozen parent unchanged")
 need(not any(n=="torch" or n.startswith("torch.") for n in sys.modules),"Torch not imported")
 report={"status":"PASS_STATIC_HALF_REAL_CAST_SOURCE_RECONSTRUCTION","source_files":82,"client_files":28,"counts":result["counts"],"limits":request["limits"],"function_forward_inverse":result["whole_functions"],"client_forward_inverse":result["whole_client"],"manifest_inverse":result["manifest_inverse"],"parent_physical_identity_inherited":False,"compiler_executed":False,"native_executed":False,"Torch_executed":False,"actual_cold":None,"actual318":None,"full_SOURCE_admission":None,"full_PyTorch_qualification":None}
 rp=write(out/"REPORT.json",encode(report))
 print(json.dumps({"status":report["status"],"report":rp,"counts":report["counts"]},sort_keys=True),flush=True)
 return 0
if __name__=="__main__":
 raise SystemExit(main())
