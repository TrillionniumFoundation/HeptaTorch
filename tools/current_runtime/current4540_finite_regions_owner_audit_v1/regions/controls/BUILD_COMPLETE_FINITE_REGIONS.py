"""Apply 98 independently checked finite-region relations to exact d26.

The independent checker admits each complete relation.  The original source
builder still checks all64 units and the aggregate.  No native code is executed.
"""
import argparse,collections,copy,hashlib,json,os,re,resource,stat,time,types,zlib
from pathlib import Path,PurePosixPath
PARENT_PROFILE=(75226,"28be885edc8ce2309fc9e0209d50d8988d7093ee6f89565f7178f84928b05b40")
PARENT_RUNTIME=(15900511,"d26d78697b0f63b475ddf483d164bf7b98a23ea521cf3e0c55c3b3768bbcc2a9")
CENSUS=(980051,"c996f2fd7a5ba5d66d50bdca98efea7e8040802d9fffbb2ac228aecebc2f7485")
CENSUS_DECODED=(9087562,"0871e9252c0f8da59538a4aa268be98946b46aef767c378ee4bbe6736bdc9305")
FIXTURE_REPORT=(607,"2c09dc7a49195f867c96623bcd42e67389c6dc3478c6309d0509bdeaca865eb1")
FIXTURE_PROOF=(66247,"4afdab786bcbb1c33624e80de918031c2411a67a72dfa4403ee1e90a8b30e454")
BASIS={
 "build.py":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
 "ORIGINAL_SOURCE_VM.py":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "CHECK_FINITE_REGIONS.py":(9096,"56073319d349d23e12118ed353883319f937630a5c4983f87f55c4f73c87b274")}
FIXED_FUNCTIONS=set(["adam_f32_rsqrt_correction_r46_v1","capacity_f32_nll_shared_cascade_r46_v1","capacity_f32_pointwise_parameter_forward_r46_v1","classnll3410_forward_reduced","complex_ad_dense_header_r46_v1","complex_ad_leaf_state_r44_v1","complex_component_carrier_v1","complex_fill_v1","dist_dropout","dropout_command_transition32_r46_v1","f64dag_leaf_buffer_v1","f64partial_dag_command_execute_r46_v1","f64partial_dag_execute_r46_v1","f64permview_inverse_gradient_v1","f64scalarview_holds_v1","f64scalarview_local_v1","hardsigmoid_inplace_capture64_r46_v1","hardsigmoid_inplace_holds64_r46_v1","layernorm_dispatch_saved_failure_r46_v1","layernorm_node_r46_v1","layernorm_saved_dense_header32_r46_v1","layernorm_saved_source_bridge_r46_v1","logical_reduce","native_f32_owned_graph_query_r46_v1","native_f32_tanhshrink","native_f32_tanhshrink_backward_word","native_gelu_erf_table_f64","native_gelu_exp_table_f64","native_half_exp","native_half_log","native_half_sigmoid","native_half_tanh","native_half_view_abs","native_nan_to_num_mask_initial_stride","native_softmin_protocol_nograd_softmax","nll_saved_private_logsoftmax_header32_r46_v1","normalization_activation_original_dense_header_r46_v1","normalization_activation_original_f64_partial_execute_r46_v1","normalization_cast_backward_r46_v1","normalization_cast_command_execute_r46_v1","normalization_cast_dense_header_r46_v1","normalization_cast_layout_valid_r46_v1","opt_in_integral_prod","optimizer_audit","owned_rankn_adam_geometry","pool_point","pool_point_forward","public_f64_empty_strided_view","r41_mul_backward","r41_selfmul_backward","r41_selfmul_forward","r43_f64_owned_history_capture_v1","r43_f64_saved_copy_query_v1","r45_f64_untracked_root_valid","rank_transition_copy_body_cast_r46_v1","rankn_as_strided_vjp_base_admit","rankn_cast_ad_header_r46_v1","rankn_clone_common_previous_command","rankn_create_from_wire","rankn_expand225_fill","rankn_expand225_make","rankn_half_arithmetic_previous_command","rankn_join_promoted_base","rankn_logical_reduce_tensor","rankn_make_descriptor","rankn_views_geometry_valid","ranknf64prefix_chain","ranknf64prefix_previous_ranknf64suffix_chain","ranknf64suffix_geometry","ranknmmad3128_geometry","reduction_plan","scalar_float_fill_convert","sd_accumulator_command","shape_previous_to_command","softmax","strided60015_alias_from_wire","strided60015_gradient_structure","strided_numeric_seed_reduce_v1","stridedretain60025_command","tad218_add_layout_compare","tb220_grad_layout","tb221_alias_from_wire","to_view_sync_requires","tosgd_momentum_layout","trans64_2448_exp_scale","trans64_2448_exp_tail","trans64_2448_log_center","trans64_2448_log_inverse","typed_autograd217_gradient_structure","typedviewinline2776_alias_wire","typedviewinline2776_previous_alias_wire","u1524_rankn_leaf_alias_from_wire","u1524_rankn_leaf_geometry_valid","u1524_rankn_masked_scatter_fill","u1524_rankn_masked_scatter_tensor","u1524_rankn_where_fill","u1542_rankn_adview_geometry_valid","u1555_rankn_descriptor_valid"])
FIXED_UNITS=set(["f32_f64_fill_joint_partition_r40_v1_extra_1","f64_bcast_union_r38_v1","f64_normalization_low_r46_v1","f64_view_dag_low_v1","hardsigmoid_inplace_f64_low_r46_v1","hardsigmoid_inplace_r46_v1","integration3941_partition_r40_v1","layernorm_interface_r46_v1","layernorm_math_r46_v1","normalization_activation_interop_high_r46_v1","normalization_activation_interop_low_r46_v1","normalization_cast_high_r46_v1","numeric_capacity_partition_r40_v1","rankn_mul_pair_r41_v1","resize_inplace_storage_v1","scan3920v1_00","scan3920v1_01","scan3920v1_02","scan3920v1_03","scan3920v1_05","scan3920v1_07","scan3920v1_08","scan3920v1_11","scan3920v1_12","scan3920v1_13","scan3920v1_14","scan3920v1_15","scan3920v1_16","scan3920v1_18","scan3920v1_19","scan3920v1_20","scan3920v1_21","scan3920v1_23","scan3920v1_25","scan3920v1_27","scan3920v1_28","silu_inplace_f32_forward_v1"])
PROFILE_NAME="current4539-finite-region-fusion-on-d26-v1"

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
 report={"schema":"heptatorch.complete4539.finite-region-source-component.v1","status":"CHECKING",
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
  expected_counts={"functions":4539,"blocks":44704,"instructions":210241,"units_planned":64}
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
  C=load("CHECK_FINITE_REGIONS.py",x.checker)
  need(B.LIMITS==profile["original14_limits"]and len(B.LIMITS)==14,"all original14 limits")
  census_packed=read(x.census,CENSUS);d=zlib.decompressobj();census_raw=d.decompress(census_packed,CENSUS_DECODED[0]+1)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and same(census_raw,CENSUS_DECODED),"strict complete census zlib")
  census=json.loads(census_raw)
  need(census["parent_profile"]==pin(profile_raw)and census["parent_runtime"]=={"bytes":PARENT_RUNTIME[0],"sha256":PARENT_RUNTIME[1]}and
       census["all14_limits"]==B.LIMITS and census["candidate_package_admitted"]is False,"census role binding")
  fixture_raw=read(x.fixtures/"REPORT.json",FIXTURE_REPORT);fixture=json.loads(fixture_raw)
  fixture_proof=read(x.fixtures/"COMPLETE_CONTROLS_PROOF.json",FIXTURE_PROOF)
  need(fixture["status"]=="PASS_8_REGIONS_27_SEMANTIC_REFUSALS_40_ORIGINAL_VM_COMPARISONS"and
       fixture["proof"]==pin(fixture_proof)and fixture["native_executed"]is False and
       fixture["VM_comparisons"]==40 and fixture["semantic_refusals"]==27,"fixed actual finite controls")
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
  need(len(definitions)==4539 and len(excluded)==111 and sorted(excluded)==census["complete_unit24_excluded_functions"],"all4539 and excluded111")
  rows=census["all4539_bodies"];need(len(rows)==4539 and len({r["name"]for r in rows})==4539,"complete census rows")
  old_rows={r["name"]:r for r in rows};need(set(old_rows)==set(definitions),"every original function")
  changes=census["changed_bodies"];need(set(changes)==FIXED_FUNCTIONS and not FIXED_FUNCTIONS&excluded,"exact 98 nonunit24 changes")
  pairs={};functions={};all_functions=[];blocks=operations=boundary_parameters=0;opcounts=collections.Counter()
  for name,before in definitions.items():
   row=old_rows[name];need(row["before"]==pin(before)and row["unit"]==owners[name]and row["unit24_excluded"]is(name in excluded),"full census before binding")
   after=before
   if name in changes:
    r=changes[name];after=r["after_text"].encode()
    need(before==r["before_text"].encode()and r["unit"]==owners[name],"whole changed body physical binding")
    q=C.verify(before,after,r["certificate"],[pin(before),pin(after)],V)
    need(compact(q)==compact(r["independent_proof"]),"complete independent finite-region replay")
    need(q["removed_blocks"],"nonempty straight-line region fusion")
    pairs[name]=(before,after);functions[name]={"unit":owners[name],"before_text":before.decode(),"after_text":after.decode(),
      "certificate":r["certificate"],"independent_proof":q}
    blocks+=len(q["removed_blocks"]);boundary_parameters+=q["removed_boundary_parameters"];operations+=before.count(b" = ")-after.count(b" = ")
    f=V.parse(before.decode())
    for label in q["removed_blocks"]:
     for inst in f["blocks"][label]["code"]:
      if inst[0]=="op":opcounts[inst[2]]+=1
   need(row["after"]==pin(after)and row["changed"]is(before!=after),"census output")
   need(name not in excluded or before==after,"every unit24 body unchanged")
   all_functions.append({"name":name,"unit":owners[name],"before":pin(before),"after":pin(after),
    "complete_header_unchanged":before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"unit24_excluded":name in excluded})
  need(blocks==147 and operations==0 and boundary_parameters==944 and dict(opcounts)=={"bit.and":10,"bool.and":75,"bool.or":23,"buffer.len":1,"call":206,"compare.eq":109,"compare.ge":7,"compare.gt":15,"compare.le":33,"compare.lt":8,"compare.ne":34,"const":322,"int.add.wrap":113,"int.cast":1,"int.mul.wrap":13,"int.rem.checked":8,"int.shr.checked":2,"int.sub.wrap":3,"select":6},"exact unchanged operation population and finite parameter boundaries")
  need({owners[n]for n in pairs}==FIXED_UNITS,"exact 37 units")
  new_runtime,positions=rewrite_complete_source(runtime,pairs,B)
  inverse,_=rewrite_complete_source(new_runtime,{n:(b,a)for n,(a,b)in pairs.items()},B)
  need(inverse==runtime,"whole runtime inverse")
  new_manifest=copy.deepcopy(manifest);new_manifest["name"]=PROFILE_NAME
  new_manifest["runtime"].update(sha256=pin(new_runtime)["sha256"],blocks=44557,instructions=210241)
  need(new_runtime.count(b"fn ")==runtime.count(b"fn ")and runtime.count(b"\nblock ")-new_runtime.count(b"\nblock ")==147 and
       runtime.count(b" = ")-new_runtime.count(b" = ")==0,"whole runtime counts")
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
  need(set(changed_units)==FIXED_UNITS and len(changed_units)==37,"all 37 modified units")
  new_manifest_raw=encoded(new_manifest);relative(candidate,manifest_relative).write_bytes(new_manifest_raw)
  def candidate_bind(path,sha=None):
   b=path.read_bytes()
   if sha is not None:need(pin(b)["sha256"]==sha,"whole candidate source pin")
   return b
  checked_runtime,new_units,new_summary=B.check_sources(new_manifest,relative(candidate,manifest_relative).parent,candidate_bind)
  new_counts={"functions":4539,"blocks":44557,"instructions":210241,"units_planned":64}
  need(checked_runtime==new_runtime and {k:new_summary[k]for k in new_counts}==new_counts,"original full64 gate exact candidate")
  for (oe,ob,op),(ne,nb,np)in zip(old_units,new_units):
   need(oe["name"]==ne["name"]and op["signatures"]==np["signatures"]and op["imports"]==np["imports"]and
        op["exports"]==np["exports"]and op["calls"]==np["calls"],"full64 ABI declarations import export callee sets")
  changed_files=[r["path"]for r in unit_rows if r["before"]!=r["after"]]+[runtime_relative,manifest_relative,"PROFILE.json"]
  proof={"schema":"heptatorch.complete4539.finite-region-on-d26.inverse.v1","parent_profile":pin(profile_raw),
   "parent_runtime":pin(runtime),"candidate_runtime":pin(new_runtime),"generator":pin(generator),"fixed_controls":BASIS,
   "complete_census":{"compressed":pin(census_packed),"decoded":pin(census_raw)},
   "actual_finite_controls":{"report":pin(fixture_raw),"proof":pin(fixture_proof)},
   "all4539_function_body_rows":all_functions,"changed_functions":functions,"all64_unit_rows":unit_rows,
   "runtime_positions":positions,"manifest":{"before_text":originals[manifest_relative].decode(),"after_text":new_manifest_raw.decode(),
     "before":pin(originals[manifest_relative]),"after":pin(new_manifest_raw)},
   "all_complete_runtime_and_unit_byte_inverses":True,"all_ABI_imports_exports_callee_sets_unchanged":True,
   "original14_limits":B.LIMITS,"old_original_builder_summary":old_summary,"new_original_builder_summary":new_summary,
   "fused_static_blocks":blocks,"removed_static_operations":operations,"inlined_original_operation_counts":dict(opcounts),
   "complete_unit24_unchanged":True,"excluded_unit24_names":sorted(excluded),
   "all_ordered_operations_exact_modulo_proven_typed_value_renaming":True,"all_raw_operation_attributes_identical":True,"removed_boundary_parameters":boundary_parameters,
   "semantics_scope":"All original typed inputs: identical ordered dynamic operations, memory effects, call values and first traps through the complete block relation, including infinite executions. Static block labels, debug observation identities, and VM instrumentation step-count/step-limit outcomes are not preserved.",
   "native_qualification":None,"full_SOURCE_admission":False,"Core_gate_grant_issued":False}
  proof_raw=compact(proof);packed=zlib.compress(proof_raw,9);(out/"COMPLETE_SOURCE_RELATION.json.zlib").write_bytes(packed)
  proof_pin={"compressed":{"path":"COMPLETE_SOURCE_RELATION.json.zlib",**pin(packed)},"decoded":pin(proof_raw)}
  candidate_profile=copy.deepcopy(profile);candidate_profile.update(name=PROFILE_NAME,source_counts=new_counts)
  candidate_profile["files"]={n:pin(relative(candidate,n).read_bytes())for n in profile["files"]}
  candidate_profile["source_derivation"]={"schema":"heptatorch.finite-region-on-d26.complete113-source.v1",
   "parent_profile":pin(profile_raw),"parent_runtime":pin(runtime),"parent_source_derivation":profile["source_derivation"],
   "generator":pin(generator),"complete_source_relation":proof_pin,"complete_census":{"compressed":pin(census_packed),"decoded":pin(census_raw)},
   "actual_finite_controls":{"report":pin(fixture_raw),"proof":pin(fixture_proof)},
   "changed_functions":sorted(pairs),"changed_units":changed_units,"fused_static_blocks":blocks,
   "removed_static_operations":operations,"inlined_original_operation_counts":dict(opcounts),
   "complete_unit24_unchanged":True,"excluded_unit24_function_count":111,
   "all_original14_limits_unchanged":True,"all4539_ABI_and_full64_declarations_unchanged":True,
   "all_dynamic_calls_memory_and_potentially_trapping_operations_preserved_in_order":True,
   "only_finite_single_predecessor_regions_applied":True,"removed_boundary_parameters":boundary_parameters,"parent_native_qualification_inherited":False,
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
  report.update(status="PASS_COMPLETE4539_FINITE_REGION_FUSION_SOURCE_ONLY",candidate_package=str(candidate),
   parent_profile=pin(profile_raw),candidate_profile=pin(candidate_profile_raw),candidate_runtime=pin(new_runtime),
   complete_source_relation=proof_pin,whole_profile_inverse=pin((out/"COMPLETE_PROFILE_INVERSE.json").read_bytes()),
   changed_functions=len(pairs),changed_units=changed_units,all113_files=inventory,
   fused_static_blocks=blocks,removed_static_operations=operations,inlined_original_operation_counts=dict(opcounts),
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
  "fused_static_blocks","removed_static_operations","elapsed_seconds","process_CPU_seconds")}))
if __name__=="__main__":main()
