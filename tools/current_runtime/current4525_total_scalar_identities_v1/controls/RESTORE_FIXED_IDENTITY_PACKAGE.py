"""Restore exact113 bytes from fixed49ca and the complete proved function relation."""
import argparse,hashlib,json,types,zlib,time,resource
from pathlib import Path,PurePosixPath
FIXED={"REPORT.json":(174646,"63403aa325f07230ad0554666621b8be0262bdff268d3b8d90e2c22a66177e39"),
"COMPLETE_PROFILE_INVERSE.json":(141708,"2adb5e5c8e8a3df5d44eb3ef6db412b51af320e2fecba4501e76113527be3d3d"),
"COMPLETE_SOURCE_RELATION.json.zlib":(2981009,"a0805e5aacd65acafea8d7b6a750f30f011ab43bb606cb5193dd1b7022167b8b"),
"build.py":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
"ORIGINAL_SOURCE_VM.py":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
"FORWARD_TOTAL_SCALAR_CHECK.py":(12145,"ceee3c9bc0481a07e93754171b3f99074d706fe5474f0d6542c659ac908f1f5d"),
"CHECK_TOTAL_SCALAR_IDENTITIES.py":(15629,"bd8fce0b169e16ed07960b141a732e34fc9c5a40df2db25ee3e1bcaa9d6df4f3"),
"CHECK_TOTAL_CONSTANTS_RELATION.py":(12896,"fb6fe79bb13d6462893bab8884b9dacd9933e9edc6c9ed4159d9a34a87337868")}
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
 p.add_argument("--cleanup-checker",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 start=time.monotonic();cpu=time.process_time();r={"schema":"heptatorch.fixed-total-scalar-identities.complete113-independent-restore.v1",
 "status":"CHECKING","native_executed":False,"producer_imported":False,"optimizer_imported":False,
 "full_SOURCE_admission":False,"Core_gate_grant_issued":False,"native_qualification":None,"aggregate_cgroup_qualification":False}
 try:
  report=json.loads(read(a.evidence/"REPORT.json",FIXED["REPORT.json"]))
  inverse=json.loads(read(a.evidence/"COMPLETE_PROFILE_INVERSE.json",FIXED["COMPLETE_PROFILE_INVERSE.json"]))
  packed=read(a.evidence/"COMPLETE_SOURCE_RELATION.json.zlib",FIXED["COMPLETE_SOURCE_RELATION.json.zlib"])
  d=zlib.decompressobj();raw=d.decompress(packed,32443153)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and len(raw)==32443152 and
       hashlib.sha256(raw).hexdigest()=="23905fdc3fb3084cbdd26473b14ef0bd71dedce3be890edaeb5ec44b1cd6d7d7","whole strict zlib")
  proof=json.loads(raw);old_profile_raw=inverse["before_text"].encode();new_profile_raw=inverse["after_text"].encode()
  need(pin(old_profile_raw)==report["parent_profile"] and pin(new_profile_raw)==report["candidate_profile"],"profile full inverse")
  old_profile=json.loads(old_profile_raw);new_profile=json.loads(new_profile_raw)
  need(read(a.parent/"PROFILE.json")==old_profile_raw,"fixed exact49ca parent profile")
  rows={x["path"]:x for x in report["all113_files"]}
  need(len(rows)==len(report["all113_files"])==113 and
       set(rows)=={str(x.relative_to(a.parent)) for x in a.parent.rglob("*") if x.is_file()},"all113 parent census")
  bodies={}
  for n,x in rows.items():bodies[n]=read(relative(a.parent,n),(x["before"]["bytes"],x["before"]["sha256"]))
  B=module(relative(a.parent,old_profile["builder"]["path"]),"build.py")
  V=module(a.vm,"ORIGINAL_SOURCE_VM.py");G=module(a.graph,"FORWARD_TOTAL_SCALAR_CHECK.py")
  C=module(a.checker,"CHECK_TOTAL_SCALAR_IDENTITIES.py")
  Clean=module(a.cleanup_checker,"CHECK_TOTAL_CONSTANTS_RELATION.py")
  need(B.LIMITS==new_profile["original14_limits"]==proof["original14_limits"] and len(B.LIMITS)==14,"all original14 caps")
  pairs={};folds=gone=0
  for n,x in proof["changed_functions"].items():
   before=x["before_text"].encode();middle=x["intermediate_text"].encode();after=x["after_text"].encode()
   identity=C.verify(before,before,middle,[pin(y)for y in(before,before,middle)],V,G)
   cleanup=Clean.check_removals(middle,after,V,G)
   observed={"before":pin(before),"intermediate":pin(middle),"after":pin(after),"folds":[],
             "deletion":{"ordinals":{"identity":identity["deletion"]["ordinals"],"cleanup":cleanup["ordinals"]},
                         "totality":[{"stage":"identity",**r}for r in identity["deletion"]["totality"]]+
                                    [{"stage":"unused-total-cleanup",**r}for r in cleanup["totality"]]},
             "complete_identity_proof":identity,"complete_forward_cleanup_proof":cleanup,
             "protected_guard_and_permutation_unchanged":True,"all_observable_operations_and_all_traps_preserved":True}
   need(canon(observed)==canon(x["independent_proof"]),"whole semantic replay "+n)
   pairs[n]=(before,after);folds+=len(observed["folds"]);gone+=len(observed["deletion"]["totality"])
  need(len(pairs)==205 and folds==0 and gone==420,"semantic population")
  manifest_rel=old_profile["source_manifest"];old_manifest=json.loads(bodies[manifest_rel])
  source_prefix=str(PurePosixPath(manifest_rel).parent)
  runtime_rel=source_prefix+"/"+old_manifest["runtime"]["path"];old_runtime=bodies[runtime_rel]
  bodies[runtime_rel]=splice(old_runtime,pairs)
  need(splice(bodies[runtime_rel],{n:(b,a) for n,(a,b) in pairs.items()})==old_runtime,"whole runtime inverse")
  new_manifest=json.loads(bodies[manifest_rel]);new_manifest["name"]=new_profile["name"]
  new_manifest["runtime"].update(sha256=pin(bodies[runtime_rel])["sha256"],instructions=209809)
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
  original_core=B.parse_source(old_runtime)["definitions"]
  for protected in ("r56_sgd_rankn_shared_cached_permutation_v4","r56_sgd_rankn_guarded_metadata_address_v5"):
   need(definitions[protected]==original_core[protected],"complete original protected guard/permutation body")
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
