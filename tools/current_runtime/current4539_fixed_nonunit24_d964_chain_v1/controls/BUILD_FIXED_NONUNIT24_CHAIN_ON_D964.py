"""Compose all fixed nonunit24 compression relations on exact d964.

This new source-only identity preserves the complete low-precision/SGD unit24.
Every applied complete function relation is independently rechecked; native
qualification and old runtime success are not transferred.
"""
import argparse,collections,copy,gc,hashlib,json,os,re,resource,stat,time,types,zlib
from pathlib import Path,PurePosixPath
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
S=ROOT/"source"
PARENT_PROFILE=(58666,"9603706bdc390c65eedd86234824a8e3c5d4784a23ec6c0f3e81d78336336ba5")
PARENT_RUNTIME=(15789081,"d96409664eb10aab8fdc47b71dbd7b46865b8cebd7594d4fdfe8943af280ade4")
PROFILE_NAME="current4539-fixed-nonunit24-compression-on-d964-v1"
BASIS={
 "build.py":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
 "ORIGINAL_SOURCE_VM.py":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "FORWARD_TOTAL_SCALAR_CHECK.py":(12145,"ceee3c9bc0481a07e93754171b3f99074d706fe5474f0d6542c659ac908f1f5d"),
 "CHECK_TOTAL_CONSTANTS_RELATION.py":(12896,"fb6fe79bb13d6462893bab8884b9dacd9933e9edc6c9ed4159d9a34a87337868"),
 "CHECK_COMMON_TOTAL_VALUES.py":(10945,"40ede8a1b1bdd1907f6fdc52022bc4169a6b7c7f4e0e6c3999078864175d33df"),
 "CHECK_FIXED_89_COMPOSITION.v2.py":(3781,"792afcbc19346ba36b5cc417fb809341d7c6f8a94c2006cbf6d7f8ba60f844d6"),
 "CHECK_TOTAL_SCALAR_IDENTITIES.py":(15629,"bd8fce0b169e16ed07960b141a732e34fc9c5a40df2db25ee3e1bcaa9d6df4f3"),
 "CHECK_DEAD_FORWARD_PARAMETERS.py":(8359,"fa355cf9ba4a7d4faad3925c279ffef97356f782f5f5642d61d0c6c24db54992"),
 "CHECK_BLOCK_BISIMULATION.py":(7368,"063cd198ad5b8e4f091068a9e7820d5c45a8d1c36b7ee03de271c57651cee227")}
PROOFS=[
 ("CF_CSE","guarded-fixed-scalar-combination-v1/actual-v2/COMPLETE_SOURCE_RELATION.json.zlib",
  (983173,"e9c9f9b40a5da193fab0d143f604af1afd66f25fbffabd4f3a04ff535316434d"),
  (9489434,"3358258157421b2c90a8540c475ff0ae3b8c411f3b30742f737738914f40d1b7"),87,["r56_sgd_shared_command_v1","r56_sgd_shared_mode_overlap_v1"],131,0),
 ("IDENTITY","total-scalar-identities-v1/actual-v1/COMPLETE_SOURCE_RELATION.json.zlib",
  (2981009,"a0805e5aacd65acafea8d7b6a750f30f011ab43bb606cb5193dd1b7022167b8b"),
  (32443152,"23905fdc3fb3084cbdd26473b14ef0bd71dedce3be890edaeb5ec44b1cd6d7d7"),204,["r56_sgd_shared_command_v1"],419,0),
 ("PARAMETERS","dead-forward-parameters-on75f-v1/actual-v1/COMPLETE_SOURCE_RELATION.json.zlib",
  (296806,"125276bab53cff771fb10b283b5089542bf8cba89c4ed606875eb50ef4abad45"),
  (1704509,"f3223a2e1ba612e458fafad7b4b1008d1a086b3fc2d7f30f37b4ef0a14a9a7aa"),8,[],0,0),
 ("BLOCKS","block-coalescing-on3d4d-v1/actual-v1/COMPLETE_SOURCE_RELATION.json.zlib",
  (356155,"cf3b9c122e9dd330bd1a60576503ca3638b75fcce9f4884970dcaccce6c4658f"),
  (2403208,"84f4034bcf8a4b3c8ee67e69aafad47635820b617e22400d4a38720f207830ce"),12,[],24,18)]
ORIGINAL_FOLD_PROOFS={
 "CF":("guarded-fixed-scalar-combination-v1/controls/FIXED_CF_RELATION.json.zlib",
       (497216,"0e1098deca152409408e98e6e1299e062ce70c55ac8dde8cd2c0aa1908f188b7"),
       (3770655,"d01599a5ff033c3ee2868401465cc38e04c6cae07609b98b002979bb99e58787")),
 "CSE":("guarded-fixed-scalar-combination-v1/controls/FIXED_CSE_RELATION.json.zlib",
        (788771,"2203d3f6c52f3cf6feeac33608a102291a69b7c9a7716d958d4b505929771af6"),
        (7411088,"ba8fb58d0a0cd9d0d8640feaeeabdb9589d904111e58d71de02a109ff30aeb8a"))}
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def same(raw,expected):return (len(raw),hashlib.sha256(raw).hexdigest())==tuple(expected)
def encoded(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def compact(obj):return (json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def nine(s):return {k:getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def relative(root,name):
    p=PurePosixPath(name);need(not p.is_absolute() and str(p)==name and ".." not in p.parts and "\\" not in name,"relative path")
    r=root
    for part in p.parts:r/=part;need(not r.is_symlink(),"no symlink in input path")
    return r

def rewrite_complete_source(raw,pairs,builder):
    """Parse the entire envelope and splice every complete changed body once."""
    first=re.match(rb"hia-asm.v1 hepta.hia.program.v8 "+builder.NAME+rb"\n",raw)
    need(first is not None,"whole source envelope");cursor=first.end();prefix_end=cursor
    if raw[cursor:cursor+8]==b"exports(":
        end=raw.find(b")\n",cursor);need(end>=0,"whole exports");cursor=end+2;prefix_end=cursor
    pieces=[raw[:prefix_end]];seen=set();rows=[]
    while cursor<len(raw):
        match=builder.HEADER.match(raw,cursor);need(match is not None,"whole declaration cursor")
        name=match[1].decode()
        if match[5]==b"external()":end=match.end()
        else:
            ending=raw.find(b"\nend\n",match.end());need(ending>=0,"complete function ending");end=ending+5
        body=raw[cursor:end]
        if name in pairs:
            before,after=pairs[name];need(name not in seen and body==before,"exact unique complete body")
            need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"complete function ABI/effects retained")
            pieces.append(after);seen.add(name)
            rows.append({"function":name,"before":pin(before),"after":pin(after),"before_offset":cursor})
        else:pieces.append(body)
        cursor=end
    need(seen==set(pairs),"every requested body appears exactly once")
    return b"".join(pieces),rows

def main():
 p=argparse.ArgumentParser();p.add_argument("--package",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 x=p.parse_args();source=x.package.resolve(strict=True);out=x.output.resolve();out.mkdir(parents=True,exist_ok=False)
 start=time.monotonic();cpu=time.process_time();inputs={}
 report={"schema":"heptatorch.current4539-fixed-all-nonunit24-chain-source.v1","status":"CHECKING",
  "native_toolchain_executed":False,"native_runtime_executed":False,"Torch_executed":False,
  "full_SOURCE_admission":False,"Core_gate_grant_issued":False,"native_qualification":None,
  "aggregate_cgroup_qualification":False,"parent_native_qualification_inherited":False,
  "parent_package":str(source),"output":str(out)}
 def read(path,expected=None):
  path=Path(path);need(not any(q.is_symlink()for q in(path,*path.parents)),"non-symlink input")
  with path.open("rb")as f:
   a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular input");b=f.read();z=os.fstat(f.fileno())
  need(nine(a)==nine(z)==nine(path.stat())and len(b)==a.st_size,"complete same entity")
  if expected is not None:need(same(b,expected),"whole input pin "+str(path))
  row={"pin":pin(b),"nine_fields":nine(a)};key=str(path)
  if key in inputs:need(inputs[key]==row,"input complete readback")
  else:inputs[key]=row
  return b
 def load(name,path):
  raw=read(path,BASIS[name]);m=types.ModuleType("fixed_"+name);m.__file__=str(path)
  exec(compile(raw,str(path),"exec"),m.__dict__);return m
 def decode(path,compressed,decoded):
  packed=read(path,compressed);d=zlib.decompressobj();raw=d.decompress(packed,decoded[0]+1)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and same(raw,decoded),"strict complete proof inverse")
  return json.loads(raw),{"compressed":pin(packed),"decoded":pin(raw),"path":str(path)}
 try:
  generator=read(Path(__file__).resolve());profile_raw=read(source/"PROFILE.json",PARENT_PROFILE);profile=json.loads(profile_raw)
  need(profile["source_counts"]=={"functions":4539,"blocks":44722,"instructions":210815,"units_planned":64},"whole d964 population")
  need(profile["source_origin_index"]is None and profile["expected_native_sha256"]is None and
       profile["runtime_qualified"]is False and profile["full_pytorch_rewrite_complete"]is False,"unqualified source profile")
  names=set(profile["files"])|{"PROFILE.json",profile["builder"]["path"],profile["stack_inspector"]["path"]}
  need(len(names)==113 and {str(q.relative_to(source))for q in source.rglob("*")if q.is_file()}==names,"all113 paths")
  originals={}
  for name in sorted(names):
   w=profile["files"].get(name);originals[name]=read(relative(source,name),(w["bytes"],w["sha256"])if w else None)
  for role in("builder","stack_inspector"):
   w=profile[role];need(same(originals[w["path"]],(w["bytes"],w["sha256"])),"fixed tool role")
  B=load("build.py",source/profile["builder"]["path"]);need(B.LIMITS==profile["original14_limits"]and len(B.LIMITS)==14,"original14 caps")
  V=load("ORIGINAL_SOURCE_VM.py",ROOT/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py")
  G=load("FORWARD_TOTAL_SCALAR_CHECK.py",S/"c9a-independent-forward-v1/controls/FORWARD_TOTAL_SCALAR_CHECK.py")
  controls=S/"guarded-fixed-scalar-combination-v1/controls"
  CF=load("CHECK_TOTAL_CONSTANTS_RELATION.py",controls/"CHECK_TOTAL_CONSTANTS_RELATION.py")
  CS=load("CHECK_COMMON_TOTAL_VALUES.py",controls/"CHECK_COMMON_TOTAL_VALUES.py")
  Combo=load("CHECK_FIXED_89_COMPOSITION.v2.py",controls/"CHECK_FIXED_89_COMPOSITION.v2.py")
  I=load("CHECK_TOTAL_SCALAR_IDENTITIES.py",S/"total-scalar-identities-v1/controls/CHECK_TOTAL_SCALAR_IDENTITIES.py")
  D=load("CHECK_DEAD_FORWARD_PARAMETERS.py",S/"dead-forward-parameters-on75f-v1/controls/CHECK_DEAD_FORWARD_PARAMETERS.py")
  C=load("CHECK_BLOCK_BISIMULATION.py",S/"exact-block-coalescing-v1/controls/CHECK_BLOCK_BISIMULATION.py")
  original_fold={};fold_inputs={}
  for role,(path,cp,dp)in ORIGINAL_FOLD_PROOFS.items():original_fold[role],fold_inputs[role]=decode(S/path,cp,dp)
  composition_binding=Combo.configure(original_fold["CF"],original_fold["CSE"],CF,CS)
  manifest_relative=profile["source_manifest"];manifest=json.loads(originals[manifest_relative]);mp=relative(source,manifest_relative)
  def bind(path,sha=None):
   b=read(path)
   if sha is not None:need(pin(b)["sha256"]==sha,"original builder pin")
   return b
  runtime,old_units,old_summary=B.check_sources(manifest,mp.parent,bind)
  need(same(runtime,PARENT_RUNTIME),"complete exact d964 runtime")
  definitions={};owners={};excluded=set()
  for e,b,q in old_units:
   if e["name"]in B.SUPPORT:continue
   for n,body in q["definitions"].items():
    need(n not in definitions,"unique physical function");definitions[n]=body;owners[n]=e["name"]
    if e["name"]=="scan3920v1_24":excluded.add(n)
  need(len(definitions)==4539 and len(excluded)==111,"complete4539/excluded111 union")
  current=dict(definitions);steps=collections.defaultdict(list);stage_results=[];stage_inputs=[]
  for label,rel,cp,dp,want_applied,want_excluded,want_ops,want_blocks in PROOFS:
   fixed,fp=decode(S/rel,cp,dp);stage_inputs.append({"stage":label,**fp})
   need(fixed["original14_limits"]==B.LIMITS and fixed["full_SOURCE_admission"]is False and
        fixed["Core_gate_grant_issued"]is False,"fixed prior proof boundaries")
   applied=[];excluded_here=[];ops=blocks=0
   for name,row in fixed["changed_functions"].items():
    need(name in current and row["unit"]==owners[name],"same physical function ownership "+name)
    if name in excluded:excluded_here.append(name);continue
    before=current[name];middle=row.get("intermediate_text");after=row["after_text"].encode()
    need(before==row["before_text"].encode(),"exact sequential current body "+label+"/"+name)
    if label=="CF_CSE":
     middle=middle.encode();verified=Combo.verify(before,middle,after,[pin(b)for b in(before,middle,after)],V,G)
    elif label=="IDENTITY":
     middle=middle.encode()
     first=I.verify(before,before,middle,[pin(b)for b in(before,before,middle)],V,G)
     second=CF.check_removals(middle,after,V,G)
     verified={"before":pin(before),"intermediate":pin(middle),"after":pin(after),"folds":[],
      "deletion":{"ordinals":{"identity":first["deletion"]["ordinals"],"cleanup":second["ordinals"]},
       "totality":[{"stage":"identity",**v}for v in first["deletion"]["totality"]]+[{"stage":"unused-total-cleanup",**v}for v in second["totality"]]},
      "complete_identity_proof":first,"complete_forward_cleanup_proof":second,
      "protected_guard_and_permutation_unchanged":True,"all_observable_operations_and_all_traps_preserved":True}
    elif label=="PARAMETERS":verified=D.verify(before,after,row["certificate"],[pin(before),pin(after)],V)
    else:
     need(label=="BLOCKS","known stage");verified=C.verify(before,after,row["certificate"],[pin(before),pin(after)],V)
    need(compact(verified)==compact(row["independent_proof"]),"whole independent original proof replay "+label+"/"+name)
    need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"complete ABI/effects header")
    entry={"stage":label,"source_fixed_relation":fp,"before_text":before.decode(),"after_text":after.decode(),
      "independent_proof":verified}
    if middle is not None:entry["intermediate_text"]=middle.decode()
    if "certificate"in row:entry["certificate"]=row["certificate"]
    steps[name].append(entry);current[name]=after;applied.append(name)
    ops+=before.count(b" = ")-after.count(b" = ");blocks+=before.count(b"\nblock ")-after.count(b"\nblock ")
   need(len(applied)==want_applied and sorted(excluded_here)==sorted(want_excluded)and
        ops==want_ops and blocks==want_blocks,"exact applied/excluded stage population")
   stage_results.append({"stage":label,"applied_functions":applied,"excluded_unit24_functions":excluded_here,
    "operations_reduced":ops,"blocks_reduced":blocks,"all_applied_relations_independently_replayed":True})
   del fixed;gc.collect()
  pairs={n:(definitions[n],current[n])for n in steps if definitions[n]!=current[n]}
  need(len(pairs)==264 and len({owners[n]for n in pairs})==47 and not set(pairs)&excluded,"fixed264/47 nonunit24 union")
  for n in excluded:need(current[n]==definitions[n],"all111 unit24 bodies unchanged")
  new_runtime,positions=rewrite_complete_source(runtime,pairs,B)
  inverse,_=rewrite_complete_source(new_runtime,{n:(b,a)for n,(a,b)in pairs.items()},B)
  need(inverse==runtime,"whole runtime inverse")
  new_counts={"functions":4539,"blocks":44704,"instructions":210241,"units_planned":64}
  need(new_runtime.count(b"fn ")==4539 and new_runtime.count(b"\nblock ")==44704 and new_runtime.count(b" = ")==210241,"complete physical population")
  new_manifest=copy.deepcopy(manifest);new_manifest["name"]=PROFILE_NAME
  new_manifest["runtime"].update(sha256=pin(new_runtime)["sha256"],blocks=44704,instructions=210241)
  package=out/"package";package.mkdir()
  for name,b in originals.items():
   dest=relative(package,name);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
  source_prefix=PurePosixPath(manifest_relative).parent
  runtime_relative=str(source_prefix/PurePosixPath(manifest["runtime"]["path"]));relative(package,runtime_relative).write_bytes(new_runtime)
  unit_rows=[];changed_units=[]
  for i,(e,b,q)in enumerate(old_units):
   local={n:pairs[n]for n in q["definitions"]if n in pairs}
   after,locations=rewrite_complete_source(b,local,B);rev,_=rewrite_complete_source(after,{n:(v,u)for n,(u,v)in local.items()},B)
   need(rev==b,"complete unit inverse")
   need((e["name"]!="scan3920v1_24"and e["name"]not in B.SUPPORT)or after==b,"complete unit24 and all support bytes unchanged")
   if local:changed_units.append(e["name"])
   rel=str(source_prefix/PurePosixPath(e["path"]));relative(package,rel).write_bytes(after)
   need("expected_object_sha256"not in new_manifest["units"][i],"no inherited expected object")
   new_manifest["units"][i]["sha256"]=pin(after)["sha256"]
   unit_rows.append({"name":e["name"],"path":rel,"before":pin(b),"after":pin(after),"changed_functions":sorted(local),
    "positions":locations,"complete_inverse_exact":True,"support_fixed_byte_body":e["name"]in B.SUPPORT})
  need(len(changed_units)==47 and "scan3920v1_24"not in changed_units,"all47 modified units")
  new_manifest_raw=encoded(new_manifest);relative(package,manifest_relative).write_bytes(new_manifest_raw)
  def candidate_bind(path,sha=None):
   b=path.read_bytes()
   if sha is not None:need(pin(b)["sha256"]==sha,"candidate full pin")
   return b
  checked,new_units,new_summary=B.check_sources(new_manifest,relative(package,manifest_relative).parent,candidate_bind)
  need(checked==new_runtime and {k:new_summary[k]for k in new_counts}==new_counts,"complete original64 source gate")
  for (oe,ob,op),(ne,nb,np)in zip(old_units,new_units):
   need(oe["name"]==ne["name"]and op["signatures"]==np["signatures"]and op["imports"]==np["imports"]and
        op["exports"]==np["exports"]and op["calls"]==np["calls"],"all64 original ABI/import/export/callee sets")
  all_rows=[{"name":n,"unit":owners[n],"before":pin(definitions[n]),"after":pin(current[n]),
    "unit24_excluded":n in excluded,"stages":[e["stage"]for e in steps.get(n,[])]}for n in definitions]
  changed={n:{"unit":owners[n],"before_text":a.decode(),"after_text":b.decode(),"complete_semantic_chain":steps[n]}for n,(a,b)in pairs.items()}
  proof={"schema":"heptatorch.complete4539-fixed-nonunit24-compression-chain.inverse.v1",
   "parent_profile":pin(profile_raw),"parent_runtime":pin(runtime),"candidate_runtime":pin(new_runtime),
   "generator":pin(generator),"fixed_controls":BASIS,"fixed_stage_inputs":stage_inputs,"original_fold_inputs":fold_inputs,
   "original_composition_configuration":composition_binding,"stages":stage_results,
   "all4539_function_body_rows":all_rows,"changed_functions":changed,"all64_unit_rows":unit_rows,
   "runtime_positions":positions,"manifest":{"before_text":originals[manifest_relative].decode(),"after_text":new_manifest_raw.decode(),
    "before":pin(originals[manifest_relative]),"after":pin(new_manifest_raw)},
   "all_complete_runtime_and_unit_byte_inverses":True,"all_ABI_imports_exports_callee_sets_unchanged":True,
   "complete_unit24_unchanged":True,"excluded_unit24_names":sorted(excluded),"original14_limits":B.LIMITS,
   "old_original_builder_summary":old_summary,"new_original_builder_summary":new_summary,
   "semantics_scope":"Sequential unchanged independent proofs of all applied whole function relations; dynamic effects/calls/first traps preserved. VM instrumentation step-count and source-block debug identity are excluded.",
   "native_qualification":None,"full_SOURCE_admission":False,"Core_gate_grant_issued":False}
  proof_raw=compact(proof);packed=zlib.compress(proof_raw,9);(out/"COMPLETE_SOURCE_RELATION.json.zlib").write_bytes(packed)
  proof_pin={"compressed":{"path":"COMPLETE_SOURCE_RELATION.json.zlib",**pin(packed)},"decoded":pin(proof_raw)}
  candidate_profile=copy.deepcopy(profile);candidate_profile.update(name=PROFILE_NAME,source_counts=new_counts)
  candidate_profile["files"]={n:pin(relative(package,n).read_bytes())for n in profile["files"]}
  candidate_profile["source_derivation"]={"schema":"heptatorch.current4539-fixed-chain-complete113-source.v1",
   "parent_profile":pin(profile_raw),"parent_runtime":pin(runtime),"parent_source_derivation":profile["source_derivation"],
   "generator":pin(generator),"complete_source_relation":proof_pin,"fixed_stage_inputs":stage_inputs,
   "changed_functions":sorted(pairs),"changed_units":changed_units,"applied_stage_counts":[len(s["applied_functions"])for s in stage_results],
   "operations_reduced":574,"blocks_reduced":18,"complete_unit24_unchanged":True,"excluded_unit24_function_count":111,
   "all_original14_limits_unchanged":True,"all4539_ABI_and_full64_declarations_unchanged":True,
   "all_dynamic_calls_memory_and_potentially_trapping_operations_preserved_in_order":True,
   "parent_native_qualification_inherited":False,"native_qualification":None,"full_SOURCE_admission":False,"Core_gate_grant_issued":False}
  candidate_profile_raw=encoded(candidate_profile);(package/"PROFILE.json").write_bytes(candidate_profile_raw)
  allowed={"name","source_counts","files","source_derivation"}
  need(compact({k:v for k,v in profile.items()if k not in allowed})==
       compact({k:v for k,v in candidate_profile.items()if k not in allowed}),"all other profile values unchanged")
  profile_inverse={"schema":"heptatorch.complete-profile-field-inverse.v1","allowed_changed_top_level_fields":sorted(allowed),
   "before_text":profile_raw.decode(),"after_text":candidate_profile_raw.decode(),"before":pin(profile_raw),
   "after":pin(candidate_profile_raw),"all_other_top_level_values_exactly_equal":True}
  (out/"COMPLETE_PROFILE_INVERSE.json").write_bytes(encoded(profile_inverse))
  changed_files={r["path"]for r in unit_rows if r["before"]!=r["after"]}|{runtime_relative,manifest_relative,"PROFILE.json"}
  inventory=[]
  for name in sorted(names):
   old=originals[name];new=relative(package,name).read_bytes()
   need(name in changed_files or old==new,"unlisted whole file change")
   inventory.append({"path":name,"before":pin(old),"after":pin(new),"changed":old!=new})
  need(len(inventory)==113 and {str(q.relative_to(package))for q in package.rglob("*")if q.is_file()}==names,"all113 exact outputs")
  for name,w in candidate_profile["files"].items():need(pin(relative(package,name).read_bytes())==w,"whole profile file")
  for path,row in list(inputs.items()):need(pin(read(Path(path)))==row["pin"],"all original input entities and contents unchanged")
  report.update(status="PASS_COMPLETE4539_FIXED_CHAIN_SOURCE_ONLY",candidate_package=str(package),
   parent_profile=pin(profile_raw),candidate_profile=pin(candidate_profile_raw),candidate_runtime=pin(new_runtime),
   complete_source_relation=proof_pin,whole_profile_inverse=pin((out/"COMPLETE_PROFILE_INVERSE.json").read_bytes()),
   changed_functions=len(pairs),changed_units=changed_units,all113_files=inventory,
   operations_reduced=574,blocks_reduced=18,stages=stage_results,complete_unit24_unchanged=True,
   excluded_unit24_function_count=111,original14_limits=B.LIMITS,
   old_original_builder_summary=old_summary,new_original_builder_summary=new_summary,
   all_original_source_inputs_unchanged=True,inputs=inputs)
 except BaseException as e:report.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  report.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
   observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),
   observed_nice=os.getpriority(os.PRIO_PROCESS,0))
  (out/"REPORT.json").write_bytes(encoded(report))
 print(json.dumps({k:report[k]for k in("status","candidate_package","candidate_runtime","candidate_profile",
  "changed_functions","operations_reduced","blocks_reduced","elapsed_seconds","process_CPU_seconds")}))
if __name__=="__main__":main()
