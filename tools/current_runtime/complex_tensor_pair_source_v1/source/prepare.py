#!/usr/bin/env python3
"""Reconstruct the exact checked Tensor-pair successor and final whole-function placement."""
import argparse,base64,gzip,hashlib,json,os,re,stat,types
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def phys(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert p.read_bytes()==b
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("basis","toolchain","output"):ap.add_argument("--"+k,type=Path,required=True)
 a=ap.parse_args();C=a.basis.resolve(strict=True);S=C/"tools/current_runtime/source";O=a.output;O.mkdir(parents=True,exist_ok=False);N=O/"candidate";NS=N/"tools/current_runtime/source";ledger={};raws={}
 def read(p,wanted=None):
  q=phys(p);b=p.read_bytes();assert phys(p)==q
  if wanted:assert sha(b)==wanted,(str(p),sha(b),wanted)
  ledger[str(p)]={**pin(b),"physical":q};raws[str(p)]=b;return b
 br=read(C/"tools/current_runtime/build.py","7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46")
 B=types.ModuleType("builder");B.__file__=str(C/"tools/current_runtime/build.py");exec(compile(br,B.__file__,"exec"),B.__dict__)
 mr=read(S/"manifest.json");m=json.loads(mr);runtime,units,previous=B.check_sources(m,S,read)
 assert sha(runtime)=="902d0b4aad6db4500b1e6f0d72de63f4b2d1bab433a1a51f0993b91465572d65"
 defs=B.parse_source(runtime)["definitions"];oldf=defs["complex_scalar_binary_forward_v1"];oldg=defs["complex_command_refusal_v1"]
 modules=[]
 for name in("pair_codegen","guard_codegen"):
  code=read(P/"source"/(name+".py"));mod=types.ModuleType(name);exec(compile(code,str(P/"source"/(name+".py")),"exec"),mod.__dict__);modules.append(mod)
 (newf,forward_inverse),added=modules[0].generated(oldf);newg,guard_inverse=modules[1].generated(oldg)
 assert len(added)==4 and not(set(added)&set(defs))
 nr=runtime.replace(oldf,newf).replace(oldg,newg)+b"".join(added[n]for n in sorted(added))
 assert sha(nr)=="39915600f15a22da53554ac003fcef0dd2200e5fa976172ea0dc0d9f4817beaf"
 back=nr
 for n,b in sorted(added.items()):assert back.count(b)==1;back=back.replace(b,b"")
 assert back.count(newf)==1 and back.count(newg)==1
 assert back.replace(newf,oldf).replace(newg,oldg)==runtime
 parsed=B.parse_source(nr);nd=parsed["definitions"];assert len(nd)==3774
 assert sorted(n for n in defs if defs[n]!=nd[n])==["complex_command_refusal_v1","complex_scalar_binary_forward_v1"]
 for n,b in {**added,"complex_scalar_binary_forward_v1":newf,"complex_command_refusal_v1":newg}.items():
  path=P/"delta"/("added"if n in added else"after")/(n+".hepta");assert read(path)==b
 index=json.loads(read(P/"source/unit-recipes-index.json"));packed=b""
 for entry in index["parts"]:
  raw=read(P/"source"/entry["path"],entry["sha256"]);assert len(raw)==entry["bytes"];packed+=raw
 compressed=base64.b85decode(packed);assert pin(compressed)==index["compressed"]
 recipe_raw=gzip.decompress(compressed);assert pin(recipe_raw)==index["decoded"];recipes=json.loads(recipe_raw)
 basis={e["name"]:(e,b,u)for e,b,u in units};assert len(basis)==31
 def render(recipe,definitions):
  out=[]
  for item in recipe:
   if item[0]=="literal":out.append(item[1].encode())
   elif item[0]=="runtime":out.append(definitions[item[1]])
   elif item[0]=="basis":out.append(basis[item[1]][2]["definitions"][item[2]])
   else:raise AssertionError(item[0])
  return b"".join(out)
 after_manifest=read(P/"source/manifest.after.json","3927596621bfeec525544d6935436381e23a2e3df59b04af856cd8bc302e6436");nm=json.loads(after_manifest)
 assert len(nm["units"])==31 and [e["name"]for e in nm["units"]]==[e["name"]for e in m["units"]]
 save(NS/"runtime.hepta",nr);save(NS/"manifest.json",after_manifest);save(N/"tools/current_runtime/build.py",br);save(N/"tools/stack_budget/inspect_stack.py",read(C/"tools/stack_budget/inspect_stack.py",B.INSPECTOR))
 unit_rows=[]
 for entry in nm["units"]:
  name=entry["name"];r=recipes["units"][name];oldentry,oldraw,oldu=basis[name]
  assert render(r["before"],defs)==oldraw and pin(oldraw)==r["before_pin"]
  body=render(r["after"],nd);assert pin(body)==r["after_pin"]and sha(body)==entry["sha256"]
  actual=B.parse_source(body,unit=True)
  if name not in B.SUPPORT:
   for n,b in actual["definitions"].items():assert b==nd[n]
  restore_defs={n:(defs[n]if n in defs else b)for n,b in nd.items()}
  assert render(r["before"],restore_defs)==oldraw
  save(NS/entry["path"],body);unit_rows.append(dict(name=name,before=pin(oldraw),after=pin(body),full_before_and_after_reconstructed=True,whole_unit_inverse=True,external_calls=sum(c.decode()not in actual["definitions"]for b in actual["definitions"].values()for c in B.CALL.findall(b))))
 def reread(p,wanted=None):
  b=p.read_bytes()
  if wanted:assert sha(b)==wanted
  return b
 rebuilt,checked,summary=B.check_sources(nm,NS,reread);assert rebuilt==nr and len(checked)==31
 assert sum(r["external_calls"]for r in unit_rows)==31728
 for n,h in[("stack-module-compiler",B.COMPILER),("stack-linker-session",B.LINKER)]:save(O/"toolchain"/n,read(a.toolchain/n,h),0o500)
 change=json.loads(read(P/"python-delta/change.json"));before=read(P/"python-delta/_tensor.before.py");after=read(P/"python-delta/_tensor.after.py")
 assert pin(before)==change["before"]and pin(after)==change["after"]
 assert before.decode().count(change["before_line"])==1
 assert before.decode().replace(change["before_line"],change["after_line"]).encode()==after
 assert after.decode().replace(change["after_line"],change["before_line"]).encode()==before
 expected={e["name"]:{"bytes":e["bytes"],"sha256":e["sha256"]}for e in json.loads(read(P/"evidence/bindings.json"))};bindings=[]
 for p in sorted((P/"basis-bindings/python/heptatorch").glob("*.py")):
  raw=read(p);body=raw
  if p.name=="_tensor.py":assert raw==before;body=after
  assert pin(body)==expected[p.name];save(O/"bindings/python/heptatorch"/p.name,body);bindings.append(dict(name=p.name,**pin(body)))
 assert len(bindings)==10
 for p,r in ledger.items():assert phys(Path(p))==r["physical"]and Path(p).read_bytes()==raws[p]
 report=dict(status="PASS_EXACT_SOURCE_RECONSTRUCTION",source_before=pin(runtime),source=pin(nr),manifest=pin(after_manifest),functions=3774,changed_old_functions=["complex_scalar_binary_forward_v1","complex_command_refusal_v1"],added_functions=sorted(added),units=unit_rows,external_calls=31728,whole_source_inverse=True,whole_unit_inverse=True,all_inputs_physically_unchanged=True,limits=B.LIMITS,source_summary=summary,native_compiled=False,native_executed=False,source33_qualified=False,original35_qualified=False,default_promoted=False,full_rewrite_complete=False)
 save(O/"source-report.json",enc(report));save(O/"inputs-before-after.json",enc(ledger));save(O/"bindings.json",enc(bindings))
 print(json.dumps({k:report[k]for k in("status","source","manifest","external_calls")}),flush=True)
if __name__=="__main__":main()
