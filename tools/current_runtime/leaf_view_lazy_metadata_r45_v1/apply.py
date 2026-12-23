#!/usr/bin/env python3
"""Apply or reverse the complete native leaf-state metadata client transform."""
import argparse,ast,hashlib,json,os,stat,sys
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument("--basis",type=Path,required=True);a.add_argument("--output",type=Path,required=True);a.add_argument("--reverse",action="store_true");args=a.parse_args()
 assert args.basis.is_absolute()and args.output.is_absolute()and not args.output.exists()and args.basis!=args.output and args.basis not in args.output.parents and args.output not in args.basis.parents
 P=Path(__file__).resolve().parent;watch={}
 def read(p,expected=None):
  assert not any(q.is_symlink()for q in(p,*p.parents));s=p.lstat();f=[getattr(s,k)for k in F];assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=p.read_bytes();assert f==[getattr(p.lstat(),k)for k in F]
  if expected:assert pin(b)=={k:expected[k]for k in("bytes","sha256")}
  if str(p)in watch:assert watch[str(p)]==(b,f)
  watch[str(p)]=(b,f);return b
 def put(p,b,mode=0o644):
  p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  p.chmod(mode);assert p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==mode
 read(Path(__file__).resolve());c=json.loads(read(P/"CONTRACT.json"));oldside,newside=("after","before")if args.reverse else("before","after");old,new=c[oldside],c[newside]
 assert len(old)==len(new)==14 and set(old)==set(new)=={p.name for p in args.basis.iterdir()}
 values={}
 for n,e in old.items():
  b=read(args.basis/n,e);assert stat.S_IMODE((args.basis/n).stat().st_mode)==e["mode"];target=b
  if n in c["changes"]:
   item=c["changes"][n];before=read(P/item[oldside]["path"],item[oldside]);after=read(P/item[newside]["path"],item[newside]);assert b==before
   edits=list(reversed(item["edits"]))if args.reverse else item["edits"]
   for x in edits:
    a,z=(x["after"],x["before"])if args.reverse else(x["before"],x["after"]);a,z=a.encode(),z.encode();assert target.count(a)==x.get("count",1);target=target.replace(a,z)
   assert target==after
  assert pin(target)=={k:new[n][k]for k in("bytes","sha256")};compile(target,n,"exec");values[n]=target
 args.output.mkdir(mode=0o700);module=args.output/"heptatorch";module.mkdir()
 for n,b in values.items():put(module/n,b,new[n]["mode"])
 index={n:pin(b)for n,b in values.items()};put(args.output/"client-index.json",enc(index))
 for p,(b,f)in watch.items():assert Path(p).read_bytes()==b and [getattr(Path(p).lstat(),k)for k in F]==f
 report={"status":"PASS_COMPLETE_CLIENT_TRANSFORM_ONLY","direction":"reverse"if args.reverse else"forward","files":14,"changed_modules":sorted(c["changes"]),"other_12_modules_byte_identical":True,"index":pin(enc(index)),"all_inputs_bytes_and_nine_fields_unchanged":True,"native_executed":False}
 put(args.output/"report.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
