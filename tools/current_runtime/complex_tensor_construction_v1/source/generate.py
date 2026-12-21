#!/usr/bin/env python3
"""Exact rank-0 guard removal, preserving the complete constructor validation chain."""
import argparse,ast,difflib,hashlib,json,os,stat,types
from pathlib import Path
OLD_SOURCE="dfa963f4196171850ac710d23aa2652106493438875275e83ebffb610db966c6"
OLD_MANIFEST="dc830547d1c778549b0f9748d364d96b8338a9cf84a1fff10c17d1f50470e08b"
FUNCTION="scalar_previous_typed_from_wire"
OLD_BODY="2d097ada9ab7e4d0884a23d3c72020f66c78b983a9914682b3300e3f05dfc557"
BUILDER="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
INSPECTOR="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert p.read_bytes()==b
def native_body(old):
 text=old.decode();start=text.index("block complex_rank(");end=text.index("block b11(",start)
 removed=text[start:end];assert removed.count("\nblock ")==1 and removed.endswith("  ret(cwresult)\n")
 before="  branch v99 b11(v83,v84) complex_rank(v83,v84,v85,v86,v87,v88,v91,v94)\n"
 after="  branch v99 b11(v83,v84) b12(v83,v84,v85,v86,v87,v88,v91,v94)\n"
 assert text[:start].count(before)==1
 new=(text[:start].replace(before,after)+text[end:]).encode()
 restored=new.decode().replace(after,before);at=restored.index("block b11(");restored=restored[:at]+removed+restored[at:]
 assert restored.encode()==old and new[new.index(b"block b11("):]==old[end:]
 return new,dict(removed_blocks=removed,before_edge=before,after_edge=after,preserved_suffix_bytes=len(old)-end)
def python_delta(name,raw):
 text=raw.decode();changes=[]
 if name=="_tensor.py":
  edits=[
   ('    if not isinstance(data, numbers.Real):\n        raise TypeError("tensor data must contain real numbers or booleans")\n',
    '    if not isinstance(data, numbers.Complex):\n        raise TypeError("tensor data must contain real or complex numbers or booleans")\n'),
   ('    if not values or any(not isinstance(x, numbers.Integral) for x in values):\n',
    '    if any(isinstance(x, numbers.Complex) and not isinstance(x, numbers.Real) for x in values):\n        return complex64\n    if not values or any(not isinstance(x, numbers.Integral) for x in values):\n'),
   ('    if dtype in (complex64, complex128) and shape:\n        raise NotImplementedError("complex literal construction currently requires a scalar shape")\n','')]
 elif name=="_rankn.py":
  edits=[('raise NotImplementedError("complex literal construction currently requires a scalar shape")',
          'raise NotImplementedError("complex literal construction supports ranks 0 through 4")')]
 else:return raw,changes
 for old,new in edits:
  assert text.count(old)==1;(changes.append(dict(before=old,after=new,count=1)));text=text.replace(old,new)
 rebuilt=text
 for row in reversed(changes):
  if row["after"]:assert rebuilt.count(row["after"])==1;rebuilt=rebuilt.replace(row["after"],row["before"])
  else:
   anchor='    if requires_grad and dtype not in (float32, float64):\n';assert rebuilt.count(anchor)==1;rebuilt=rebuilt.replace(anchor,row["before"]+anchor)
 assert rebuilt.encode()==raw
 ast.parse(text);oldast=ast.parse(raw);newast=ast.parse(text)
 allowed={"_flatten","_dtype","_literal"}if name=="_tensor.py"else{"literal_commands"}
 oldnodes={getattr(n,"name",str(i)):ast.dump(n,include_attributes=False)for i,n in enumerate(oldast.body)}
 newnodes={getattr(n,"name",str(i)):ast.dump(n,include_attributes=False)for i,n in enumerate(newast.body)}
 assert oldnodes.keys()==newnodes.keys()and{n for n in oldnodes if oldnodes[n]!=newnodes[n]}==allowed
 return text.encode(),changes
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--basis",type=Path,required=True);p.add_argument("--toolchain",type=Path,required=True)
 p.add_argument("--bindings",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 C=a.basis.resolve(strict=True);S=C/"tools/current_runtime/source";O=a.output;O.mkdir(parents=True,exist_ok=False);N=O/"candidate";ledger={};raws={}
 def read(f,wanted=None):
  before=physical(f);b=f.read_bytes();assert before==physical(f)
  if wanted:assert sha(b)==wanted,(str(f),sha(b),wanted)
  ledger[str(f)]=dict(**pin(b),physical=before);raws[str(f)]=b;return b
 br=read(C/"tools/current_runtime/build.py",BUILDER);B=types.ModuleType("original_builder");B.__file__=str(C/"tools/current_runtime/build.py");exec(compile(br,B.__file__,"exec"),B.__dict__)
 mr=read(S/"manifest.json",OLD_MANIFEST);manifest=json.loads(mr);runtime,units,summary=B.check_sources(manifest,S,read);assert sha(runtime)==OLD_SOURCE
 olddefs=B.parse_source(runtime)["definitions"];old=olddefs[FUNCTION];assert sha(old)==OLD_BODY
 new,description=native_body(old);assert runtime.count(old)==1;nr=runtime.replace(old,new);assert nr.count(new)==1 and nr.replace(new,old)==runtime
 parsed=B.parse_source(nr);newdefs=parsed["definitions"];assert olddefs.keys()==newdefs.keys()and[n for n in olddefs if olddefs[n]!=newdefs[n]]==[FUNCTION]
 save(O/"delta/before"/(FUNCTION+".hepta"),old);save(O/"delta/after"/(FUNCTION+".hepta"),new)
 save(N/"tools/current_runtime/build.py",br,stat.S_IMODE((C/"tools/current_runtime/build.py").stat().st_mode))
 save(N/"tools/stack_budget/inspect_stack.py",read(C/"tools/stack_budget/inspect_stack.py",INSPECTOR))
 save(N/"tools/current_runtime/source/runtime.hepta",nr)
 manifest["name"]+="-complex-construction-rank0-4-v1";manifest["runtime"].update(sha256=sha(nr),**{k:parsed[k]for k in("functions","blocks","instructions")})
 assert "expected_native_sha256"not in manifest
 rows=[];changed=[]
 for entry,raw,u in units:
  updated=raw
  if FUNCTION in u["definitions"]:
   assert raw.count(old)==1;updated=raw.replace(old,new);assert updated.replace(new,old)==raw;changed.append(entry["name"])
   assert "expected_object_sha256"not in entry
   save(O/"delta"/(entry["name"]+".before.hepta"),raw);save(O/"delta"/(entry["name"]+".after.hepta"),updated)
  v=B.parse_source(updated,unit=True);entry["sha256"]=sha(updated);save(N/"tools/current_runtime/source"/entry["path"],updated)
  assert u["signatures"]==v["signatures"]and u["exports"]==v["exports"]
  rows.append(dict(name=entry["name"],old=pin(raw),new=pin(updated),functions=v["functions"],blocks=v["blocks"],instructions=v["instructions"],signatures=len(v["signatures"]),
   external_calls=sum(g.decode()not in v["definitions"]for body in v["definitions"].values()for g in B.CALL.findall(body))))
 assert len(changed)==1
 nmr=enc(manifest);save(N/"tools/current_runtime/source/manifest.json",nmr);save(O/"delta/manifest.before.json",mr);save(O/"delta/manifest.after.json",nmr)
 def reread(f,expected=None):
  b=f.read_bytes()
  if expected:assert sha(b)==expected
  return b
 rebuilt,validated,news=B.check_sources(manifest,N/"tools/current_runtime/source",reread)
 assert rebuilt==nr and len(validated)==31;external=sum(r["external_calls"]for r in rows);assert external<=32768
 for name,wanted in[("stack-module-compiler",B.COMPILER),("stack-linker-session",B.LINKER)]:save(O/"toolchain"/name,read(a.toolchain/name,wanted),0o500)
 pythonchanges=[]
 for f in sorted((a.bindings/"heptatorch").glob("*.py")):
  raw=read(f);updated,edits=python_delta(f.name,raw);save(O/"bindings/python/heptatorch"/f.name,updated)
  if edits:
   save(O/"python-delta/before"/f.name,raw);save(O/"python-delta/after"/f.name,updated)
   save(O/"python-delta"/(f.name+".diff"),"".join(difflib.unified_diff(raw.decode().splitlines(True),updated.decode().splitlines(True),fromfile="before/"+f.name,tofile="after/"+f.name)).encode())
   pythonchanges.append(dict(path=f.name,old=pin(raw),new=pin(updated),edits=edits,whole_file_inverse=True,other_AST_unchanged=True))
 assert [r["path"]for r in pythonchanges]==["_rankn.py","_tensor.py"]
 save(O/"python-delta/source-change.json",enc(pythonchanges))
 for f,row in ledger.items():assert physical(Path(f))==row["physical"]and Path(f).read_bytes()==raws[f]
 save(O/"inputs-before-after.json",enc(ledger))
 change=dict(function=FUNCTION,old=pin(old),new=pin(new),old_source=pin(runtime),new_source=pin(nr),old_manifest=pin(mr),new_manifest=pin(nmr),
  full_source_inverse=True,full_unit_inverse=True,all_other3769_bodies_unchanged=True,all_declarations_exports_unchanged=True,changed_units=changed,limits=B.LIMITS,**description)
 save(O/"delta/source-change.json",enc(change))
 report=dict(status="PASS_COMPLETE_COMPLEX_CONSTRUCTION_SOURCE",source_sha256=sha(nr),manifest_sha256=sha(nmr),functions=len(newdefs),units=rows,external_calls=external,limits=B.LIMITS,
  whole_source_inverse=True,whole_unit_inverse=True,python_inverses=True,all_inputs_physically_unchanged=True,scope="rank0..4 complex64/128 dense noAD construction",
  source33_qualified=False,original35_qualified=False,default_promoted=False,native_compiled=False,native_executed=False,torch_executed=False)
 save(O/"source-report.json",enc(report));print(json.dumps({k:report[k]for k in("status","source_sha256","manifest_sha256","functions","external_calls")},sort_keys=True),flush=True)
if __name__=="__main__":main()
