#!/usr/bin/env python3
import argparse,hashlib,json,os,re,stat,types
from pathlib import Path
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert p.read_bytes()==b
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in("basis","generator","toolchain","bindings","output"):p.add_argument("--"+k,type=Path,required=True)
 a=p.parse_args();C=a.basis.resolve(strict=True);S=C/"tools/current_runtime/source";O=a.output;O.mkdir(parents=True,exist_ok=False);N=O/"candidate";NS=N/"tools/current_runtime/source";ledger={};raws={}
 def read(f,wanted=None):
  q=physical(f);b=f.read_bytes();assert physical(f)==q
  if wanted:assert sha(b)==wanted,(str(f),sha(b),wanted)
  ledger[str(f)]={**pin(b),"physical":q};raws[str(f)]=b;return b
 br=read(C/"tools/current_runtime/build.py","7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46");B=types.ModuleType("original_builder");B.__file__=str(C/"tools/current_runtime/build.py");exec(compile(br,B.__file__,"exec"),B.__dict__)
 mr=read(S/"manifest.json","bfa132aeb2529c7252990266d859f765e28b065289f7e562934b9a2d7aff098c");m=json.loads(mr);runtime,units,previous=B.check_sources(m,S,read);assert sha(runtime)=="63b6b55e11de70a41d504d55fd6cbcefbf36c82855bdb208eb57077bbb4272af"
 gr=read(a.generator);G=types.ModuleType("generator");exec(compile(gr,str(a.generator),"exec"),G.__dict__)
 name="complex_command_refusal_v1";defs=B.parse_source(runtime)["definitions"];old=defs[name];new,change=G.generated(old);assert runtime.count(old)==1;nr=runtime.replace(old,new);assert nr.count(new)==1 and nr.replace(new,old)==runtime
 parsed=B.parse_source(nr);nd=parsed["definitions"];assert len(nd)==3774 and [n for n in defs if defs[n]!=nd[n]]==[name]
 save(NS/"runtime.hepta",nr);save(N/"tools/current_runtime/build.py",br);save(N/"tools/stack_budget/inspect_stack.py",read(C/"tools/stack_budget/inspect_stack.py",B.INSPECTOR))
 save(O/"delta/before"/(name+".hepta"),old);save(O/"delta/after"/(name+".hepta"),new);save(O/"delta/source-change.json",enc(change));save(O/"delta/guard_codegen.py",gr)
 def declaration(b):return re.sub(rb"entry\([^)]*\)\n$",b"external()\n",b.split(b"\n",1)[0]+b"\n")
 olddecl,newdecl=declaration(old),declaration(new)
 m.pop("expected_native_sha256",None);m["name"]+="-pair-rank-boundary-v1";m["runtime"].update(sha256=sha(nr),**{k:parsed[k]for k in("functions","blocks","instructions")})
 records=[];inverse=[]
 for entry,raw,u in units:
  body=raw;decl_changed=False;added=[]
  if name in u["definitions"]:assert body.count(old)==1;body=body.replace(old,new)
  elif name in u["signatures"]:
   assert body.count(olddecl)==1;body=body.replace(olddecl,newdecl);decl_changed=True
  if entry["name"] not in B.SUPPORT:
   calls={c.decode()for n in u["definitions"]for c in B.CALL.findall(nd[n])}
   missing=sorted(calls-set(u["signatures"])-set(u["definitions"]))
   added=[declaration(nd[n])for n in missing]
   if added:
    at=body.index(b")\n",body.index(b"exports("))+2;body=body[:at]+b"".join(added)+body[at:]
  else:missing=[]
  v=B.parse_source(body,unit=True);assert v["exports"]==u["exports"] and set(v["definitions"])==set(u["definitions"])
  if body!=raw:
   back=body
   for d in added:assert back.count(d)==1;back=back.replace(d,b"")
   if decl_changed:assert back.count(newdecl)==1;back=back.replace(newdecl,olddecl)
   if name in u["definitions"]:assert back.count(new)==1;back=back.replace(new,old)
   assert back==raw;entry.pop("expected_object_sha256",None)
   save(O/"unit-inverses"/(entry["name"]+".before.hepta"),raw);save(O/"unit-inverses"/(entry["name"]+".after.hepta"),body)
   inverse.append(dict(name=entry["name"],before=pin(raw),after=pin(body),body_replaced=name in u["definitions"],declaration_renamed=decl_changed,added_imports=missing,whole_inverse=True))
  entry["sha256"]=sha(body);save(NS/entry["path"],body);records.append(dict(name=entry["name"],before=pin(raw),after=pin(body),functions=v["functions"],signatures=len(v["signatures"]),blocks=v["blocks"],instructions=v["instructions"],external_calls=sum(c.decode()not in v["definitions"]for b in v["definitions"].values()for c in B.CALL.findall(b))))
 nmr=enc(m);save(NS/"manifest.json",nmr);save(O/"manifest.before.json",mr);save(O/"manifest.after.json",nmr);save(O/"unit-inverses.json",enc(inverse))
 def reread(f,wanted=None):
  b=f.read_bytes()
  if wanted:assert sha(b)==wanted
  return b
 rebuilt,checked,summary=B.check_sources(m,NS,reread);assert rebuilt==nr and len(checked)==31
 calls=sum(r["external_calls"]for r in records);assert calls<=32768
 for n,h in[("stack-module-compiler",B.COMPILER),("stack-linker-session",B.LINKER)]:save(O/"toolchain"/n,read(a.toolchain/n,h),0o500)
 bindings=[]
 for f in sorted((a.bindings/"heptatorch").glob("*.py")):
  b=read(f)
  if f.name=="_tensor.py":assert sha(b)=="0fdcea8cc392382be0a694ae1b6352223f94f2c52509f45f4496a2b4ad9777f3"
  save(O/"bindings/python/heptatorch"/f.name,b);bindings.append(dict(name=f.name,**pin(b)))
 assert len(bindings)==10
 for p,r in ledger.items():assert physical(Path(p))==r["physical"]and Path(p).read_bytes()==raws[p]
 report=dict(status="PASS_SOURCE_CHECK_ONLY",source_before=pin(runtime),source=pin(nr),manifest=pin(nmr),functions=3774,changed_old_functions=[name],added_functions=[],units=records,unit_inverses=inverse,external_calls=calls,limits=B.LIMITS,source_summary=summary,whole_source_inverse=True,whole_unit_inverse=True,all_input_physical_identities_unchanged=True,native_compiled=False,native_executed=False,source33_qualified=False,original35_qualified=False,default_promoted=False)
 save(O/"bindings.json",enc(bindings));save(O/"inputs-before-after.json",enc(ledger));save(O/"source-report.json",enc(report))
 print(json.dumps({k:report[k]for k in("status","source","manifest","functions","external_calls")}),flush=True)
if __name__=="__main__":main()
