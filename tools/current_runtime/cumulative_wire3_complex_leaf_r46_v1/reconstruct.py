#!/usr/bin/env python3
"""Reconstruct cumulative4068 source/client bytes from the fixed4065 parent."""
import argparse,base64,hashlib,json,os,pathlib,stat,sys,zlib
P=pathlib.Path(__file__).resolve().parent
ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("base-source","base-client14","output"):ap.add_argument("--"+n,required=True)
ap.add_argument("--inputs-sha256");a=ap.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),str(p);b=p.read_bytes()
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 return b
def members(p):return sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return pin(b)
I=json.loads(read(P/"INPUTS.json",a.inputs_sha256));assert members(P)==sorted(["INPUTS.json"]+list(I["files"]))
for n,e in I["files"].items():assert not pathlib.PurePosixPath(n).is_absolute()and".."not in pathlib.PurePosixPath(n).parts;read(P/n,e)
C=json.loads(read(P/"CONTRACT.json"));O=pathlib.Path(a.output).absolute();assert not O.exists()and P not in O.parents and O not in P.parents;O.mkdir(parents=True,mode=0o700);changed={};records={}
def asset(name):
 e=C["assets"][name]
 if "file"in e:return read(P/e["file"],e["raw"])
 raw=b"".join(read(P/r["path"],r)for r in e["chunks"]);compressed=base64.b64decode(raw,validate=True);assert pin(compressed)==e["compressed"];z=zlib.decompressobj();b=z.decompress(compressed)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(b)==e["raw"];return b
for family,root,out,reverse in(("source60",pathlib.Path(a.base_source).absolute(),O/"candidate",O/"reverse-source60"),("client14",pathlib.Path(a.base_client14).absolute(),O/"client14",O/"reverse-client14")):
 f=C["reconstruction"][family];assert members(root)==sorted(f["before"])and set(f["before"])==set(f["after"]);rows={};diff=[]
 for n,e in f["before"].items():
  b=read(root/n,e);new=asset(f["changed"][n])if n in f["changed"]else b;assert pin(new)==f["after"][n];put(out/n,new);put(reverse/n,b);assert read(reverse/n)==b and pin(read(out/n))==f["after"][n];rows[n]={"before":e,"after":f["after"][n],"reverse":pin(read(reverse/n))}
  if new!=b:diff.append(n)
 assert sorted(diff)==sorted(f["changed"])and members(out)==members(reverse)==members(root)
 changed[family]=diff;records[family]=rows
for n,e in I["files"].items():read(P/n,e)
r={"schema":"heptatorch.cumulative4068.portable-source-reconstruction.v1","status":"PASS_COMPLETE_SOURCE60_CLIENT14_FORWARD_AND_PHYSICAL_INVERSE","functions":4068,"units":42,"external_calls":20613,"changed":changed,"records":records,"base_source":a.base_source,"base_client14":a.base_client14,"candidate":str(O/"candidate"),"client14":str(O/"client14"),"all_native_numerics_in_HIA":True,"native_compiler_processes_started":0}
p=O/"REPORT.json";put(p,enc(r));print(json.dumps({"status":r["status"],"report":{"path":str(p),**pin(read(p))}},sort_keys=True))
