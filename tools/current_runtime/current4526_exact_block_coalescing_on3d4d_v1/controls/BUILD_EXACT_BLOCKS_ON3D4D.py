"""Apply twelve fixed exact-block relations to a new complete3d4d successor.

The independent checker admits each complete relation.  The original source
builder still checks all64 units and the aggregate.  No native code is executed.
"""
import argparse,collections,copy,hashlib,json,os,re,resource,stat,time,types,zlib
from pathlib import Path,PurePosixPath
PARENT_PROFILE=(80528,"c2606c4f67759ec04170cb6372c5d909596faafa85475d022ad310a5423eead8")
PARENT_RUNTIME=(15855961,"3d4d6ce9d366198fa26066754047cccfc58b7a9a6c96da02a69b20beef4eeadc")
CENSUS=(343689,"4f32bad9f74ef29dd888754721fefb07e17b3b4c0f9620380bd93d6a473a55e2")
CENSUS_DECODED=(2245480,"fb7117af1b8fc559de4d2ee95ffefedb079aaf346fe4a455f8973ad99a3f1dc5")
FIXTURE_REPORT=(1638,"149fe5f870b0062286e95b1d7c98b7949b1ad32a219fc744aa427c4cc2241738")
FIXTURE_PROOF=(80414,"9d192f275bb0e8ac2117ff7b1d5f42e13654448a2d8ea70fa6e3de451513e04a")
BASIS={
 "build.py":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
 "ORIGINAL_SOURCE_VM.py":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "CHECK_BLOCK_BISIMULATION.py":(7368,"063cd198ad5b8e4f091068a9e7820d5c45a8d1c36b7ee03de271c57651cee227")}
FIXED_FUNCTIONS={"backward_command","dtype_original_graph_node_release","f32_grad_fill_previous_tensor_v1",
 "native_f32_nograd_fill_admit_v1","normalization_cast_backward_r46_v1","normalization_cast_capture_r46_v1",
 "normalization_cast_local_r46_v1","rankn_cast_ad_header_r46_v1","ranknmmad3128_gradient_public",
 "retained_enable","scanad3845_input","tensor_row_release"}
FIXED_UNITS={"normalization_cast_high_r46_v1","normalization_cast_low_r46_v1",
 "numeric_capacity_partition_r40_v1","resize_inplace_storage_v1","scan3920v1_03","scan3920v1_04",
 "scan3920v1_21","scan3920v1_22","scan3920v1_28"}
PROFILE_NAME="current4526-exact-block-coalescing-on3d4d-v1"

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
 a=argparse.ArgumentParser();a.add_argument("--package",type=Path,required=True)
 a.add_argument("--census",type=Path,required=True);a.add_argument("--fixtures",type=Path,required=True)
 a.add_argument("--checker",type=Path,required=True);a.add_argument("--vm",type=Path,required=True)
 a.add_argument("--output",type=Path,required=True);x=a.parse_args()
 source=x.package.resolve(strict=True);out=x.output.resolve();out.mkdir(parents=True,exist_ok=False)
 start=time.monotonic();cpu=time.process_time();inputs={}
 report={"schema":"heptatorch.complete4526.exact-block-coalescing-source-component.v1","status":"CHECKING",
  "native_toolchain_executed":False,"native_runtime_executed":False,"Torch_executed":False,
  "full_SOURCE_admission":False,"Core_gate_grant_issued":False,"native_qualification":None,
  "aggregate_cgroup_qualification":False,"parent_native_qualification_inherited":False,
  "parent_package":str(source),"output":str(out)}
 def read(path,expected=None):
  path=Path(path);need(not any(p.is_symlink()for p in(path,*path.parents)),"non-symlink path")
  with path.open("rb")as f:
   before=nine(os.fstat(f.fileno()));need(stat.S_ISREG(before["st_mode"]),"regular input")
   raw=f.read();after=nine(os.fstat(f.fileno()))
  need(before==after==nine(path.stat())and len(raw)==before["st_size"],"same physical complete input")
  if expected is not None:need(same(raw,expected),"fixed whole input "+str(path))
  row={"pin":pin(raw),"nine_fields":before};key=str(path)
  if key in inputs:need(inputs[key]==row,"all input rereads preserve content and entity")
  else:inputs[key]=row
  return raw
 def load(name,path):
  raw=read(path,BASIS[name]);m=types.ModuleType("fixed_"+name);m.__file__=str(path)
  exec(compile(raw,str(path),"exec"),m.__dict__);return m
 try:
  generator=read(Path(__file__).resolve());profile_raw=read(source/"PROFILE.json",PARENT_PROFILE);profile=json.loads(profile_raw)
  need(profile["source_origin_index"]is None and profile["expected_native_sha256"]is None and
       profile["runtime_qualified"]is False and profile["full_pytorch_rewrite_complete"]is False,
       "source-only parent profile")
  expected_counts={"functions":4526,"blocks":44616,"instructions":209865,"units_planned":64}
  need(profile["source_counts"]==expected_counts,"whole parent population")
  names=set(profile["files"])|{"PROFILE.json",profile["builder"]["path"],profile["stack_inspector"]["path"]}
  need(len(names)==113 and {str(p.relative_to(source))for p in source.rglob("*")if p.is_file()}==names,"complete113")
  originals={}
  for name in sorted(names):
   want=(profile["files"][name]["bytes"],profile["files"][name]["sha256"])if name in profile["files"]else None
   originals[name]=read(relative(source,name),want)
  for role in("builder","stack_inspector"):
   e=profile[role];need(same(originals[e["path"]],(e["bytes"],e["sha256"])),"fixed tool role")
  B=load("build.py",source/profile["builder"]["path"]);V=load("ORIGINAL_SOURCE_VM.py",x.vm)
  C=load("CHECK_BLOCK_BISIMULATION.py",x.checker)
  need(B.LIMITS==profile["original14_limits"]and len(B.LIMITS)==14,"all original14 limits")
  census_packed=read(x.census,CENSUS);d=zlib.decompressobj();census_raw=d.decompress(census_packed,CENSUS_DECODED[0]+1)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and same(census_raw,CENSUS_DECODED),"strict complete census zlib")
  census=json.loads(census_raw)
  need(census["parent_profile"]==pin(profile_raw)and census["parent_runtime"]=={"bytes":PARENT_RUNTIME[0],"sha256":PARENT_RUNTIME[1]}and
       census["all14_limits"]==B.LIMITS and census["candidate_package_admitted"]is False,"census role binding")
  fixture_raw=read(x.fixtures/"REPORT.json",FIXTURE_REPORT);fixture=json.loads(fixture_raw)
  fixture_proof=read(x.fixtures/"COMPLETE_CONTROLS_PROOF.json",FIXTURE_PROOF)
  need(fixture["status"]=="PASS_8_RELATIONS_22_SEMANTIC_REFUSALS_38_VM_COMPARISONS"and
       fixture["proof"]==pin(fixture_proof)and fixture["native_executed"]is False and
       fixture["original_VM_comparisons"]==38 and fixture["updated_pin_semantic_refusals"]==22,"fixed actual finite controls")
  manifest_relative=profile["source_manifest"];manifest=json.loads(originals[manifest_relative])
  manifest_path=relative(source,manifest_relative)
  def bind(path,sha=None):
   raw=read(path)
   if sha is not None:need(pin(raw)["sha256"]==sha,"complete source binding")
   return raw
  runtime,old_units,old_summary=B.check_sources(manifest,manifest_path.parent,bind)
  need(same(runtime,PARENT_RUNTIME)and old_summary==census["original64_source_gate"],"same complete original64 inputs")
  definitions={};owners={};excluded=set()
  for entry,raw,parsed in old_units:
   if entry["name"]in B.SUPPORT:continue
   for name,body in parsed["definitions"].items():
    need(name not in definitions,"unique definition");definitions[name]=body;owners[name]=entry["name"]
    if entry["name"]=="scan3920v1_24":excluded.add(name)
  need(len(definitions)==4526 and len(excluded)==98 and sorted(excluded)==census["complete_unit24_excluded_functions"],"all4526 and excluded98")
  rows=census["all4526_bodies"];need(len(rows)==4526 and len({r["name"]for r in rows})==4526,"complete census rows")
  old_rows={r["name"]:r for r in rows};need(set(old_rows)==set(definitions),"every original function")
  changes=census["changed_bodies"];need(set(changes)==FIXED_FUNCTIONS and not FIXED_FUNCTIONS&excluded,"exact twelve nonunit24 changes")
  pairs={};functions={};all_functions=[];blocks=operations=0;opcounts=collections.Counter()
  for name,before in definitions.items():
   row=old_rows[name];need(row["before"]==pin(before)and row["unit"]==owners[name]and row["unit24_excluded"]is(name in excluded),"full census before binding")
   after=before
   if name in changes:
    r=changes[name];after=r["after_text"].encode()
    need(before==r["before_text"].encode()and r["unit"]==owners[name],"whole changed body physical binding")
    q=C.verify(before,after,r["certificate"],[pin(before),pin(after)],V)
    need(compact(q)==compact(r["independent_proof"]),"complete independent bisimulation replay")
    need(q["removed_blocks"],"nonempty block coalescing")
    pairs[name]=(before,after);functions[name]={"unit":owners[name],"before_text":before.decode(),"after_text":after.decode(),
      "certificate":r["certificate"],"independent_proof":q}
    blocks+=len(q["removed_blocks"]);operations+=before.count(b" = ")-after.count(b" = ")
    f=V.parse(before.decode())
    for label in q["removed_blocks"]:
     for inst in f["blocks"][label]["code"]:
      if inst[0]=="op":opcounts[inst[2]]+=1
   need(row["after"]==pin(after)and row["changed"]is(before!=after),"census output")
   need(name not in excluded or before==after,"every unit24 body unchanged")
   all_functions.append({"name":name,"unit":owners[name],"before":pin(before),"after":pin(after),
    "complete_header_unchanged":before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"unit24_excluded":name in excluded})
  need(blocks==18 and operations==24 and dict(opcounts)=={"call":10,"const":11,"compare.eq":3},"exact static coalesced population")
  need({owners[n]for n in pairs}==FIXED_UNITS,"exact nine units")
  new_runtime,positions=rewrite_complete_source(runtime,pairs,B)
  inverse,_=rewrite_complete_source(new_runtime,{n:(b,a)for n,(a,b)in pairs.items()},B)
  need(inverse==runtime,"whole runtime inverse")
  new_manifest=copy.deepcopy(manifest);new_manifest["name"]=PROFILE_NAME
  new_manifest["runtime"].update(sha256=pin(new_runtime)["sha256"],blocks=44598,instructions=209841)
  need(new_runtime.count(b"fn ")==runtime.count(b"fn ")and runtime.count(b"\nblock ")-new_runtime.count(b"\nblock ")==18 and
       runtime.count(b" = ")-new_runtime.count(b" = ")==24,"whole runtime counts")
  candidate=out/"package";candidate.mkdir()
  for name,raw in originals.items():
   dest=relative(candidate,name);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
  source_prefix=PurePosixPath(manifest_relative).parent
  runtime_relative=str(source_prefix/PurePosixPath(manifest["runtime"]["path"]))
  relative(candidate,runtime_relative).write_bytes(new_runtime)
  unit_rows=[];changed_units=[]
  for i,(entry,before,parsed)in enumerate(old_units):
   local={n:pairs[n]for n in parsed["definitions"]if n in pairs and entry["name"]not in B.SUPPORT}
   after,unit_positions=rewrite_complete_source(before,local,B)
   inverse,_=rewrite_complete_source(after,{n:(b,a)for n,(a,b)in local.items()},B)
   need(inverse==before,"whole unit inverse")
   if local:changed_units.append(entry["name"])
   need(entry["name"]!="scan3920v1_24"or after==before,"whole unit24 byte equality")
   need(entry["name"]not in B.SUPPORT or after==before,"whole support unit byte equality")
   rel=str(source_prefix/PurePosixPath(entry["path"]));relative(candidate,rel).write_bytes(after)
   need("expected_object_sha256"not in new_manifest["units"][i],"no previous native image expected")
   new_manifest["units"][i]["sha256"]=pin(after)["sha256"]
   unit_rows.append({"name":entry["name"],"path":rel,"before":pin(before),"after":pin(after),
    "changed_functions":sorted(local),"positions":unit_positions,"complete_inverse_exact":True,
    "support_fixed_byte_body":entry["name"]in B.SUPPORT})
  need(set(changed_units)==FIXED_UNITS and len(changed_units)==9,"all nine modified units")
  new_manifest_raw=encoded(new_manifest);relative(candidate,manifest_relative).write_bytes(new_manifest_raw)
  def candidate_bind(path,sha=None):
   b=path.read_bytes()
   if sha is not None:need(pin(b)["sha256"]==sha,"whole candidate source pin")
   return b
  checked_runtime,new_units,new_summary=B.check_sources(new_manifest,relative(candidate,manifest_relative).parent,candidate_bind)
  new_counts={"functions":4526,"blocks":44598,"instructions":209841,"units_planned":64}
  need(checked_runtime==new_runtime and {k:new_summary[k]for k in new_counts}==new_counts,"original full64 gate exact candidate")
  for (oe,ob,op),(ne,nb,np)in zip(old_units,new_units):
   need(oe["name"]==ne["name"]and op["signatures"]==np["signatures"]and op["imports"]==np["imports"]and
        op["exports"]==np["exports"]and op["calls"]==np["calls"],"full64 ABI declarations import export callee sets")
  changed_files=[r["path"]for r in unit_rows if r["before"]!=r["after"]]+[runtime_relative,manifest_relative,"PROFILE.json"]
  proof={"schema":"heptatorch.complete4526.block-bisimulation-on3d4d.inverse.v1","parent_profile":pin(profile_raw),
   "parent_runtime":pin(runtime),"candidate_runtime":pin(new_runtime),"generator":pin(generator),"fixed_controls":BASIS,
   "complete_census":{"compressed":pin(census_packed),"decoded":pin(census_raw)},
   "actual_finite_controls":{"report":pin(fixture_raw),"proof":pin(fixture_proof)},
   "all4526_function_body_rows":all_functions,"changed_functions":functions,"all64_unit_rows":unit_rows,
   "runtime_positions":positions,"manifest":{"before_text":originals[manifest_relative].decode(),"after_text":new_manifest_raw.decode(),
     "before":pin(originals[manifest_relative]),"after":pin(new_manifest_raw)},
   "all_complete_runtime_and_unit_byte_inverses":True,"all_ABI_imports_exports_callee_sets_unchanged":True,
   "original14_limits":B.LIMITS,"old_original_builder_summary":old_summary,"new_original_builder_summary":new_summary,
   "coalesced_static_blocks":blocks,"coalesced_static_operations":operations,"coalesced_static_operation_counts":dict(opcounts),
   "complete_unit24_unchanged":True,"excluded_unit24_names":sorted(excluded),
   "all_kept_operation_lines_exact_original_bytes":True,
   "semantics_scope":"All original typed inputs: identical ordered dynamic operations, memory effects, call values and first traps through the complete block relation, including infinite executions. Static block labels and debug observation identities are not preserved.",
   "native_qualification":None,"full_SOURCE_admission":False,"Core_gate_grant_issued":False}
  proof_raw=compact(proof);packed=zlib.compress(proof_raw,9);(out/"COMPLETE_SOURCE_RELATION.json.zlib").write_bytes(packed)
  proof_pin={"compressed":{"path":"COMPLETE_SOURCE_RELATION.json.zlib",**pin(packed)},"decoded":pin(proof_raw)}
  candidate_profile=copy.deepcopy(profile);candidate_profile.update(name=PROFILE_NAME,source_counts=new_counts)
  candidate_profile["files"]={n:pin(relative(candidate,n).read_bytes())for n in profile["files"]}
  candidate_profile["source_derivation"]={"schema":"heptatorch.block-bisimulation-on3d4d.complete113-source.v1",
   "parent_profile":pin(profile_raw),"parent_runtime":pin(runtime),"parent_source_derivation":profile["source_derivation"],
   "generator":pin(generator),"complete_source_relation":proof_pin,"complete_census":{"compressed":pin(census_packed),"decoded":pin(census_raw)},
   "actual_finite_controls":{"report":pin(fixture_raw),"proof":pin(fixture_proof)},
   "changed_functions":sorted(pairs),"changed_units":changed_units,"coalesced_static_blocks":blocks,
   "coalesced_static_operations":operations,"coalesced_static_operation_counts":dict(opcounts),
   "complete_unit24_unchanged":True,"excluded_unit24_function_count":98,
   "all_original14_limits_unchanged":True,"all4526_ABI_and_full64_declarations_unchanged":True,
   "all_dynamic_calls_memory_and_potentially_trapping_operations_preserved_in_order":True,
   "only_exact_closed_block_relations_applied":True,"parent_native_qualification_inherited":False,
   "native_qualification":None,"full_SOURCE_admission":False,"Core_gate_grant_issued":False}
  candidate_profile_raw=encoded(candidate_profile);(candidate/"PROFILE.json").write_bytes(candidate_profile_raw)
  allowed={"name","source_counts","files","source_derivation"}
  need(compact({k:v for k,v in profile.items()if k not in allowed})==
       compact({k:v for k,v in candidate_profile.items()if k not in allowed}),"all other profile values type-sensitively identical")
  profile_inverse={"schema":"heptatorch.complete-profile-field-inverse.v1","allowed_changed_top_level_fields":sorted(allowed),
   "before_text":profile_raw.decode(),"after_text":candidate_profile_raw.decode(),"before":pin(profile_raw),
   "after":pin(candidate_profile_raw),"all_other_top_level_values_exactly_equal":True}
  (out/"COMPLETE_PROFILE_INVERSE.json").write_bytes(encoded(profile_inverse))
  inventory=[]
  for name in sorted(names):
   old=originals[name];new=relative(candidate,name).read_bytes()
   if name not in changed_files:need(old==new,"unlisted file byte change")
   inventory.append({"path":name,"before":pin(old),"after":pin(new),"changed":old!=new})
  need(len(inventory)==113 and {str(p.relative_to(candidate))for p in candidate.rglob("*")if p.is_file()}==names,"whole113 candidate")
  for name,p in candidate_profile["files"].items():need(pin(relative(candidate,name).read_bytes())==p,"whole profile output pin")
  for path,row in list(inputs.items()):need(pin(read(Path(path)))==row["pin"],"all input content/entities unchanged after construction")
  report.update(status="PASS_COMPLETE4526_EXACT_BLOCK_BISIMULATION_SOURCE_ONLY",candidate_package=str(candidate),
   parent_profile=pin(profile_raw),candidate_profile=pin(candidate_profile_raw),candidate_runtime=pin(new_runtime),
   complete_source_relation=proof_pin,whole_profile_inverse=pin((out/"COMPLETE_PROFILE_INVERSE.json").read_bytes()),
   changed_functions=len(pairs),changed_units=changed_units,all113_files=inventory,
   coalesced_static_blocks=blocks,coalesced_static_operations=operations,coalesced_static_operation_counts=dict(opcounts),
   complete_unit24_unchanged=True,excluded_unit24_function_count=len(excluded),original14_limits=B.LIMITS,
   old_original_builder_summary=old_summary,new_original_builder_summary=new_summary,
   all_original_source_inputs_unchanged=True,inputs=inputs)
 except BaseException as e:report.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  report.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
   observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),
   observed_nice=os.getpriority(os.PRIO_PROCESS,0))
  (out/"REPORT.json").write_bytes(encoded(report))
 print(json.dumps({k:report[k]for k in("status","candidate_package","candidate_runtime","candidate_profile",
  "coalesced_static_blocks","coalesced_static_operations","elapsed_seconds","process_CPU_seconds")}))
if __name__=="__main__":main()
