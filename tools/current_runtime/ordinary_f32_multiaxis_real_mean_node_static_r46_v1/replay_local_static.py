#!/usr/bin/env python3
"""Restore the immutable 168-file logical package, then run its original static verifier."""
import argparse,hashlib,json,os,stat,sys,types
from pathlib import Path,PurePosixPath
RESTORED="logical-publication-v2"
REQUEST_LIMIT=16<<20
REPOSITORY="TrillionniumFoundation/HeptaTorch"
def enc(value):
 return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
 d={}
 for k,v in pairs:
  assert k not in d,("duplicate JSON key",k)
  d[k]=v
 return d
def js(raw):return json.loads(raw,object_pairs_hook=unique)
def identity(raw):
 return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"git_blob":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),"mode":"100644"}
def read_regular(path):
 path=Path(path)
 assert not any(x.is_symlink()for x in(path,*path.parents))
 with path.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  raw=f.read();z=os.fstat(f.fileno())
 b=path.lstat()
 fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 assert all(getattr(a,k)==getattr(z,k)==getattr(b,k)for k in fields)
 return raw
def relative(name):
 p=PurePosixPath(name)
 assert type(name)is str and name and not p.is_absolute()and ".."not in p.parts and str(p)==name
 return p
def roster(root):
 names=[]
 for directory,dirs,files in os.walk(root,followlinks=False):
  for name in dirs:
   p=Path(directory)/name;assert not p.is_symlink()and p.is_dir()
  for name in files:
   p=Path(directory)/name;st=p.lstat()
   assert stat.S_ISREG(st.st_mode)and st.st_nlink==1 and not p.is_symlink()
   names.append(p.relative_to(root).as_posix())
 return sorted(names)
def write_new(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:
  assert f.write(raw)==len(raw);f.flush();os.fsync(f.fileno())
 assert read_regular(path)==raw
def git_request_bytes(raw):
 args={"repository_full_name":REPOSITORY,"encoding":"utf-8","content":raw.decode("utf-8")}
 return len(json.dumps(args,ensure_ascii=False,separators=(",",":")).encode("utf-8"))
def replay(root,out):
 lock_raw=read_regular(root/"LOCK.json");lock=js(lock_raw)
 assert lock["schema"]=="heptatorch.genuine-mean-physical-text-shards.v1"
 assert lock["restored_directory"]==RESTORED and lock["original_logical_file_count"]==168
 assert lock["no_runtime_or_compiler_execution"]is True and lock["git_request_limit_bytes"]==REQUEST_LIMIT
 assert roster(root)==sorted([*lock["files"],"LOCK.json"])
 physical={}
 for rel,pin in lock["files"].items():
  relative(rel);raw=read_regular(root/rel)
  assert identity(raw)==pin,(rel,"physical identity")
  assert git_request_bytes(raw)<REQUEST_LIMIT,(rel,"Git JSON request budget")
  physical[rel]=pin
 assert git_request_bytes(lock_raw)<REQUEST_LIMIT
 fm=js(read_regular(root/"PHYSICAL_FILES.json"))
 assert fm["excludes"]==["PHYSICAL_FILES.json","LOCK.json"]
 assert fm["files"]=={k:v for k,v in physical.items()if k!="PHYSICAL_FILES.json"}
 layout=js(read_regular(root/"storage-v3/LOGICAL_LAYOUT.json"))
 assert layout["schema"]=="heptatorch.original-logical-package-storage.v1"
 assert layout["original_logical_file_count"]==168 and layout["restored_directory"]==RESTORED
 assert len(layout["logical_files"])==168 and layout["original_scope"]==lock["scope"]
 old_lock_raw=read_regular(root/"storage-v3/ORIGINAL_LOCK.json")
 old_lock=js(old_lock_raw)
 assert identity(old_lock_raw)==layout["logical_files"]["LOCK.json"]["original"]
 expected=dict(old_lock["files"]);expected["LOCK.json"]=identity(old_lock_raw)
 assert expected=={k:v["original"]for k,v in layout["logical_files"].items()}
 restoration=out/RESTORED;restoration.mkdir(parents=True,exist_ok=False)
 materialized_bytes=0;split=[]
 for rel,row in layout["logical_files"].items():
  relative(rel);route=row["storage"];chunks=[]
  assert route["kind"]in("whole","utf8_parts")
  members=route["parts"]if route["kind"]=="utf8_parts"else[route["member"]]
  assert members and len(members)==len(set(members))
  for member in members:
   relative(member);assert member in physical
   raw=read_regular(root/member);assert identity(raw)==physical[member]
   raw.decode("utf-8");chunks.append(raw)
  raw=b"".join(chunks)
  assert identity(raw)==row["original"],(rel,"complete logical identity")
  assert row["original"]["mode"]=="100644"
  write_new(restoration/rel,raw);materialized_bytes+=len(raw)
  if route["kind"]=="utf8_parts":split.append(rel)
 assert roster(restoration)==sorted(expected)
 for rel,pin in expected.items():assert identity(read_regular(restoration/rel))==pin
 assert materialized_bytes==layout["original_logical_bytes"]==62857869
 old_runner=read_regular(restoration/"replay_local_static.py")
 assert identity(old_runner)==expected["replay_local_static.py"]
 inverse=js(read_regular(root/"storage-v3/RUNNER_WHOLE_FORWARD_INVERSE.json"))
 new_runner=read_regular(root/"replay_local_static.py")
 assert inverse["whole_before"].encode()==old_runner and inverse["whole_after"].encode()==new_runner
 assert identity(old_runner)==inverse["before"]and identity(new_runner)==inverse["after"]
 assert inverse["forward"]=={"remove":inverse["whole_before"],"insert":inverse["whole_after"]}
 assert inverse["reverse"]=={"remove":inverse["whole_after"],"insert":inverse["whole_before"]}
 original=types.ModuleType("_immutable_genuine_mean_publication_v2")
 original.__file__=str(restoration/"replay_local_static.py")
 sys.modules[original.__name__]=original
 exec(compile(old_runner,original.__file__,"exec",dont_inherit=True,optimize=0),original.__dict__)
 result=original.verify(restoration)
 assert result["status"]=="PASS_LOCAL_GENUINE_MEAN_OWNERSHIP_SSA_AND_RECORDED_ELF_STATIC_REPLAY"
 raw=original.enc(result)
 assert {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}==layout["original_declared_cli_report"]
 write_new(out/"ORIGINAL_REPLAY_REPORT.json",raw)
 return {"status":"PASS_PHYSICAL_TEXT_SHARDS_AND_EXACT_ORIGINAL_MEAN_STATIC_REPLAY","scope":lock["scope"],"physical_file_count":len(physical)+1,"logical_file_count":168,"logical_bytes":materialized_bytes,"split_logical_members":sorted(split),"restored_directory":RESTORED,"original_runner_restored_byte_identical":True,"original_lock_restored_byte_identical":True,"all168_original_file_bytes_and_Git_identities_restored":True,"original_static_report_byte_identical":True,"original_static_report":{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()},"original_static_status":result["status"],"original_static_result":result,"all_git_blob_argument_JSON_below_16MiB":True,"source_admission_executed":False,"compiler_executed":False,"native_or_Torch_executed":False,"GC_tests_executed":False,"full65_or_linked_image_qualified":False}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 assert not sys.flags.optimize and sys.flags.dont_write_bytecode
 root=Path(__file__).resolve().parent;out=a.output.absolute()
 assert not out.exists()and not out.is_relative_to(root)and not root.is_relative_to(out)
 assert not any(x.is_symlink()for x in(out,*out.parents))
 def audit(event,args):
  if event.startswith(("subprocess.","socket.","ctypes.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("static only",event))
  if event=="open":
   path,mode,flags=args
   writing=isinstance(flags,int)and flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)or isinstance(mode,str)and any(x in mode for x in"wax+")
   if writing:assert isinstance(path,(str,bytes,os.PathLike))and Path(os.fsdecode(path)).absolute().is_relative_to(out)
  if event in("os.mkdir","os.remove","os.rmdir","os.rename","os.link","os.symlink","os.chmod"):
   assert Path(os.fsdecode(args[0])).absolute().is_relative_to(out)
   if event=="os.rename":assert Path(os.fsdecode(args[1])).absolute().is_relative_to(out)
 sys.addaudithook(audit)
 out.mkdir(parents=True,exist_ok=False)
 result=replay(root,out);raw=enc(result);write_new(out/"REPORT.json",raw)
 print(json.dumps({"status":result["status"],"report":{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()},"logical_files":168,"restored_directory":str(out/RESTORED),"original_static_report":result["original_static_report"],"source_compiler_native_Torch_GC_executed":False},sort_keys=True))
if __name__=="__main__":main()
