#!/usr/bin/env python3
"""Fail-closed negative controls for complete-function repartitioning."""
import argparse,copy,hashlib,json,stat,sys,time,types
from pathlib import Path
BUILDER="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
RUNTIME="63b6b55e11de70a41d504d55fd6cbcefbf36c82855bdb208eb57077bbb4272af"
def req(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def identity(p):
 s=p.stat();return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),nlink=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--materialization",type=Path,required=True);ap.add_argument("--materializer",type=Path,required=True);ap.add_argument("--census",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 req(not sys.flags.optimize,"assertions enabled");start=time.monotonic();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);M=a.materialization.resolve(strict=True);C=M/"candidate";S=C/"tools/current_runtime/source";inputs={}
 def read(p,pin=None):
  p=p.resolve(strict=True);before=identity(p);b=p.read_bytes();req(before==identity(p),"input changed")
  if pin:req(sha(b)==pin,"fixed input SHA")
  if p in inputs:req(inputs[p]["sha256"]==sha(b)and inputs[p]["physical"]==before,"rebound input changed")
  inputs[p]=dict(bytes=len(b),sha256=sha(b),mode=before["mode"],physical=before)
  return b
 rawbuilder=read(C/"tools/current_runtime/build.py",BUILDER);B=types.ModuleType("original_builder");B.__file__=str(C/"tools/current_runtime/build.py");exec(compile(rawbuilder,B.__file__,"exec"),B.__dict__)
 rawmat=read(a.materializer);Q=types.ModuleType("fixed_materializer");Q.__file__=str(a.materializer);exec(compile(rawmat,Q.__file__,"exec"),Q.__dict__)
 census=json.loads(read(a.census));plan=json.loads(read(M/"source/placement.json"));mraw=read(S/"manifest.json");manifest=json.loads(mraw)
 runtime,units,summary=B.check_sources(manifest,S,read);req(sha(runtime)==RUNTIME,"runtime SHA");runtime_parsed=B.parse_source(runtime);core=[e["name"]for e,_,_ in units if e["name"]not in B.SUPPORT]
 Q.assert_placement(plan,runtime_parsed,core,census)
 rows={e["name"]:(e,r,p)for e,r,p in units};base={str(S/manifest["runtime"]["path"]):runtime}
 for e,r,p in units:base[str(S/e["path"])]=r
 controls=[]
 def run_source(name,changes,expected,manifest_change=None):
  directory=out/name;directory.mkdir();case=copy.deepcopy(manifest)
  for unit,newraw in changes.items():
   entry=next(e for e in case["units"]if e["name"]==unit);entry["sha256"]=sha(newraw);entry.pop("expected_object_sha256",None)
   (directory/(unit+".hepta")).write_bytes(newraw)
  if manifest_change:manifest_change(case)
  (directory/"manifest.json").write_bytes(enc(case))
  virtual=dict(base)
  for unit,newraw in changes.items():virtual[str(S/rows[unit][0]["path"])]=newraw
  def bind(p,pin=None):
   b=virtual[str(p)]
   if pin:req(sha(b)==pin,"mutated input binding")
   return b
  try:B.check_sources(case,S,bind)
  except ValueError as exc:
   error=str(exc);req(expected in error,"unexpected control rejection: "+name+" / "+error)
  else:raise ValueError("negative control accepted: "+name)
  records=[dict(path=str(p.relative_to(out)),bytes=p.stat().st_size,sha256=sha(p.read_bytes()),mode=stat.S_IMODE(p.stat().st_mode))for p in sorted(directory.iterdir())]
  controls.append(dict(name=name,status="PASS_REJECTED",expected_error_contains=expected,error=error,artifacts=records))
 # Whole bodies must be byte-identical, even if a mutation only adds an interior blank line.
 unit=next(u for u in core if rows[u][2]["definitions"]);entry,raw,p=rows[unit];f=next(iter(p["definitions"]));body=p["definitions"][f];mutated=body[:-5]+b"\n"+body[-5:]
 req(mutated!=body,"body mutation distinct")
 run_source("whole_body_byte_change",{unit:raw.replace(body,mutated,1)},"core function differs from runtime")
 # Complete external signature/effect equality is required, not merely a matching name.
 unit=next(u for u in core if rows[u][2]["imports"]);entry,raw,p=rows[unit];f=next(iter(p["imports"]));h=next(x for x in B.HEADER.finditer(raw)if x[1].decode()==f)
 hdr=raw[h.start():h.end()];params=h[2].split(b",");req(params and b":"in params[0],"parameter control source")
 first=params[0].split(b":");first[1]=b"u32"if first[1]!=b"u32"else b"u64";params[0]=b":".join(first)
 modified=hdr.replace(h[2],b",".join(params),1)
 run_source("external_complete_signature_change",{unit:raw[:h.start()]+modified+raw[h.end():]},"external signature/effect mismatch")
 # All called targets must have a declaration in the same compilation unit.
 unit=next(u for u in core if any(g in rows[u][2]["imports"]for ts in rows[u][2]["calls"].values()for g in ts));entry,raw,p=rows[unit];f=next(g for ts in p["calls"].values()for g in ts if g in p["imports"]);h=next(x for x in B.HEADER.finditer(raw)if x[1].decode()==f)
 run_source("called_external_declaration_removed",{unit:raw[:h.start()]+raw[h.end():]},"undeclared callee")
 # Remove an entry function with no remaining local callers, including its export.
 missing=None
 for unit in core:
  e,r,p=rows[unit];called={g for ts in p["calls"].values()for g in ts}
  for f,b in p["definitions"].items():
   if f not in called and len(p["definitions"])>1:
    missing=(unit,e,r,p,f,b);break
  if missing:break
 req(missing is not None,"missing-body control candidate")
 unit,e,r,p,f,b=missing;oldexp=("exports("+",".join(p["exports"])+")\n").encode();newexp=("exports("+",".join(x for x in p["exports"]if x!=f)+")\n").encode()
 run_source("complete_core_body_removed",{unit:r.replace(oldexp,newexp,1).replace(b,b"",1)},"units do not cover the complete runtime")
 # An unused imported signature still participates in the exact original module DAG.
 cyclic=None
 for A in core:
  ea,ra,pa=rows[A]
  for Bunit in summary["module_dependencies"][A]:
   if Bunit not in core:continue
   eb,rb,pb=rows[Bunit]
   if len(pb["signatures"])>=B.LIMITS["functions"]:continue
   for f in pa["exports"]:
    if f not in pb["signatures"]:
     h=B.HEADER.match(pa["definitions"][f]);decl=pa["definitions"][f][:h.end()].replace(h[5],b"external()")
     first=B.HEADER.search(rb);new=rb[:first.start()]+decl+rb[first.start():]
     cyclic=(Bunit,new);break
   if cyclic:break
  if cyclic:break
 req(cyclic is not None,"module cycle control candidate")
 run_source("new_import_cycle",{cyclic[0]:cyclic[1]},"cyclic module imports")
 # Support source is independently fixed even when its parse and manifest hash agree.
 unit="owners";e,r,p=rows[unit];f=next(iter(p["definitions"]));b=p["definitions"][f];new=r.replace(b,b[:-5]+b"\n"+b[-5:],1)
 run_source("pinned_support_source_change",{unit:new},"changed pinned support unit")
 # The source plan must be complete and may not alter any of the fourteen limits.
 for name,change,expected in [
  ("placement_missing_function",lambda q:q["placements"].pop(next(iter(q["placements"]))),"cover each runtime function"),
  ("placement_unknown_target",lambda q:q["placements"].__setitem__(next(iter(q["placements"])),"invented_unit"),"existing core unit"),
  ("limit_increase",lambda q:q["original_limits"].__setitem__("functions",257),"original limits changed"),
  ("runtime_identity_change",lambda q:q.__setitem__("basis_runtime_sha256","0"*64),"plan source identity")]:
  case=copy.deepcopy(plan);change(case);directory=out/name;directory.mkdir();b=enc(case);(directory/"placement.json").write_bytes(b)
  try:Q.assert_placement(case,runtime_parsed,core,census)
  except ValueError as exc:error=str(exc);req(expected in error,"unexpected placement refusal")
  else:raise ValueError("negative placement accepted")
  controls.append(dict(name=name,status="PASS_REJECTED",expected_error_contains=expected,error=error,artifacts=[dict(path=name+"/placement.json",bytes=len(b),sha256=sha(b),mode=stat.S_IMODE((directory/"placement.json").stat().st_mode))]))
 for p,row in inputs.items():req(identity(p)==row["physical"]and sha(p.read_bytes())==row["sha256"],"fixed input changed after controls")
 report=dict(schema="heptatorch.whole-function-final-headroom.controls.v1",status="PASS_COMPLETE_SOURCE_CONTROLS",positive_original_checker=True,negative_controls=controls,negative_control_count=len(controls),all_inputs_unchanged=True,inputs=[dict(path=str(p),**row)for p,row in sorted(inputs.items(),key=lambda x:str(x[0]))],runtime_sha256=RUNTIME,manifest_sha256=sha(mraw),limits=B.LIMITS,elapsed_seconds=time.monotonic()-start,compiler_executed=False,result_executable_executed=False,torch_executed=False,source33_qualified=False,original35_qualified=False,default_promoted=False)
 (out/"report.json").write_bytes(enc(report));print(json.dumps({k:report[k]for k in("status","negative_control_count","all_inputs_unchanged","elapsed_seconds")},sort_keys=True))
if __name__=="__main__":main()
