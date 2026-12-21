#!/usr/bin/env python3
"""Materialize exact one-function / four-helper Tensor-pair successor; all old limits remain."""
import argparse,ast,difflib,hashlib,json,os,re,stat,types
from pathlib import Path
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def phy(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert p.read_bytes()==b
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in("basis","delta","toolchain","bindings","output"):p.add_argument("--"+k,type=Path,required=True)
 a=p.parse_args();C=a.basis.resolve(strict=True);D=C/"tools/current_runtime/source";O=a.output;O.mkdir(parents=True,exist_ok=False);N=O/"candidate";ledger={};raws={}
 def read(f,wanted=None):
  before=phy(f);b=f.read_bytes();assert phy(f)==before
  if wanted:assert sha(b)==wanted,(str(f),sha(b),wanted)
  ledger[str(f)]={**pin(b),"physical":before};raws[str(f)]=b;return b
 br=read(C/"tools/current_runtime/build.py","7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46");B=types.ModuleType("original_builder");B.__file__=str(C/"tools/current_runtime/build.py");exec(compile(br,B.__file__,"exec"),B.__dict__)
 mr=read(D/"manifest.json");manifest=json.loads(mr);runtime,units,oldsummary=B.check_sources(manifest,D,read);assert sha(runtime)=="902d0b4aad6db4500b1e6f0d72de63f4b2d1bab433a1a51f0993b91465572d65"
 name="complex_scalar_binary_forward_v1";old=read(a.delta/"before"/(name+".hepta"));new=read(a.delta/"after"/(name+".hepta"));assert sha(old)=="1bc92bd5376e243451870943a0eb545e82386d57ff9198a47fbe17924f4ecee1"
 addition={f.stem:read(f)for f in sorted((a.delta/"added").glob("*.hepta"))};assert len(addition)==4
 olddefs=B.parse_source(runtime)["definitions"];assert olddefs[name]==old and not(set(addition)&set(olddefs));assert runtime.count(old)==1
 nr=runtime.replace(old,new)+b"".join(addition[n]for n in sorted(addition));parsed=B.parse_source(nr);assert parsed["functions"]==3774
 inverse=nr
 for n,b in sorted(addition.items()):assert inverse.count(b)==1;inverse=inverse.replace(b,b"")
 assert inverse.replace(new,old)==runtime and inverse.count(new)==1
 defs=parsed["definitions"];assert[n for n in olddefs if defs[n]!=olddefs[n]]==[name]
 def declaration(n):
  b=defs[n].split(b"\n",1)[0]+b"\n";return re.sub(rb"entry\([^)]*\)\n$",b"external()\n",b)
 ns=N/"tools/current_runtime/source";save(ns/"runtime.hepta",nr);save(N/"tools/current_runtime/build.py",br);save(N/"tools/stack_budget/inspect_stack.py",read(C/"tools/stack_budget/inspect_stack.py",B.INSPECTOR))
 manifest.pop("expected_native_sha256",None);manifest["name"]+="-complex-tensor-pair-fma-rank-v2";manifest["runtime"].update(sha256=sha(nr),**{k:parsed[k]for k in("functions","blocks","instructions")})
 records=[];inverses=[]
 for entry,raw,u in units:
  uraw=raw;added_local=sorted(addition)if entry["name"]=="scan3920v1_16"else[];missing=[];export_before=None;export_after=None
  if name in u["definitions"]:assert uraw.count(old)==1;uraw=uraw.replace(old,new)
  if added_local:
   export_before=("exports("+",".join(u["exports"])+")\n").encode();export_after=("exports("+",".join(u["exports"]+added_local)+")\n").encode();assert uraw.count(export_before)==1;uraw=uraw.replace(export_before,export_after);uraw+=b"".join(addition[n]for n in added_local)
  defined=set(u["definitions"])|set(added_local);calls={c.decode()for n in defined for c in B.CALL.findall(defs[n])}if entry["name"]not in B.SUPPORT else set()
  missing=sorted(calls-set(u["signatures"])-defined)
  decls=[declaration(n)for n in missing]
  if decls:
   at=uraw.index(b")\n",uraw.index(b"exports("))+2;uraw=uraw[:at]+b"".join(decls)+uraw[at:]
  v=B.parse_source(uraw,unit=True);assert set(v["exports"])==set(u["exports"])|set(added_local)
  if uraw!=raw:
   back=uraw
   for n in added_local:assert back.count(addition[n])==1;back=back.replace(addition[n],b"")
   for d in decls:assert back.count(d)==1;back=back.replace(d,b"")
   if export_after:assert back.count(export_after)==1;back=back.replace(export_after,export_before)
   if name in u["definitions"]:assert back.count(new)==1;back=back.replace(new,old)
   assert back==raw;entry.pop("expected_object_sha256",None);save(O/"unit-inverses"/(entry["name"]+".before.hepta"),raw);save(O/"unit-inverses"/(entry["name"]+".after.hepta"),uraw)
   inverses.append(dict(name=entry["name"],before=pin(raw),after=pin(uraw),added_definitions=added_local,added_imports=missing,declarations=[d.decode()for d in decls],whole_inverse=True))
  entry["sha256"]=sha(uraw);save(ns/entry["path"],uraw);records.append(dict(name=entry["name"],before=pin(raw),after=pin(uraw),functions=v["functions"],signatures=len(v["signatures"]),blocks=v["blocks"],instructions=v["instructions"],external_calls=sum(c.decode()not in v["definitions"]for b in v["definitions"].values()for c in B.CALL.findall(b))))
 assert [r["name"]for r in inverses]==["scan3920v1_16","scan3920v1_19"]
 nmr=enc(manifest);save(ns/"manifest.json",nmr);save(O/"manifest.before.json",mr);save(O/"manifest.after.json",nmr);save(O/"unit-inverses.json",enc(inverses))
 def reread(f,expected=None):
  b=f.read_bytes()
  if expected:assert sha(b)==expected
  return b
 rebuilt,checked,summary=B.check_sources(manifest,ns,reread);assert rebuilt==nr and len(checked)==31
 external=sum(r["external_calls"]for r in records);assert external<=32768
 for n,wanted in[("stack-module-compiler",B.COMPILER),("stack-linker-session",B.LINKER)]:save(O/"toolchain"/n,read(a.toolchain/n,wanted),0o500)
 python=[];before_line="return self._session._wrap(self._session.native.command(2, operation, left, right))";after_line="if self.dtype in (complex64, complex128) or other.dtype in (complex64, complex128):\n                    operation += 256\n                return self._session._wrap(self._session.native.command(2, operation, left, right))"
 for f in sorted((a.bindings/"heptatorch").glob("*.py")):
  raw=read(f);body=raw
  if f.name=="_tensor.py":
   text=raw.decode();assert text.count(before_line)==1 and after_line not in text;body=text.replace(before_line,after_line).encode();assert body.decode().replace(after_line,before_line).encode()==raw
   oldast=ast.parse(raw);newast=ast.parse(body)
   def entries(tree):
    out={}
    for n in tree.body:
     if isinstance(n,ast.ClassDef):
      for c in n.body:
       if isinstance(c,(ast.FunctionDef,ast.AsyncFunctionDef)):out[n.name+"."+c.name]=ast.dump(c,include_attributes=False)
     else:out[getattr(n,"name",str(n.lineno))]=ast.dump(n,include_attributes=False)
    return out
   oa,na=entries(oldast),entries(newast);assert oa.keys()==na.keys()and[k for k in oa if oa[k]!=na[k]]==["Tensor._binary"]
   save(O/"python-inverse/_tensor.before.py",raw);save(O/"python-inverse/_tensor.after.py",body)
   save(O/"python-inverse/change.json",enc(dict(before=pin(raw),after=pin(body),before_line=before_line,after_line=after_line,whole_file_inverse=True,changed_AST=["Tensor._binary"],unchanged_scalar_branch=True)))
  save(O/"bindings/python/heptatorch"/f.name,body);python.append(dict(name=f.name,before=pin(raw),after=pin(body)))
 assert len(python)==10
 for p,r in ledger.items():assert phy(Path(p))==r["physical"]and Path(p).read_bytes()==raws[p]
 save(O/"inputs-before-after.json",enc(ledger));save(O/"bindings.json",enc(python))
 report=dict(status="PASS_SOURCE_MATERIALIZED_NATIVE_NOT_RUN",source=pin(nr),manifest=pin(nmr),functions=3774,changed_old_functions=["complex_scalar_binary_forward_v1"],added_functions=sorted(addition),unit_inverses=inverses,units=records,external_calls=external,limits=B.LIMITS,all_inputs_unchanged=True,whole_source_inverse=True,whole_unit_inverse=True,source_summary=summary,source33_qualified=False,original35_qualified=False,default_promoted=False,native_compiled=False,native_executed=False)
 save(O/"source-report.json",enc(report));print(json.dumps({k:report[k]for k in("status","source","manifest","functions","external_calls")},sort_keys=True),flush=True)
if __name__=="__main__":main()
