"""Restore exact113 bytes from fixed9f61 and the complete proved function relation."""
import argparse,hashlib,json,types,zlib,time,resource
from pathlib import Path,PurePosixPath
FIXED={"REPORT.json":(176005,"048aaebc14aa563588ed056befe86c09cb7144adce39a9980151780061bb45eb"),
"COMPLETE_PROFILE_INVERSE.json":(120552,"b54c3834ef74e5c00e4e4eab5b43e8555a1e32942136bd3688268a8015dad44c"),
"COMPLETE_SOURCE_RELATION.json.zlib":(983173,"e9c9f9b40a5da193fab0d143f604af1afd66f25fbffabd4f3a04ff535316434d"),
"build.py":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
"ORIGINAL_SOURCE_VM.py":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
"FORWARD_TOTAL_SCALAR_CHECK.py":(12145,"ceee3c9bc0481a07e93754171b3f99074d706fe5474f0d6542c659ac908f1f5d"),
"CHECK_FIXED_89_COMPOSITION.v2.py":(3781,"792afcbc19346ba36b5cc417fb809341d7c6f8a94c2006cbf6d7f8ba60f844d6"),
 "CHECK_TOTAL_CONSTANTS_RELATION.py":(12896,"fb6fe79bb13d6462893bab8884b9dacd9933e9edc6c9ed4159d9a34a87337868"),
 "CHECK_COMMON_TOTAL_VALUES.py":(10945,"40ede8a1b1bdd1907f6fdc52022bc4169a6b7c7f4e0e6c3999078864175d33df"),
 "FIXED_CF_RELATION.json.zlib":(497216,"0e1098deca152409408e98e6e1299e062ce70c55ac8dde8cd2c0aa1908f188b7"),
 "FIXED_CSE_RELATION.json.zlib":(788771,"2203d3f6c52f3cf6feeac33608a102291a69b7c9a7716d958d4b505929771af6")}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(ok,label):
 if not ok:raise ValueError(label)
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)
def relative(root,name):
 p=PurePosixPath(name);need(not p.is_absolute() and str(p)==name and ".." not in p.parts and "\\" not in name,"path")
 out=root
 for part in p.parts:out/=part;need(not out.is_symlink(),"symlink")
 return out
def read(path,expected=None):
 need(not path.is_symlink(),"symlink input");b=path.read_bytes()
 if expected is not None:need((len(b),hashlib.sha256(b).hexdigest())==tuple(expected),"pin "+str(path))
 return b
def module(path,name):
 raw=read(path,FIXED[name]);m=types.ModuleType("fixed_"+name);m.__file__=str(path)
 exec(compile(raw,str(path),"exec"),m.__dict__);return m
def splice(raw,pairs):
 ranges=[]
 for name,(a,b) in pairs.items():
  pos=raw.find(a);need(pos>=0 and raw.find(a,pos+1)<0,"unique complete body "+name)
  need((pos==0 or raw[pos-1:pos]==b"\n") and a.startswith(("fn "+name+"(").encode()) and
       a.split(b"\n",1)[0]==b.split(b"\n",1)[0] and a.endswith(b"\nend\n") and b.endswith(b"\nend\n"),"frame")
  ranges.append((pos,pos+len(a),a,b))
 out=[];cursor=0
 for begin,end,a,b in sorted(ranges):
  need(begin>=cursor and raw[begin:end]==a,"disjoint exact spans")
  out.extend((raw[cursor:begin],b));cursor=end
 out.append(raw[cursor:]);return b"".join(out)
def main():
 p=argparse.ArgumentParser();p.add_argument("--parent",type=Path,required=True);p.add_argument("--evidence",type=Path,required=True)
 p.add_argument("--checker",type=Path,required=True);p.add_argument("--vm",type=Path,required=True);p.add_argument("--graph",type=Path,required=True)
 p.add_argument("--fixed-relations",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 start=time.monotonic();cpu=time.process_time();r={"schema":"heptatorch.fixed-guarded89-composition.complete113-independent-restore.v1",
 "status":"CHECKING","native_executed":False,"producer_imported":False,"optimizer_imported":False,
 "full_SOURCE_admission":False,"Core_gate_grant_issued":False,"native_qualification":None,"aggregate_cgroup_qualification":False}
 try:
  report=json.loads(read(a.evidence/"REPORT.json",FIXED["REPORT.json"]))
  inverse=json.loads(read(a.evidence/"COMPLETE_PROFILE_INVERSE.json",FIXED["COMPLETE_PROFILE_INVERSE.json"]))
  packed=read(a.evidence/"COMPLETE_SOURCE_RELATION.json.zlib",FIXED["COMPLETE_SOURCE_RELATION.json.zlib"])
  d=zlib.decompressobj();raw=d.decompress(packed,9489435)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and len(raw)==9489434 and
       hashlib.sha256(raw).hexdigest()=="3358258157421b2c90a8540c475ff0ae3b8c411f3b30742f737738914f40d1b7","whole strict zlib")
  proof=json.loads(raw);old_profile_raw=inverse["before_text"].encode();new_profile_raw=inverse["after_text"].encode()
  need(pin(old_profile_raw)==report["parent_profile"] and pin(new_profile_raw)==report["candidate_profile"],"profile full inverse")
  old_profile=json.loads(old_profile_raw);new_profile=json.loads(new_profile_raw)
  need(read(a.parent/"PROFILE.json")==old_profile_raw,"fixed exact9f61 parent profile")
  rows={x["path"]:x for x in report["all113_files"]}
  need(len(rows)==len(report["all113_files"])==113 and
       set(rows)=={str(x.relative_to(a.parent)) for x in a.parent.rglob("*") if x.is_file()},"all113 parent census")
  bodies={}
  for n,x in rows.items():bodies[n]=read(relative(a.parent,n),(x["before"]["bytes"],x["before"]["sha256"]))
  B=module(relative(a.parent,old_profile["builder"]["path"]),"build.py")
  V=module(a.vm,"ORIGINAL_SOURCE_VM.py");G=module(a.graph,"FORWARD_TOTAL_SCALAR_CHECK.py")
  C=module(a.checker,"CHECK_FIXED_89_COMPOSITION.v2.py")
  CF=module(a.fixed_relations/"CHECK_TOTAL_CONSTANTS_RELATION.py","CHECK_TOTAL_CONSTANTS_RELATION.py")
  CS=module(a.fixed_relations/"CHECK_COMMON_TOTAL_VALUES.py","CHECK_COMMON_TOTAL_VALUES.py")
  def fixed_proof(name,size,sha):
   data=read(a.fixed_relations/name,FIXED[name]);decoder=zlib.decompressobj();body=decoder.decompress(data,size+1)
   need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and len(body)==size and
        hashlib.sha256(body).hexdigest()==sha,"independent original proof EOF")
   return json.loads(body)
  cf=fixed_proof("FIXED_CF_RELATION.json.zlib",3770655,"d01599a5ff033c3ee2868401465cc38e04c6cae07609b98b002979bb99e58787")
  cs=fixed_proof("FIXED_CSE_RELATION.json.zlib",7411088,"ba8fb58d0a0cd9d0d8640feaeeabdb9589d904111e58d71de02a109ff30aeb8a")
  C.configure(cf,cs,CF,CS);del cf,cs
  need(B.LIMITS==new_profile["original14_limits"]==proof["original14_limits"] and len(B.LIMITS)==14,"all original14 caps")
  pairs={};folds=gone=0
  for n,x in proof["changed_functions"].items():
   before=x["before_text"].encode();middle=x["intermediate_text"].encode();after=x["after_text"].encode()
   observed=C.verify(before,middle,after,[pin(y) for y in (before,middle,after)],V,G)
   need(canon(observed)==canon(x["independent_proof"]),"whole semantic replay "+n)
   pairs[n]=(before,after);folds+=len(observed["folds"]);gone+=observed["deletion"]["removed"]
  need(len(pairs)==89 and folds==110 and gone==137,"semantic population")
  manifest_rel=old_profile["source_manifest"];old_manifest=json.loads(bodies[manifest_rel])
  source_prefix=str(PurePosixPath(manifest_rel).parent)
  runtime_rel=source_prefix+"/"+old_manifest["runtime"]["path"];old_runtime=bodies[runtime_rel]
  bodies[runtime_rel]=splice(old_runtime,pairs)
  need(splice(bodies[runtime_rel],{n:(b,a) for n,(a,b) in pairs.items()})==old_runtime,"whole runtime inverse")
  new_manifest=json.loads(bodies[manifest_rel]);new_manifest["name"]=new_profile["name"]
  new_manifest["runtime"].update(sha256=pin(bodies[runtime_rel])["sha256"],instructions=210229)
  for i,row in enumerate(proof["all64_unit_rows"]):
   n=row["path"];before=bodies[n];local={k:pairs[k] for k in row["changed_functions"]}
   after=splice(before,local);need(splice(after,{k:(b,a) for k,(a,b) in local.items()})==before,"whole unit inverse")
   need(pin(before)==row["before"] and pin(after)==row["after"],"whole unit pins");bodies[n]=after
   need(new_manifest["units"][i]["name"]==row["name"],"original64 order")
   new_manifest["units"][i]["sha256"]=pin(after)["sha256"]
  bodies[manifest_rel]=enc(new_manifest);bodies["PROFILE.json"]=new_profile_raw
  package=out/"package";package.mkdir()
  for n,b in bodies.items():
   need(pin(b)==rows[n]["after"],"complete113 output pin "+n)
   target=relative(package,n);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
  def bind(path,sha=None):
   b=path.read_bytes()
   if sha is not None:need(hashlib.sha256(b).hexdigest()==sha,"original builder source pin")
   return b
  runtime,units,summary=B.check_sources(new_manifest,relative(package,manifest_rel).parent,bind)
  need(summary==report["new_original_builder_summary"],"whole original64 gate summary")
  definitions={}
  for entry,b,q in units:
   if entry["name"] not in B.SUPPORT:definitions.update(q["definitions"])
  need(len(definitions)==4525 and len(proof["all4525_function_body_rows"])==4525,"complete4525")
  witnessed=set()
  for row in proof["all4525_function_body_rows"]:
   n=row["name"];need(n not in witnessed and pin(definitions[n])==row["after"],"complete function row");witnessed.add(n)
  need(witnessed==set(definitions),"complete function population")
  for n,b in bodies.items():need(read(relative(package,n))==b,"whole written113 readback")
  r.update(status="PASS_COMPLETE113_RESTORE_AND_INDEPENDENT_SEMANTICS",candidate_package=str(package),
   all113_files=[{"path":n,**pin(b)} for n,b in sorted(bodies.items())],runtime=pin(runtime),
   original64_summary=summary,folds=folds,deleted_total_scalars=gone,full_zlib_EOF=True)
 except BaseException as e:r.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  r.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
   observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)))
  (out/"REPORT.json").write_bytes(enc(r))
 print(json.dumps({"status":r["status"],"report":pin((out/"REPORT.json").read_bytes())}))
if __name__=="__main__":main()
