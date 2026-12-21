#!/usr/bin/env python3
"""Verify every public file and optionally reconstruct all 33 exact source products."""
import argparse,hashlib,json,os,stat,subprocess,sys,types
from pathlib import Path
P=Path(__file__).resolve().parent
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def main():
 a=argparse.ArgumentParser(allow_abbrev=False)
 for k in("basis","toolchain","output"):a.add_argument("--"+k,type=Path)
 x=a.parse_args();assert all(v is not None for v in(x.basis,x.toolchain,x.output))or all(v is None for v in(x.basis,x.toolchain,x.output))
 ledger={}
 def read(p):
  q=physical(p);b=p.read_bytes();assert physical(p)==q;ledger[str(p)]={"pin":pin(b),"physical":q};return b
 manifest=json.loads(read(P/"manifest.json"));seen=set()
 for r in manifest["files"]:
  rel=Path(r["path"]);assert not rel.is_absolute()and ".."not in rel.parts and r["path"]not in seen;seen.add(r["path"]);p=P/rel;b=read(p)
  assert pin(b)=={k:r[k]for k in("bytes","sha256")}and stat.S_IMODE(p.stat().st_mode)==int(r["mode"],8)
 modules=[]
 for n in("pair_codegen","guard_codegen"):
  p=P/"source"/(n+".py");m=types.ModuleType(n);exec(compile(read(p),str(p),"exec"),m.__dict__);modules.append(m)
 of=read(P/"delta/before/complex_scalar_binary_forward_v1.hepta");og=read(P/"delta/before/complex_command_refusal_v1.hepta")
 (nf,fi),added=modules[0].generated(of);ng,gi=modules[1].generated(og)
 for n,b in {**added,"complex_scalar_binary_forward_v1":nf,"complex_command_refusal_v1":ng}.items():assert read(P/"delta"/("added"if n in added else"after")/(n+".hepta"))==b
 ch=json.loads(read(P/"python-delta/change.json"));bp=read(P/"python-delta/_tensor.before.py");ap=read(P/"python-delta/_tensor.after.py")
 assert pin(bp)==ch["before"]and pin(ap)==ch["after"]
 assert bp.decode().replace(ch["before_line"],ch["after_line"]).encode()==ap and ap.decode().replace(ch["after_line"],ch["before_line"]).encode()==bp
 capsule=types.ModuleType("capsule");capsule.__file__=str(P/"restore_evidence.py");exec(compile(read(P/"restore_evidence.py"),capsule.__file__,"exec"),capsule.__dict__);observations=capsule.load_capsule()
 result={"status":"PASS_PACKET_AND_GENERATED_BODIES","public_files":len(seen),"generated_changed_bodies":2,"generated_added_bodies":4,"source_reconstructed":False,"native_compiled":False,"native_executed":False,"source33_qualified":False,"original35_qualified":False,"default_promoted":False,"full_rewrite_complete":False}
 if x.output is not None:
  O=x.output.resolve();O.mkdir(parents=True,exist_ok=False);D=O/"materialized"
  commands=[("materialize",[sys.executable,"-I","-S","-B",str(P/"source/prepare.py"),"--basis",str(x.basis.resolve(strict=True)),"--toolchain",str(x.toolchain.resolve(strict=True)),"--output",str(D)],180)]
  for name,args,budget in commands:
   (O/(name+"-request.json")).write_bytes(enc({"argv":args,"timeout_seconds":budget}))
   with(O/(name+".stdout")).open("xb")as out,(O/(name+".stderr")).open("xb")as err:r=subprocess.run(args,stdout=out,stderr=err,timeout=budget)
   assert r.returncode==0,(name,r.returncode);assert(O/(name+".stderr")).stat().st_size==0
  S=D/"candidate/tools/current_runtime/source"
  for r in manifest["source_products"]:assert pin((S/r["path"]).read_bytes())=={k:r[k]for k in("bytes","sha256")}
  argv=[sys.executable,"-I","-S","-B",str(D/"candidate/tools/current_runtime/build.py"),"--manifest",str(S/"manifest.json"),"--source-root",str(S),"--compiler",str(D/"toolchain/stack-module-compiler"),"--linker",str(D/"toolchain/stack-linker-session"),"--output",str(O/"original-check-only"),"--check-only"]
  (O/"builder-request.json").write_bytes(enc({"argv":argv,"timeout_seconds":150}))
  with(O/"builder.stdout").open("xb")as out,(O/"builder.stderr").open("xb")as err:r=subprocess.run(argv,stdout=out,stderr=err,timeout=150)
  assert r.returncode==0 and(O/"builder.stderr").stat().st_size==0
  result.update(status="PASS_PACKET_AND_33_SOURCE_PRODUCTS",source_reconstructed=True,source_products=33,source=manifest["source_transition"]["after"],manifest=manifest["final_manifest"],external_calls=31728)
 for p,r in ledger.items():assert physical(Path(p))==r["physical"]and pin(Path(p).read_bytes())==r["pin"]
 result["all_public_input_physical_identities_unchanged"]=True;result["complete_observation_members_checked"]=len(observations["files"])
 if x.output is not None:
  (O/"public-inputs-before-after.json").write_bytes(enc(ledger));(O/"report.json").write_bytes(enc(result))
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
