#!/usr/bin/env python3
"""Restore the complete frozen source inputs and replay the original source proofs."""
import argparse,base64,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError("original35 proof replay: "+m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),"absolute direct file")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());before=tuple(getattr(s,k)for k in FIELDS)
  need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"single regular file");raw=f.read()
  need(before==tuple(getattr(os.fstat(f.fileno()),k)for k in FIELDS),"open file stable")
 need(before==tuple(getattr(p.lstat(),k)for k in FIELDS),"named file stable")
 return raw,before
def write(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);need(read(p)[0]==b,"full restored file readback")
def relative(s):
 p=PurePosixPath(s);need(not p.is_absolute() and all(x not in("..",".","")for x in p.parts),"safe relative member");return p
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument("--output",type=Path,required=True);args=a.parse_args()
 O=args.output;need(O.is_absolute() and not O.exists(),"fresh absolute output");O.mkdir(parents=True)
 package=json.loads(read(HERE/"PACKAGE_INPUTS.json")[0]);public_before={}
 for name,want in package["files"].items():
  relative(name);b,ph=read(HERE/name);need(pin(b)=={k:want[k]for k in("bytes","sha256")} and stat.S_IMODE(ph[2])==want["mode"],"complete public input "+name);public_before[name]=ph
 archive=json.loads(read(HERE/"ARCHIVE.json")[0]);payload=[]
 for p in archive["parts"]:
  b,_=read(HERE/p["path"]);need(pin(b)=={k:p[k]for k in("bytes","sha256")} and b.endswith(b"\n") and b.count(b"\n")==1,"complete base64 part")
  payload.append(b[:-1])
 raw=base64.b64decode(b"".join(payload),validate=True);need(pin(raw)==archive["compressed"],"complete compressed input archive")
 tar_raw=lzma.decompress(raw);need(pin(tar_raw)==archive["tar"],"complete decoded tar")
 members=json.loads(read(HERE/"ARCHIVE_MEMBERS.json")[0]);restored=O/"restored";restored.mkdir()
 names=[]
 with tarfile.open(fileobj=io.BytesIO(tar_raw),mode="r:")as t:
  for member in t:
   rel=relative(member.name);need(member.isfile() and member.name not in names and member.name in members["files"],"exact regular member census")
   want=members["files"][member.name];need(member.size==want["bytes"] and member.mode==want["mode"],"exact member bytes/mode")
   stream=t.extractfile(member);need(stream is not None,"complete member body");body=stream.read();need(pin(body)=={k:want[k]for k in("bytes","sha256")},"whole archived member")
   write(restored/str(rel),body,want["mode"]);names.append(member.name)
 need(set(names)==set(members["files"]),"all frozen members restored once")
 before={name:read(restored/name)[1]for name in names}
 bindings=json.loads(read(HERE/"SOURCE_BINDINGS.json")[0])
 mapping={old:str(restored/new)for old,new in bindings["paths"].items()}
 def remap(x):
  if isinstance(x,dict):return{k:remap(v)for k,v in x.items()}
  if isinstance(x,list):return[remap(v)for v in x]
  return mapping.get(x,x)if isinstance(x,str)else x
 results=[]
 for name in("constructor","r3"):
  original=json.loads(read(HERE/"requests"/(name+".json"))[0]);q=remap(original);q["output"]=str(O/name)
  controller=q["controller"]
  # The unchanged controller may read the restored snapshot and Python's own
  # library. Old host workspaces and network/process activity are excluded.
  wrapper=("import os,sys\n"
   +"allowed_root="+repr(str(O.resolve())+os.sep)+"\n"
   +"library_roots=tuple(dict.fromkeys((sys.base_prefix+os.sep,sys.base_exec_prefix+os.sep)))\n"
   +"def check(event,args):\n"
   +" if event=='open' and isinstance(args[0],(str,bytes,os.PathLike)):\n"
   +"  p=os.path.abspath(os.fsdecode(args[0]));inside=p.startswith(allowed_root);flags=args[2] if len(args)>2 and isinstance(args[2],int) else 0\n"
   +"  writable=bool(flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))\n"
   +"  if not inside and (writable or not any(p.startswith(x)for x in library_roots)):raise PermissionError('source proof read outside frozen snapshot: '+p)\n"
   +" if event.startswith('socket.') or event=='subprocess.Popen':raise PermissionError('source proof uses only frozen files')\n"
   +"sys.addaudithook(check)\n"
   +"exec(compile("+repr(controller)+",'frozen-original-controller','exec'),{'__name__':'__main__'})\n")
  p=subprocess.run([sys.executable,"-I","-B","-S","-c",wrapper],input=enc(q),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=restored)
  write(O/(name+".stdout"),p.stdout);write(O/(name+".stderr"),p.stderr)
  need(p.returncode==0,"unchanged "+name+" controller exit")
  value=json.loads(p.stdout);need(value["status"]=="PASS_SOURCE_DOMAIN_ONLY","same original source status")
  if name=="constructor":need(value["original_selected_whole_bodies"]==27,"original 27 selected bodies")
  else:
   result=json.loads(read(O/name/"REPORT.json")[0])
   need(result["actual_functions"]==4171 and result["original_budget_roots"]==10 and result["original_negative_controls_rejected"]==6,"original R3 denominator and controls")
  results.append({"name":name,"exit_code":p.returncode,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"result":value})
 for name,ph in before.items():need(read(restored/name)[1]==ph,"whole restored source/evidence file unchanged")
 for name,ph in public_before.items():need(read(HERE/name)[1]==ph,"whole published input unchanged")
 report={"schema":"heptatorch.r46.original35-independent-source-proofs.public-replay.v1","status":"PASS_SOURCE_PROOFS_ONLY",
  "restored_files":len(names),"restored_bytes":sum(x["bytes"]for x in members["files"].values()),"source_input_files":len(mapping),
  "original_constructor_functions":27,"original_r3_budget_functions":10,"original_r3_negative_controls_rejected":6,
  "frozen_constructor_independent_review_negative_controls":5,"independent_review_reexecuted_in_this_replay":False,
  "results":results,"all_full_bytes_modes_and_nine_fields_stable":True,
  "old_host_paths_inaccessible_to_replayed_controllers":True,"native_execution_performed":False,
  "original35_native_qualified":False,"full_pytorch_rewrite_complete":False}
 write(O/"REPORT.json",enc(report))
 print(json.dumps({"status":report["status"],"report":{"path":str(O/"REPORT.json"),**pin(enc(report))},"files":len(names)},sort_keys=True))
 return 0
if __name__=="__main__":raise SystemExit(main())
