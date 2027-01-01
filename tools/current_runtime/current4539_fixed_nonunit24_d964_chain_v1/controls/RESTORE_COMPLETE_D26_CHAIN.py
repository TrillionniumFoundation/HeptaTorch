"""Independent whole113 restoration of the d964 complete nonunit24 chain.

Neither producer nor optimizer is imported.  The original checker is rerun on
every stage of every changed complete body, and an independent disjoint-range
splice restores all113 outputs from the exact original d964 package.
"""
import argparse,hashlib,json,os,stat,types,zlib,time,resource
from pathlib import Path,PurePosixPath
FIXED={
 "build.py":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
 "ORIGINAL_SOURCE_VM.py":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "FORWARD_TOTAL_SCALAR_CHECK.py":(12145,"ceee3c9bc0481a07e93754171b3f99074d706fe5474f0d6542c659ac908f1f5d"),
 "CHECK_TOTAL_CONSTANTS_RELATION.py":(12896,"fb6fe79bb13d6462893bab8884b9dacd9933e9edc6c9ed4159d9a34a87337868"),
 "CHECK_COMMON_TOTAL_VALUES.py":(10945,"40ede8a1b1bdd1907f6fdc52022bc4169a6b7c7f4e0e6c3999078864175d33df"),
 "CHECK_FIXED_89_COMPOSITION.v2.py":(3781,"792afcbc19346ba36b5cc417fb809341d7c6f8a94c2006cbf6d7f8ba60f844d6"),
 "CHECK_TOTAL_SCALAR_IDENTITIES.py":(15629,"bd8fce0b169e16ed07960b141a732e34fc9c5a40df2db25ee3e1bcaa9d6df4f3"),
 "CHECK_DEAD_FORWARD_PARAMETERS.py":(8359,"fa355cf9ba4a7d4faad3925c279ffef97356f782f5f5642d61d0c6c24db54992"),
 "CHECK_BLOCK_BISIMULATION.py":(7368,"063cd198ad5b8e4f091068a9e7820d5c45a8d1c36b7ee03de271c57651cee227")}
FIXED.update({
 "REPORT.json":(190989,"b439fbb0375d30c1586dbb96d208f8dac7bc90321b20e08a2fa21b439b187700"),
 "COMPLETE_PROFILE_INVERSE.json":(143406,"5de41be10a35b4644b07476598125eac6f1885c04804527727b44097f0af4698"),
 "COMPLETE_SOURCE_RELATION.json.zlib":(4028800,"8e5c98eee36befbbb579b0a6a882524edc1bfb619f4e72f0e0a114e8f5562c0c")})
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
S=ROOT/"source"
WATCHED={}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(ok,label):
 if not ok:raise ValueError(label)
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)
def relative(root,name):
 p=PurePosixPath(name);need(not p.is_absolute()and str(p)==name and ".."not in p.parts and "\\"not in name,"path")
 out=root
 for part in p.parts:out/=part;need(not out.is_symlink(),"symlink")
 return out
def nine(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(path,expected=None,watch=True):
 need(not any(p.is_symlink()for p in(path,*path.parents)),"symlink input")
 with path.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular input");b=f.read();z=os.fstat(f.fileno())
 need(nine(a)==nine(z)==nine(path.stat())and len(b)==a.st_size,"whole same entity")
 if expected is not None:need((len(b),hashlib.sha256(b).hexdigest())==tuple(expected),"pin "+str(path))
 if watch:
  row={"pin":pin(b),"nine_fields":nine(a)}
  if str(path)in WATCHED:need(row==WATCHED[str(path)],"all source rereads same physical entity")
  else:WATCHED[str(path)]=row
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
 p.add_argument("--output",type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 start=time.monotonic();cpu=time.process_time();r={"schema":"heptatorch.d964-fixed-chain-complete113-independent-restore.v1",
  "status":"CHECKING","native_executed":False,"producer_imported":False,"optimizer_imported":False,
  "full_SOURCE_admission":False,"Core_gate_grant_issued":False,"native_qualification":None,"aggregate_cgroup_qualification":False}
 try:
  report=json.loads(read(a.evidence/"REPORT.json",FIXED["REPORT.json"]))
  inverse=json.loads(read(a.evidence/"COMPLETE_PROFILE_INVERSE.json",FIXED["COMPLETE_PROFILE_INVERSE.json"]))
  packed=read(a.evidence/"COMPLETE_SOURCE_RELATION.json.zlib",FIXED["COMPLETE_SOURCE_RELATION.json.zlib"])
  d=zlib.decompressobj();raw=d.decompress(packed,46754050)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and len(raw)==46754049 and
       hashlib.sha256(raw).hexdigest()=="92e2fd05aeb099a774fe8ed0bc49a848b1cd4b0d666c3e324e31063471848e78","whole strict zlib EOF")
  proof=json.loads(raw);old_profile_raw=inverse["before_text"].encode();new_profile_raw=inverse["after_text"].encode()
  need(pin(old_profile_raw)==report["parent_profile"]==inverse["before"]and
       pin(new_profile_raw)==report["candidate_profile"]==inverse["after"],"whole profile inverse")
  old_profile=json.loads(old_profile_raw);new_profile=json.loads(new_profile_raw)
  allowed={"name","source_counts","files","source_derivation"}
  need(set(inverse["allowed_changed_top_level_fields"])==allowed and
       canon({k:v for k,v in old_profile.items()if k not in allowed})==
       canon({k:v for k,v in new_profile.items()if k not in allowed}),"profile only allowed fields")
  need(new_profile["runtime_qualified"]is False and new_profile["full_pytorch_rewrite_complete"]is False and
       new_profile["source_origin_index"]is None and new_profile["expected_native_sha256"]is None,"no transferred qualification")
  need(read(a.parent/"PROFILE.json")==old_profile_raw,"exact d964 parent profile")
  rows={x["path"]:x for x in report["all113_files"]}
  need(len(rows)==len(report["all113_files"])==113 and
       set(rows)=={str(x.relative_to(a.parent))for x in a.parent.rglob("*")if x.is_file()},"whole113 parent census")
  bodies={}
  for n,x in rows.items():bodies[n]=read(relative(a.parent,n),(x["before"]["bytes"],x["before"]["sha256"]))
  B=module(relative(a.parent,old_profile["builder"]["path"]),"build.py")
  V=module(ROOT/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py","ORIGINAL_SOURCE_VM.py")
  G=module(S/"c9a-independent-forward-v1/controls/FORWARD_TOTAL_SCALAR_CHECK.py","FORWARD_TOTAL_SCALAR_CHECK.py")
  controls=S/"guarded-fixed-scalar-combination-v1/controls"
  CF=module(controls/"CHECK_TOTAL_CONSTANTS_RELATION.py","CHECK_TOTAL_CONSTANTS_RELATION.py")
  CS=module(controls/"CHECK_COMMON_TOTAL_VALUES.py","CHECK_COMMON_TOTAL_VALUES.py")
  Combo=module(controls/"CHECK_FIXED_89_COMPOSITION.v2.py","CHECK_FIXED_89_COMPOSITION.v2.py")
  I=module(S/"total-scalar-identities-v1/controls/CHECK_TOTAL_SCALAR_IDENTITIES.py","CHECK_TOTAL_SCALAR_IDENTITIES.py")
  D=module(S/"dead-forward-parameters-v1/controls/CHECK_DEAD_FORWARD_PARAMETERS.py","CHECK_DEAD_FORWARD_PARAMETERS.py")
  C=module(S/"exact-block-coalescing-v1/controls/CHECK_BLOCK_BISIMULATION.py","CHECK_BLOCK_BISIMULATION.py")
  fold={}
  for role,cp,dp in [
   ("CF",(497216,"0e1098deca152409408e98e6e1299e062ce70c55ac8dde8cd2c0aa1908f188b7"),(3770655,"d01599a5ff033c3ee2868401465cc38e04c6cae07609b98b002979bb99e58787")),
   ("CSE",(788771,"2203d3f6c52f3cf6feeac33608a102291a69b7c9a7716d958d4b505929771af6"),(7411088,"ba8fb58d0a0cd9d0d8640feaeeabdb9589d904111e58d71de02a109ff30aeb8a"))]:
   packed_fold=read(controls/("FIXED_"+role+"_RELATION.json.zlib"),cp);zd=zlib.decompressobj();decoded_fold=zd.decompress(packed_fold,dp[0]+1)
   need(zd.eof and not zd.unused_data and not zd.unconsumed_tail and (len(decoded_fold),hashlib.sha256(decoded_fold).hexdigest())==dp,"complete original fold proof")
   fold[role]=json.loads(decoded_fold)
  config=Combo.configure(fold["CF"],fold["CSE"],CF,CS);need(canon(config)==canon(proof["original_composition_configuration"]),"whole original composition binding")
  need(B.LIMITS==new_profile["original14_limits"]==proof["original14_limits"]and len(B.LIMITS)==14,"all original14 caps")
  pairs={};blocks=operations=0;stage_names=["CF_CSE","IDENTITY","PARAMETERS","BLOCKS"];stage_seen={k:[]for k in stage_names}
  replay_rows=[]
  for n,x in proof["changed_functions"].items():
   before=x["before_text"].encode();after=x["after_text"].encode();current=before;previous=-1
   need(x["unit"]!="scan3920v1_24","complete unit24 exclusion")
   need(x["complete_semantic_chain"],"nonempty full chain")
   for step in x["complete_semantic_chain"]:
    role=step["stage"];index=stage_names.index(role);need(index>previous,"strict original stage order");previous=index
    left=step["before_text"].encode();right=step["after_text"].encode()
    need(left==current and left.split(b"\n",1)[0]==right.split(b"\n",1)[0],"complete sequential body and ABI")
    if role=="CF_CSE":
     middle=step["intermediate_text"].encode()
     observed=Combo.verify(left,middle,right,[pin(b)for b in(left,middle,right)],V,G)
    elif role=="IDENTITY":
     middle=step["intermediate_text"].encode()
     first=I.verify(left,left,middle,[pin(b)for b in(left,left,middle)],V,G)
     second=CF.check_removals(middle,right,V,G)
     observed={"before":pin(left),"intermediate":pin(middle),"after":pin(right),"folds":[],
      "deletion":{"ordinals":{"identity":first["deletion"]["ordinals"],"cleanup":second["ordinals"]},
       "totality":[{"stage":"identity",**v}for v in first["deletion"]["totality"]]+[{"stage":"unused-total-cleanup",**v}for v in second["totality"]]},
      "complete_identity_proof":first,"complete_forward_cleanup_proof":second,
      "protected_guard_and_permutation_unchanged":True,"all_observable_operations_and_all_traps_preserved":True}
    elif role=="PARAMETERS":observed=D.verify(left,right,step["certificate"],[pin(left),pin(right)],V)
    else:
     need(role=="BLOCKS","known complete semantic stage");observed=C.verify(left,right,step["certificate"],[pin(left),pin(right)],V)
    need(canon(observed)==canon(step["independent_proof"]),"whole independent complete proof "+role+"/"+n)
    need(n not in stage_seen[role],"unique function per stage");stage_seen[role].append(n);current=right
   need(current==after and before!=after,"exact composed endpoints")
   pairs[n]=(before,after);blocks+=before.count(b"\nblock ")-after.count(b"\nblock ")
   operations+=before.count(b" = ")-after.count(b" = ")
   replay_rows.append({"function":n,"unit":x["unit"],"stages":[q["stage"]for q in x["complete_semantic_chain"]],"before":pin(before),"after":pin(after)})
  need(len(pairs)==264 and blocks==18 and operations==574,"exact independent semantic population")
  need([len(stage_seen[k])for k in stage_names]==[87,204,8,12],"complete original stage populations")
  need([q["stage"]for q in proof["stages"]]==stage_names,"ordered whole stage inventory")
  for row in proof["stages"]:need(sorted(row["applied_functions"])==sorted(stage_seen[row["stage"]]),"complete stage function set")
  manifest_rel=old_profile["source_manifest"];old_manifest_raw=bodies[manifest_rel];old_manifest=json.loads(old_manifest_raw)
  source_prefix=str(PurePosixPath(manifest_rel).parent);runtime_rel=source_prefix+"/"+old_manifest["runtime"]["path"]
  old_runtime=bodies[runtime_rel];bodies[runtime_rel]=splice(old_runtime,pairs)
  need(splice(bodies[runtime_rel],{n:(b,a)for n,(a,b)in pairs.items()})==old_runtime,"complete runtime inverse")
  need(pin(old_runtime)==proof["parent_runtime"]and pin(bodies[runtime_rel])==proof["candidate_runtime"],"whole runtime pins")
  manifest_proof=proof["manifest"];need(old_manifest_raw==manifest_proof["before_text"].encode()and
    pin(old_manifest_raw)==manifest_proof["before"],"complete manifest before")
  new_manifest_raw=manifest_proof["after_text"].encode();need(pin(new_manifest_raw)==manifest_proof["after"],"whole manifest after")
  new_manifest=json.loads(new_manifest_raw)
  expected=json.loads(old_manifest_raw);expected["name"]=new_profile["name"]
  expected["runtime"].update(sha256=pin(bodies[runtime_rel])["sha256"],blocks=44704,instructions=210241)
  need(len(proof["all64_unit_rows"])==64,"complete64 unit rows")
  for i,row in enumerate(proof["all64_unit_rows"]):
   n=row["path"];before=bodies[n];local={k:pairs[k]for k in row["changed_functions"]}
   after=splice(before,local)
   need(splice(after,{k:(b,a)for k,(a,b)in local.items()})==before,"whole unit inverse")
   need(pin(before)==row["before"]and pin(after)==row["after"],"unit complete pins");bodies[n]=after
   if row["name"]=="scan3920v1_24":need(before==after and not local,"whole unit24 unchanged")
   need(expected["units"][i]["name"]==row["name"],"original64 order")
   expected["units"][i]["sha256"]=pin(after)["sha256"]
  need(enc(expected)==new_manifest_raw,"whole manifest exact reconstruction")
  bodies[manifest_rel]=new_manifest_raw;bodies["PROFILE.json"]=new_profile_raw
  package=out/"package";package.mkdir()
  for n,b in bodies.items():
   need(pin(b)==rows[n]["after"],"whole113 output pin "+n)
   target=relative(package,n);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
  for n,w in new_profile["files"].items():need(pin(bodies[n])==w,"complete profile output role")
  def bind(path,sha=None):
   b=read(path,watch=False)
   if sha is not None:need(hashlib.sha256(b).hexdigest()==sha,"original builder exact source pin")
   return b
  runtime,units,summary=B.check_sources(new_manifest,relative(package,manifest_rel).parent,bind)
  need(summary==report["new_original_builder_summary"]and
       {k:summary[k]for k in new_profile["source_counts"]}==new_profile["source_counts"],"complete original64 gate")
  definitions={};owners={}
  for entry,b,q in units:
   if entry["name"]not in B.SUPPORT:
    for n,body in q["definitions"].items():
     need(n not in definitions,"unique function");definitions[n]=body;owners[n]=entry["name"]
  old_definitions=B.parse_source(old_runtime)["definitions"]
  need(len(definitions)==len(old_definitions)==len(proof["all4539_function_body_rows"])==4539,"complete4539")
  witnessed=set();excluded=[]
  for row in proof["all4539_function_body_rows"]:
   n=row["name"];need(n not in witnessed and pin(definitions[n])==row["after"]and
       pin(old_definitions[n])==row["before"]and owners[n]==row["unit"],"complete typed body row")
   need(old_definitions[n].split(b"\n",1)[0]==definitions[n].split(b"\n",1)[0],"every public ABI/effect header")
   if n not in pairs:need(old_definitions[n]==definitions[n],"all unmodified whole function bodies")
   if owners[n]=="scan3920v1_24":excluded.append(n);need(definitions[n]==old_definitions[n],"whole unit24 function")
   witnessed.add(n)
  need(witnessed==set(definitions)and sorted(excluded)==proof["excluded_unit24_names"]and len(excluded)==111,"complete function union")
  for n,b in bodies.items():need(read(relative(package,n),watch=False)==b,"whole written113 readback")
  for p,row in list(WATCHED.items()):need(pin(read(Path(p)))==row["pin"],"whole original inputs still identical")
  r.update(status="PASS_COMPLETE113_RESTORE_AND_INDEPENDENT_FIXED_NONUNIT24_CHAIN",candidate_package=str(package),
   all113_files=[{"path":n,**pin(b)}for n,b in sorted(bodies.items())],runtime=pin(runtime),
   original64_summary=summary,reduced_static_blocks=blocks,reduced_static_operations=operations,complete_semantic_replay=replay_rows,actual_stage_populations={k:len(v)for k,v in stage_seen.items()},
   full_zlib_EOF=True,complete_unit24_unchanged=True,complete4539_physical_body_population=True,
   all_original_input_physical_bindings=WATCHED)
 except BaseException as e:r.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  r.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
   observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)))
  (out/"REPORT.json").write_bytes(enc(r))
 print(json.dumps({"status":r["status"],"report":pin((out/"REPORT.json").read_bytes())}))
if __name__=="__main__":main()
