#!/usr/bin/env python3
"""Apply or reverse the pinned thirteen-module sum-overload frontend layer."""
import argparse,ast,hashlib,json,os,stat,sys
from pathlib import Path
if not __debug__ or not(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
 raise SystemExit("use unoptimized python3 -I -S -B")
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watched={}
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return{"bytes":len(b),"sha256":sha(b)}
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute direct path")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,"rb")as f:
  s=os.fstat(f.fileno());before={k:str(getattr(s,k))for k in P};need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single regular input")
  b=f.read();need(before=={k:str(getattr(os.fstat(f.fileno()),k))for k in P},"open identity unchanged")
 need(before=={k:str(getattr(p.lstat(),k))for k in P},"path identity unchanged")
 if expected:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"exact input pin")
 row={**pin(b),"physical":before};need(str(p)not in watched or watched[str(p)]==row,"input unchanged");watched[str(p)]=row;return b
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--basis",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True);ap.add_argument("--reverse",action="store_true");a=ap.parse_args()
 H=Path(__file__).absolute().parent;B=a.basis.absolute();O=a.output.absolute()
 need(not O.exists()and B!=O and B not in O.parents and O not in B.parents,"new separate output")
 for p in(H,B,O):need(not any(x.is_symlink()for x in(p,*p.parents)),"no directory symlinks")
 ir=read(H/"INPUTS.json");need(sha(ir)==a.inputs_sha256,"fixed INPUTS digest");idx=json.loads(ir)
 need(idx["schema"]=="heptatorch.sum-overloads32-source-inputs.r40.v1","input schema");payload={}
 for n,row in idx["files"].items():
  r=Path(n);need(not r.is_absolute()and".."not in r.parts and bool(r.parts),"safe package member");payload[n]=read(H/r,row)
 need(payload["apply_frontend.py"]==read(Path(__file__).absolute()),"running frontend script bound")
 c=json.loads(payload["FRONTEND.json"]);need(c["schema"]=="heptatorch.sum-overloads32-frontend.r40.v1","frontend contract")
 src,dst=("target","parent")if a.reverse else("parent","target");before={}
 for n,row in c[src]["modules"].items():
  need(Path(n).name==n,"module basename");before[n]=read(B/n,row)
 need(len(before)==13,"complete thirteen modules");files=dict(before)
 old,new=payload[c[src]["tensor"]],payload[c[dst]["tensor"]];need(files["_tensor.py"]==old,"complete old Tensor")
 files["_tensor.py"]=new;need(set(files)==set(c[dst]["modules"]),"same complete module set")
 for n,b in files.items():need(pin(b)==c[dst]["modules"][n],"target whole module");ast.parse(b)
 for p,r in list(watched.items()):read(Path(p),r);need(watched[p]==r,"all inputs stable before writes")
 os.umask(0o077);O.mkdir(parents=True,mode=0o700,exist_ok=False);records={}
 for n,b in files.items():
  p=O/n
  with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
  need(read(p)==b,"whole output readback");records[n]=watched[str(p)]
 need(sorted(p.name for p in O.iterdir())==sorted(files),"exact output membership")
 for p,r in list(watched.items()):read(Path(p),r);need(watched[p]==r,"all bytes and nine fields unchanged")
 print(json.dumps({"schema":"heptatorch.sum-overloads32-frontend-apply.r40.v1","status":"PASS_EXACT_THIRTEEN_MODULES","direction":"reverse"if a.reverse else"forward","modules":records,"all_input_and_output_bytes_and_nine_fields_unchanged":True,"native_executed":False,"Torch_executed":False,"qualification_transferred":False},sort_keys=True))
if __name__=="__main__":main()
