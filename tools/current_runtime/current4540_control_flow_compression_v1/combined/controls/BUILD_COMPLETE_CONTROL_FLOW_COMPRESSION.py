"""Construct exact502 successor from complete independent control-flow proofs.

No producer is imported. All56 stage relations are independently replayed,
all4540 body identities/ABIs and all64 original source gates are checked.
Both unit11 and unit24 remain complete byte-identical protected inputs.
"""
import argparse,collections,copy,hashlib,json,os,re,resource,stat,time,types,zlib
from pathlib import Path,PurePosixPath
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
S=ROOT/"source"
PARENT_PROFILE=(89872,"0601daf27e3c3fc8b126e4f7e11c022d2605eff3a2d711605b8965d55e2f7d03")
PARENT_RUNTIME=(15869326,"502e99cd1a3ae0675d701e2a5adf21e74aba6fd5ce69b6e5201c1307ed91da5b")
CENSUS=(420231,"8fe32347f37464f59c4495c79b7f866efff959abff838500f5b7e021df9a72f3")
CENSUS_DECODED=(3719446,"a633571b1a1f75ea4ed870aab6436c3c7a9c358c326edc6d19a9bf0df4dbcb10")
BASIS={
 "builder":("tools/current_runtime/build.py",18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
 "vm":(str(ROOT/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py"),7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "identical_branch":(str(S/"identical-branch-edges-v1/controls/CHECK_IDENTICAL_BRANCH_EDGES.py"),4871,"34cefe997ac7e83013d0da4852aec1a57906f5bd604d89dea8a300469da9f635"),
 "finite_region":(str(S/"single-predecessor-regions-v1/controls/CHECK_FINITE_REGIONS.py"),9096,"56073319d349d23e12118ed353883319f937630a5c4983f87f55c4f73c87b274"),
 "empty_forwarder":(str(S/"finite-empty-forwarders-v1/controls/CHECK_FINITE_EMPTY_FORWARDERS.py"),7557,"c0c5aeaa0522649f9381e80fd9a8223fba7cfaff163364fedde941dbd1bd9653")}
FIXTURES=[
 {"root":"identical-branch-edges-v1","process":"fixtures-v1-process","report":[614,"42cf11ee5d443437d59fbe9d44dc271dc6f105e0338b8239fa10e2ae33821417"],
  "proof":[106548,"c46c6b60a15bfc7843791b5eee437e02c768860ca0a12287a2aec30645712128"],
  "terminal":[904,"331deb6c0da8c4b057330c86da613ef09acf59122f3c77bcd7179f9b07f749ca"],
  "status":"PASS_9_POSITIVES_28_REFUSALS_66_ORIGINAL_VM_COMPARISONS","positives":9,"refusals":28,"VM":66},
 {"root":"single-predecessor-regions-v1","process":"fixtures-process-v1","report":[607,"2c09dc7a49195f867c96623bcd42e67389c6dc3478c6309d0509bdeaca865eb1"],
  "proof":[66247,"4afdab786bcbb1c33624e80de918031c2411a67a72dfa4403ee1e90a8b30e454"],
  "terminal":[869,"8d75f026491c9844d1b92db4a0ed3c00d81e59dbe01c0bb5d2449f793f916d66"],
  "status":"PASS_8_REGIONS_27_SEMANTIC_REFUSALS_40_ORIGINAL_VM_COMPARISONS","positives":8,"refusals":27,"VM":40},
 {"root":"finite-empty-forwarders-v1","process":"fixtures-v1-process","report":[609,"2cfc53166467d0d524b75a1c8c7b8f3a3cb4253161f28ec9df317607bf5f7aa0"],
  "proof":[75723,"9bec888aa9d9bb9f9595c36e4d5ea22cf81ba5875fd0815e4edcc3840ee2c9e8"],
  "terminal":[870,"a48165c8fd003d4f4023339817f7d5926a865a9bac99eb0ffbae8f61c9aa2033"],
  "status":"PASS_7_POSITIVES_28_REFUSALS_59_ORIGINAL_VM_COMPARISONS","positives":7,"refusals":28,"VM":59}]
PROFILE_NAME="current4540-control-flow-compression-on502-v1"
FIXED_FUNCTIONS=set(["adam_scalar65_66_67_shared_ua_entry_v1","complex_ad_accumulate_r46_v1","complex_ad_backward_r46_v1","complex_same_dtype_view_state_v1","dtype_original_gradient_audit","f64norm_backward_group_r46_v1","f64partial_saved_failure_source_r46_v1","gradient_binding","gradient_reference_release","gradient_reference_retain","graph_node_release","int64mm_v1_point","leaflayout2849_nonoverlap","leaflayout2849_reduced_nonoverlap","native_softmax_backward_add_f32","normalization_cast_backward_r46_v1","normalization_cast_capture_r46_v1","normalization_cast_copy_into_r46_v1","normalization_cast_direct_r46_v1","normalization_cast_forward_r46_v1","powcompat_invc","powcompat_logc","powcompat_logtail","rank_transition_scatter_body_cast_r46_v1","rankn_lookup","rankn_make_descriptor","rankn_transpose_copy_lookup","so_audit","stridedchain2414_previous_descriptor_valid","stridedchain2414_previous_graph_node_release","tad218_add_output","tad218_backward","tad218_chain_current","tad218_create_add","tad218_edge_vjp","tad218_merge","tosgd_try_dispose_plan","typed_vjp215_reduced_nonoverlap","u1524_rankn_leaf_lookup","u1542_rankn_adview_lookup","u1555_rankn_lookup","u1555_rankn_typed_view_vjp_lookup","u1555_rankn_typed_view_vjp_nonoverlap","view_previous_typed_command"])
FIXED_UNITS=set(["alpha_f64_partition_r39_v1","complex_ad_high_r46_v1","complex_sum_r46_v1","f64_normalization_kernel_r46_v1","normalization_cast_forward_r46_v1","normalization_cast_high_r46_v1","scan3920v1_01","scan3920v1_03","scan3920v1_04","scan3920v1_07","scan3920v1_08","scan3920v1_09","scan3920v1_14","scan3920v1_15","scan3920v1_20","scan3920v1_21","scan3920v1_23","scan3920v1_25","scan3920v1_26","scan3920v1_27","scan3920v1_28"])
FIXED_COUNTS={"blocks_fused":33,"empty_forwarders_removed":36,"functions":44,"identical_branches_collapsed":33,"ordinary_operations_removed":0,"proved_stages":56,"region_boundary_parameters_removed":44}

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
 ap=argparse.ArgumentParser();ap.add_argument("--package",type=Path,required=True)
 ap.add_argument("--census",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);x=ap.parse_args()
 source=x.package.resolve(strict=True);out=x.output.resolve();out.mkdir(parents=True,exist_ok=False)
 start=time.monotonic();cpu=time.process_time();inputs={}
 report={"schema":"heptatorch.complete4540.control-flow-source-component.v1","status":"CHECKING",
  "native_toolchain_executed":False,"native_runtime_executed":False,"Torch_executed":False,
  "full_SOURCE_admission":False,"Core_gate_grant_issued":False,"native_qualification":None,
  "aggregate_cgroup_qualification":False,"parent_native_qualification_inherited":False,
  "parent_package":str(source),"output":str(out)}
 def read(path,expected=None):
  path=Path(path);need(not any(p.is_symlink()for p in(path,*path.parents)),"non-symlink path")
  with path.open("rb")as f:
   before=nine(os.fstat(f.fileno()));need(stat.S_ISREG(before["st_mode"]),"regular input")
   raw=f.read();after=nine(os.fstat(f.fileno()))
  need(before==after==nine(path.stat())and len(raw)==before["st_size"],"same whole physical input")
  if expected is not None:need(same(raw,expected),"fixed whole input "+str(path))
  row={"pin":pin(raw),"nine_fields":before};key=str(path)
  if key in inputs:need(inputs[key]==row,"same input content and entity on every read")
  else:inputs[key]=row
  return raw
 def load(name,path):
  raw=read(path,BASIS[name][1:]);m=types.ModuleType("fixed_"+name);m.__file__=str(path)
  exec(compile(raw,str(path),"exec"),m.__dict__);return m
 try:
  generator=read(Path(__file__).resolve());profile_raw=read(source/"PROFILE.json",PARENT_PROFILE);profile=json.loads(profile_raw)
  need(profile["source_origin_index"]is None and profile["expected_native_sha256"]is None and profile["runtime_qualified"]is False and
       profile["full_pytorch_rewrite_complete"]is False,"source-only parent metadata")
  expected_counts={"functions":4540,"blocks":44565,"instructions":210290,"units_planned":64}
  need(profile["source_counts"]==expected_counts,"complete parent population")
  names=set(profile["files"])|{"PROFILE.json",profile["builder"]["path"],profile["stack_inspector"]["path"]}
  need(len(names)==113 and {str(p.relative_to(source))for p in source.rglob("*")if p.is_file()}==names,"complete113 parent")
  originals={}
  for name in sorted(names):
   want=(profile["files"][name]["bytes"],profile["files"][name]["sha256"])if name in profile["files"]else None
   originals[name]=read(relative(source,name),want)
  for role in("builder","stack_inspector"):
   e=profile[role];need(same(originals[e["path"]],(e["bytes"],e["sha256"])),"complete fixed tool role")
  B=load("builder",source/profile["builder"]["path"]);V=load("vm",Path(BASIS["vm"][0]))
  checkers={kind:load(kind,Path(BASIS[kind][0]))for kind in("identical_branch","finite_region","empty_forwarder")}
  need(B.LIMITS==profile["original14_limits"]and len(B.LIMITS)==14,"all original14 limits")
  cp=read(x.census,CENSUS);d=zlib.decompressobj();cr=d.decompress(cp,CENSUS_DECODED[0]+1)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and same(cr,CENSUS_DECODED),"whole census EOF")
  census=json.loads(cr)
  need(census["parent_profile"]==pin(profile_raw)and census["parent_runtime"]=={"bytes":PARENT_RUNTIME[0],"sha256":PARENT_RUNTIME[1]}and
       census["all14_limits"]==B.LIMITS and census["candidate_package_admitted"]is False,"exact census binding")
  fixture_evidence=[]
  for spec in FIXTURES:
   root=S/spec["root"];rp=read(root/"fixtures-v1/REPORT.json",spec["report"]);r=json.loads(rp)
   fp=read(root/"fixtures-v1/COMPLETE_CONTROLS_PROOF.json",spec["proof"])
   terminal_raw=read(root/spec["process"]/"TERMINAL.json",spec["terminal"]);terminal=json.loads(terminal_raw)
   request_raw=read(root/spec["process"]/"REQUEST.json");request=json.loads(request_raw)
   stdout=read(root/spec["process"]/"stdout");stderr=read(root/spec["process"]/"stderr")
   need(r["status"]==spec["status"]and r["proof"]==pin(fp)and r["positives"]==spec["positives"]and
        r["semantic_refusals"]==spec["refusals"]and r["VM_comparisons"]==spec["VM"],"fixed actual complete controls")
   need(all(r[k]is False for k in("native_executed","SOURCE_executed","Torch_executed","full_SOURCE_admission","aggregate_cgroup_qualification"))and
        r["all_fixed_inputs_rechecked"]is True and r["RLIMIT_CPU"]==[10,10]and r["RLIMIT_AS"]==[268435456,268435456]and r["nice"]==19,
        "original controls budgets and scope")
   need(terminal["status"]=="PASS"and terminal["exit_code"]==0 and all(terminal[k]is True for k in
        ("spawned","wait_returned","stdout_EOF","stderr_EOF","actual_resources_pass"))and terminal["timed_out"]is False and
        terminal["total_child_CPU_seconds"]<=10 and terminal["elapsed_seconds"]<=15 and terminal["request"]==pin(request_raw)and
        terminal["stdout"]==pin(stdout)and terminal["stderr"]==pin(stderr)and not stderr and compact(json.loads(stdout))==compact(r),
        "actual full terminal and stream join")
   need(request["cpu_seconds"]==10 and request["wall_seconds"]==15 and request["RLIMIT_AS_bytes"]==268435456 and request["nice"]==19,
        "original controls requested limits")
   fixture_evidence.append({"specification":spec,"report":pin(rp),"proof":pin(fp),"terminal":pin(terminal_raw),
    "request":pin(request_raw),"stdout":pin(stdout),"stderr":pin(stderr)})
  manifest_relative=profile["source_manifest"];manifest=json.loads(originals[manifest_relative]);mp=relative(source,manifest_relative)
  def bind(path,sha=None):
   b=read(path)
   if sha is not None:need(pin(b)["sha256"]==sha,"complete physical source pin")
   return b
  runtime,old_units,old_summary=B.check_sources(manifest,mp.parent,bind)
  need(same(runtime,PARENT_RUNTIME)and compact(old_summary)==compact(census["original64_source_gate"]),"same all64 parent")
  defs={};owners={};excluded={}
  for e,b,p in old_units:
   if e["name"]in B.SUPPORT:continue
   for n,raw in p["definitions"].items():
    need(n not in defs,"unique original body");defs[n]=raw;owners[n]=e["name"]
    if e["name"]in("scan3920v1_11","scan3920v1_24"):excluded.setdefault(e["name"],[]).append(n)
  excluded={k:sorted(v)for k,v in excluded.items()};excluded_names={n for ns in excluded.values()for n in ns}
  need(len(defs)==4540 and excluded==census["complete_excluded_units"]and
       {k:len(v)for k,v in excluded.items()}=={"scan3920v1_11":129,"scan3920v1_24":111},"whole protected units")
  rows=census["all4540_bodies"];need(len(rows)==4540 and len({r["name"]for r in rows})==4540,"full census population")
  old_rows={r["name"]:r for r in rows};need(set(old_rows)==set(defs),"every complete body")
  changes=census["changed_bodies"];need(set(changes)==FIXED_FUNCTIONS and not set(changes)&excluded_names,"exact44 eligible bodies")
  def measure(raw):
   f=V.parse(raw.decode());return len(f["blocks"])+sum(b["code"][-1][0]=="branch"for b in f["blocks"].values())
  counts=collections.Counter();pairs={};functions={};all_functions=[]
  for name,before in defs.items():
   row=old_rows[name];need(row["before"]==pin(before)and row["unit"]==owners[name]and
    row["protected_unit_excluded"]is(name in excluded_names),"complete before census binding")
   current=before
   if name in changes:
    change=changes[name];need(change["before_text"].encode()==before and change["unit"]==owners[name],"full changed input")
    need(change["initial_measure"]==measure(before)and 0<len(change["stages"])<=measure(before),"finite complete stage population")
    stages=[]
    for step in change["stages"]:
     kind=step["kind"];need(kind in checkers and step["before_text"].encode()==current,"ordered exact stage role")
     after=step["after_text"].encode();q=checkers[kind].verify(current,after,step["certificate"],[pin(current),pin(after)],V)
     need(compact(q)==compact(step["independent_proof"]),"independent complete stage replay")
     need(step["before_measure"]==measure(current)and step["after_measure"]==measure(after)<measure(current)and
          current.count(b" = ")==after.count(b" = "),"strict finite measure and no ordinary operation deletion")
     if kind=="identical_branch":counts["identical_branches_collapsed"]+=len(q["rewritten_blocks"])
     elif kind=="finite_region":
      counts["blocks_fused"]+=len(q["removed_blocks"]);counts["region_boundary_parameters_removed"]+=q["removed_boundary_parameters"]
     else:counts["empty_forwarders_removed"]+=len(q["removed_blocks"])
     stages.append({**step,"independent_proof":q});counts["proved_stages"]+=1;current=after
    need(current==change["after_text"].encode()and measure(current)==change["final_measure"],"complete final stage")
    pairs[name]=(before,current);functions[name]={**change,"stages":stages};counts["functions"]+=1
    counts["ordinary_operations_removed"]+=before.count(b" = ")-current.count(b" = ")
   need(row["after"]==pin(current)and row["changed"]is(before!=current),"complete final census body")
   need(before.split(b"\n",1)[0]==current.split(b"\n",1)[0]and(name not in excluded_names or current==before),"all4540 headers and protected bodies")
   all_functions.append({"name":name,"unit":owners[name],"before":pin(before),"after":pin(current),"protected_unit_excluded":name in excluded_names,
    "complete_header_unchanged":True})
  need(dict(counts)==FIXED_COUNTS and {owners[n]for n in pairs}==FIXED_UNITS,"exact56 stages /44 bodies /21 units")
  nr,positions=rewrite_complete_source(runtime,pairs,B);inverse,_=rewrite_complete_source(nr,{n:(a,b)for n,(b,a)in pairs.items()},B)
  need(inverse==runtime,"whole runtime reverse")
  removed=counts["blocks_fused"]+counts["empty_forwarders_removed"]
  new_counts={**expected_counts,"blocks":expected_counts["blocks"]-removed}
  need(runtime.count(b"\nblock ")-nr.count(b"\nblock ")==69 and runtime.count(b" = ")==nr.count(b" = "),"whole block and ordinary instruction totals")
  nm=copy.deepcopy(manifest);nm["name"]=PROFILE_NAME;nm["runtime"].update(sha256=pin(nr)["sha256"],blocks=new_counts["blocks"],instructions=new_counts["instructions"])
  candidate=out/"package";candidate.mkdir()
  for name,raw in originals.items():
   p=relative(candidate,name);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
  prefix=PurePosixPath(manifest_relative).parent;rr=str(prefix/PurePosixPath(manifest["runtime"]["path"]));relative(candidate,rr).write_bytes(nr)
  unit_rows=[];changed_units=[]
  for i,(e,b,p)in enumerate(old_units):
   local={n:pairs[n]for n in p["definitions"]if n in pairs and e["name"]not in B.SUPPORT}
   after,up=rewrite_complete_source(b,local,B);inverse,_=rewrite_complete_source(after,{n:(v,u)for n,(u,v)in local.items()},B)
   need(inverse==b,"whole unit reverse")
   if local:changed_units.append(e["name"])
   protected=e["name"]in("scan3920v1_11","scan3920v1_24")or e["name"]in B.SUPPORT
   need(not protected or after==b,"every complete protected/support unit unchanged")
   path=str(prefix/PurePosixPath(e["path"]));relative(candidate,path).write_bytes(after)
   need("expected_object_sha256"not in nm["units"][i],"no inherited native identity")
   nm["units"][i]["sha256"]=pin(after)["sha256"]
   unit_rows.append({"name":e["name"],"path":path,"before":pin(b),"after":pin(after),"changed_functions":sorted(local),
    "positions":up,"complete_inverse_exact":True,"protected_unit":protected})
  need(set(changed_units)==FIXED_UNITS and len(changed_units)==21,"whole21 changed units")
  nmr=encoded(nm);relative(candidate,manifest_relative).write_bytes(nmr)
  def candidate_bind(p,sha=None):
   b=p.read_bytes()
   if sha is not None:need(pin(b)["sha256"]==sha,"candidate whole source pin")
   return b
  checked,new_units,new_summary=B.check_sources(nm,relative(candidate,manifest_relative).parent,candidate_bind)
  need(checked==nr and {k:new_summary[k]for k in new_counts}==new_counts,"original all64 exact new population")
  for (oe,ob,op),(ne,nb,np)in zip(old_units,new_units):
   need(oe["name"]==ne["name"]and all(op[k]==np[k]for k in("signatures","imports","exports","calls")),"all64 complete ABI/import/export/callee sets")
  proof={"schema":"heptatorch.complete4540.control-flow-on502.inverse.v1","parent_profile":pin(profile_raw),"parent_runtime":pin(runtime),
   "candidate_runtime":pin(nr),"generator":pin(generator),"fixed_independent_controls":BASIS,
   "complete_census":{"compressed":pin(cp),"decoded":pin(cr)},"actual_controls":fixture_evidence,
   "all4540_function_body_rows":all_functions,"changed_functions":functions,"all64_unit_rows":unit_rows,"runtime_positions":positions,
   "manifest":{"before_text":originals[manifest_relative].decode(),"after_text":nmr.decode(),"before":pin(originals[manifest_relative]),"after":pin(nmr)},
   "all_complete_runtime_and_unit_byte_inverses":True,"all_ABI_imports_exports_callee_sets_unchanged":True,"original14_limits":B.LIMITS,
   "old_original_builder_summary":old_summary,"new_original_builder_summary":new_summary,"counts":dict(counts),
   "complete_protected_units_unchanged":True,"complete_excluded_units":excluded,
   "semantics_scope":"All4540 function ABIs and all ordinary operations remain. Fifty-six complete independently checked relations establish identical branches, finite single-predecessor regions and finite operation-free forwarders. Calls, memory effects, first traps, typed returns and infinite executions are preserved; static source/debug and VM step-count instrumentation are excluded.",
   "native_qualification":None,"full_SOURCE_admission":False,"Core_gate_grant_issued":False}
  proof_raw=compact(proof);packed=zlib.compress(proof_raw,9);(out/"COMPLETE_SOURCE_RELATION.json.zlib").write_bytes(packed)
  pp={"compressed":{"path":"COMPLETE_SOURCE_RELATION.json.zlib",**pin(packed)},"decoded":pin(proof_raw)}
  profile2=copy.deepcopy(profile);profile2.update(name=PROFILE_NAME,source_counts=new_counts)
  profile2["files"]={n:pin(relative(candidate,n).read_bytes())for n in profile["files"]}
  profile2["source_derivation"]={"schema":"heptatorch.control-flow-on502.complete113-source.v1","parent_profile":pin(profile_raw),
   "parent_runtime":pin(runtime),"parent_source_derivation":profile["source_derivation"],"generator":pin(generator),
   "complete_source_relation":pp,"complete_census":{"compressed":pin(cp),"decoded":pin(cr)},"actual_controls":fixture_evidence,
   "changed_functions":sorted(pairs),"changed_units":changed_units,"counts":dict(counts),"removed_blocks":removed,
   "all4540_ABI_and_full64_declarations_unchanged":True,"complete_protected_units_unchanged":True,
   "excluded_functions_by_unit":{k:len(v)for k,v in excluded.items()},"all_original14_limits_unchanged":True,
   "all_dynamic_calls_memory_and_potentially_trapping_operations_preserved_in_order":True,
   "parent_native_qualification_inherited":False,"native_qualification":None,"full_SOURCE_admission":False,"Core_gate_grant_issued":False}
  pr2=encoded(profile2);(candidate/"PROFILE.json").write_bytes(pr2)
  allowed={"name","source_counts","files","source_derivation"}
  need(compact({k:v for k,v in profile.items()if k not in allowed})==compact({k:v for k,v in profile2.items()if k not in allowed}),
       "every other profile field type-sensitively equal")
  pi={"schema":"heptatorch.complete-profile-field-inverse.v1","allowed_changed_top_level_fields":sorted(allowed),
   "before_text":profile_raw.decode(),"after_text":pr2.decode(),"before":pin(profile_raw),"after":pin(pr2),"all_other_top_level_values_exactly_equal":True}
  pir=encoded(pi);(out/"COMPLETE_PROFILE_INVERSE.json").write_bytes(pir)
  changed_files={r["path"]for r in unit_rows if r["before"]!=r["after"]}|{rr,manifest_relative,"PROFILE.json"}
  inventory=[]
  for name in sorted(names):
   old=originals[name];new=relative(candidate,name).read_bytes();need(name in changed_files or old==new,"only specified complete files changed")
   inventory.append({"path":name,"before":pin(old),"after":pin(new),"changed":old!=new})
  need(len(inventory)==113 and {str(p.relative_to(candidate))for p in candidate.rglob("*")if p.is_file()}==names,"complete113 candidate")
  for name,p in profile2["files"].items():need(pin(relative(candidate,name).read_bytes())==p,"all profile output identities")
  for path,row in list(inputs.items()):need(pin(read(Path(path)))==row["pin"],"all input byte/entity rechecks")
  report.update(status="PASS_COMPLETE4540_CONTROL_FLOW_COMPRESSION_SOURCE_ONLY",candidate_package=str(candidate),parent_profile=pin(profile_raw),
   candidate_profile=pin(pr2),candidate_runtime=pin(nr),complete_source_relation=pp,whole_profile_inverse=pin(pir),
   counts=dict(counts),changed_units=changed_units,all113_files=inventory,complete_protected_units_unchanged=True,
   excluded_functions_by_unit={k:len(v)for k,v in excluded.items()},original14_limits=B.LIMITS,
   old_original_builder_summary=old_summary,new_original_builder_summary=new_summary,all_original_source_inputs_unchanged=True,inputs=inputs)
 except BaseException as e:report.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  report.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
   observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),
   observed_nice=os.getpriority(os.PRIO_PROCESS,0))
  (out/"REPORT.json").write_bytes(encoded(report))
 print(json.dumps({k:report[k]for k in("status","candidate_package","candidate_runtime","candidate_profile","counts","elapsed_seconds","process_CPU_seconds")}))
if __name__=="__main__":main()
