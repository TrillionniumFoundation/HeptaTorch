"""Verify the fixed capacity V3 layer and restore all leaf source/client bytes.
The four original transformations and independent verifiers are re-executed only
on source text. No compiler, linker, native tensor process, or Torch is started.
"""
import hashlib,json,pathlib,sys,types,zlib
RT="tools/current_runtime/source/runtime.hepta"
MF="tools/current_runtime/source/manifest.json"
BP="tools/current_runtime/build.py"
GROUPS={"source82":82,"client14":14,"canonical_client14":14}
COUNTS=("functions","blocks","instructions","external_calls","unit_count")
ORDER=("integer_pure_cse","unused_scalar_constants","integer_constant_return_sharing","unused_nonentry_scalar_parameters")
PINS={
 "index":{"bytes":37694,"sha256":"51ebf3923133a99beb026ce74218b25284c259bdfb54b13ce907c39019ea3a8d"},
 "parent_index":{"bytes":38317,"sha256":"a7b010ebc3507af3bf490c4d87c81f94ec44d28c7c1805897082e159a92f8b00"},
 "handoff":{"bytes":4847,"sha256":"87fb5389dedf2ce0d6a3e7d2034376ac7a7ee004910765e7b9c071691b7af4bd"},
 "report":{"bytes":91057,"sha256":"3a7ff56f0d5868b65e04e3ad61a623ada4a8b36860eb6d074bb421fa8eb1d9ec"},
 "control":{"bytes":20242,"sha256":"26d45ffeed9dae001f7e00f43a73f9dc89e88685dbca5b09ffe7c83ba27d4185"},
 "transform":{"bytes":10099,"sha256":"b80fe2e48a3d4fcc7113f8e316d50a4f7e9e7061a7099f63611b8c519a6b3c76"},
 "verifier":{"bytes":14127,"sha256":"71385e0db3b6409753a13fec7890b48a335551d6f09da55d62e99d2c51dcaf76"},
 "negatives":{"bytes":3015,"sha256":"5e31ca0f3886cd59b95ee190555c1aeec13fd6775dd94e035febf96889474350"},
 "receipt":{"bytes":3030,"sha256":"51ab62f26654ae7a0f66636973d0da2dbda8777b0a31a85fc76cd8ac10e69aa7"},
 "actual_report":{"bytes":2049,"sha256":"ab4ce93a53b6d8fdfb42e87915cdfbe69872a5c88263e0355a0210963af2879d"},
 "operator_verifier":{"bytes":13829,"sha256":"787315153573d443fa8c33508e214d1ff289c00e7d798fefdbded8644be27537"}
}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def unique(rows):
 out={}
 for k,v in rows:need(k not in out,"unique complete JSON key");out[k]=v
 return out
def parse(b):return json.loads(b,object_pairs_hook=unique)
def locked(read,e,p=None):
 b=read(e);need(pin(b)==ident(e),"complete pinned input "+e["path"])
 if p is not None:need(pin(b)==p,"fixed capacity input "+e["path"])
 return b
def module(read,e,p,name):
 b=locked(read,e,p);m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m
 exec(compile(b,m.__file__,"exec"),m.__dict__);return m
def unpack(read,row):
 need(set(row)=={"file","decoded","codec"}and row["codec"]=="zlib","one explicit zlib record")
 dc=zlib.decompressobj();raw=dc.decompress(locked(read,row["file"]))+dc.flush()
 need(dc.eof and not dc.unused_data and not dc.unconsumed_tail and pin(raw)==row["decoded"],"one complete decoded record identity")
 return parse(raw)
def gate(M,I,groups):
 need(set(groups)==set(GROUPS),"all complete source and client roles")
 for g,count in GROUPS.items():
  need(len(groups[g])==len(I[g])==count and groups[g].keys()==I[g].keys(),"complete "+g)
  need(all(pin(b)==ident(I[g][n])for n,b in groups[g].items()),"all physical/reconstructed complete bytes "+g)
 source=groups["source82"];by_path={e["path"]:source[n]for n,e in I["source82"].items()}
 need(len(by_path)==82,"unique source paths")
 def read_source(path,digest=None):
  key=str(pathlib.Path(path));need(key in by_path,"original source gate reads only complete82")
  raw=by_path[key]
  if digest is not None:need(hashlib.sha256(raw).hexdigest()==digest,"original manifest complete member identity")
  return raw
 manifest=parse(source[MF]);runtime,units,summary=M.check_sources(manifest,pathlib.Path(I["source82"][MF]["path"]).parent,read_source)
 need(runtime==source[RT]and len(units)==I["unit_count"]==64 and M.LIMITS==I["limits"]and len(M.LIMITS)==14,"original full64 and fourteen unchanged limits")
 parsed=M.parse_source(runtime)
 for k in("functions","blocks","instructions"):need(parsed[k]==I[k],"original aggregate "+k)
 calls=sum(1 for e,r,u in units for t in M.CALL.findall(r)if t.decode("ascii")in u["imports"])
 need(calls==I["external_calls"],"complete original external call count")
 return manifest,runtime,units,summary,parsed
def restore(read,q,current_index,current_groups,M):
 need(q["schema"]=="r47.post-generic.exact-capacity-layer.v1","explicit capacity layer")
 raw={n:locked(read,q[n],PINS[n])for n in("index","parent_index","handoff","report","control","receipt","actual_report")}
 I,P,H,R=(parse(raw[n])for n in("index","parent_index","handoff","report"))
 need(I==current_index and I["schema"]=="r47.leaf.capacity.static-source-index.v1","exact actual capacity endpoint")
 need(P["schema"]=="r47.current-generic.complex-leaf-version-source.v1","one explicit leaf parent")
 need(H["source_index"]==R["source_index"]==q["index"]and H["report"]==q["report"],"original source handoff/report/index")
 need(H["parent_index"]==R["parent_index"]==I["parent_index"]==q["parent_index"],"whole actual leaf parent index")
 need(H["frozen_parent_index"]==R["frozen_parent_index"]==I["frozen_parent_index"],"frozen portable parent record")
 need(locked(read,H["frozen_parent_index"],PINS["parent_index"])==raw["parent_index"],"full identical frozen leaf index")
 need(I["status"]==R["status"]==H["status"]=="PASS_EXACT_FOUR_RULE_SOURCE_ONLY","actual complete source-only gate")
 for k in("compiler_executed","linker_executed","native_executed","runtime_qualified"):need(R[k]is False,"source-only scope "+k)
 need(R["actual_native_image_bytes"]is None and H["actual_cold"]is None and H["actual_native"]is None and I["actual_cold"]is None and I["actual_native"]is None,"no inherited cold/native")
 need(P["limits"]==I["limits"]==H["limits"]==R["limits"]==M.LIMITS and len(M.LIMITS)==14,"all original limits")
 need(R["control"]==q["control"],"actual complete capacity controller")
 A=module(read,q["control"],PINS["control"],"_capacity_original_v3_apply")
 T=module(read,q["transform"],PINS["transform"],"_capacity_original_transform")
 V=module(read,q["verifier"],PINS["verifier"],"_capacity_original_independent_verifier")
 N=module(read,q["negatives"],PINS["negatives"],"_capacity_original_negative_controls")
 need(A.LIMITS==M.LIMITS and A.RULE_ORDER==ORDER,"original fixed rules and limits")
 for key,name in(("transform","TRANSFORM.py"),("verifier","INDEPENDENT_VERIFIER.py"),("negatives","NEGATIVE_CONTROLS.py")):
  need(ident(q[key])==R["control_dependencies"][name]==A.INPUTS[name],"fixed complete transformation/verifier/negative module")
 for k in("full_source_inverse","complete_functions","complete_ast_abi_proof","four_rule_proofs"):need(H[k]==R[k],"original complete proof pointer "+k)
 X=unpack(read,H["full_source_inverse"])
 need(X["schema"]=="r47.leaf.capacity.complete82.client28.inverse.v1"and X["parent_index"]==q["parent_index"]and X["frozen_parent_index"]==I["frozen_parent_index"],"complete inverse schema/parents")
 need(set(X["roles"])==set(GROUPS),"complete inverse three roles")
 restored={}
 for g,count in GROUPS.items():
  need(len(current_groups[g])==len(I[g])==len(P[g])==len(X["roles"][g])==count and current_groups[g].keys()==I[g].keys()==P[g].keys()==X["roles"][g].keys(),"complete exact inverse membership "+g)
  restored[g]={}
  for name,row in X["roles"][g].items():
   need(set(row)=={"before","after","whole_before_utf8","whole_after_utf8"}and row["before"]==P[g][name]and row["after"]==I[g][name],"full original before/after member")
   before,after=row["whole_before_utf8"].encode(),row["whole_after_utf8"].encode()
   need(pin(before)==ident(row["before"])and pin(after)==ident(row["after"])and after==current_groups[g][name],"complete before/after member bytes")
   if g!="source82":need(before==after,"all28 clients unchanged")
   restored[g][name]=before
 old_manifest,runtime,old_units,old_summary,old_parsed=gate(M,P,restored)
 new_manifest,new_runtime,new_units,new_summary,new_parsed=gate(M,I,current_groups)
 need(pin(restored["source82"][BP])==pin(current_groups["source82"][BP])=={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"},"unchanged complete original builder")
 need(old_parsed["signatures"]==new_parsed["signatures"]and old_parsed["calls"]==new_parsed["calls"],"original aggregate ABI and call-target sets")
 bodies=A.definitions(runtime);need(bodies==old_parsed["definitions"]and len(bodies)==4453,"all original complete functions")
 owners={}
 for entry,unitraw,unit in old_units:
  if entry["name"]in M.SUPPORT:continue
  for name,body in unit["definitions"].items():
   need(name not in owners and bodies[name]==body,"unique full function owner")
   owners[name]=A.manifest_member(entry["path"])
 need(set(owners)==set(bodies),"all4453 function owners")
 totals={rule:dict(functions=0,removed_instructions=0,removed_blocks=0,removed_parameters=0,removed_incoming_arguments=0)for rule in ORDER}
 rule_rows={rule:[]for rule in ORDER};changes={};function_inverse=[];complete_ast=[]
 for name,body in bodies.items():
  text=body.decode("ascii");after,stages=T.forward(text);facts=V.verify(text,after,stages);after_raw=after.encode("ascii")
  need(tuple(row["rule"]for row in stages)==ORDER and new_parsed["definitions"][name]==after_raw,"complete actual four-rule function endpoint")
  complete_ast.append(dict(function=name,owner=owners[name],before=pin(body),after=pin(after_raw),four_independent_checks=True))
  for row in stages:
   if row["whole_before"]==row["whole_after"]:continue
   rule=row["rule"];fact=facts[rule];rule_rows[rule].append(dict(function=name,owner=owners[name],**row,independent_proof=fact));total=totals[rule];total["functions"]+=1
   for key in("removed_instructions","removed_blocks","removed_parameters","removed_incoming_arguments"):total[key]+=fact.get(key,0)
  if body!=after_raw:
   changes[name]=after_raw;function_inverse.append(dict(function=name,owner=owners[name],whole_before=text,whole_after=after,before=pin(body),after=pin(after_raw)))
 need(len(changes)==R["changed_functions"]==1190 and totals==R["totals"],"all1190 whole changes and exact four totals")
 for rule in ORDER:
  recorded=unpack(read,H["four_rule_proofs"][rule])
  need(recorded==dict(schema="r47.capacity.independent.rule-proof.v1",rule=rule,rule_order=list(ORDER),rows=rule_rows[rule],totals=totals[rule]),"complete independent proof "+rule)
 function_record=unpack(read,H["complete_functions"])
 need(function_record==dict(schema="r47.capacity.full-function-inverse.v1",functions=function_inverse),"all complete1190 full function forward/reverse")
 reproduced=dict(restored["source82"]);reproduced[RT]=A.replace_bodies(runtime,changes)
 for entry,unitraw,unit in old_units:
  key=A.manifest_member(entry["path"])
  if entry["name"]in M.SUPPORT:need(reproduced[key]==unitraw,"support full bytes unchanged")
  else:reproduced[key]=A.replace_bodies(unitraw,changes)
 manifest=parse(restored["source82"][MF]);manifest["name"]="r47-leaf-exact-four-rule-capacity-v1";manifest.pop("expected_native_sha256",None)
 for key in("functions","blocks","instructions"):manifest["runtime"][key]=new_parsed[key]
 manifest["runtime"]["sha256"]=pin(reproduced[RT])["sha256"];changed_owners=[]
 for entry in manifest["units"]:
  member=A.manifest_member(entry["path"])
  if restored["source82"][member]!=reproduced[member]:
   changed_owners.append(member);entry["sha256"]=pin(reproduced[member])["sha256"];entry.pop("expected_object_sha256",None)
 reproduced[MF]=A.encode(manifest)
 need(reproduced==current_groups["source82"]and changed_owners==R["changed_owners"]and len(changed_owners)==59,"all82 complete forward bytes and exactly59 owners")
 need(new_summary["module_dependencies"]==old_summary["module_dependencies"]and new_summary["global_exports"]==old_summary["global_exports"],"unchanged full original DAG and global exports")
 need([e["name"]for e,r,u in old_units]==[e["name"]for e,r,u in new_units],"all64 original ordered units")
 module_comparisons=[]
 for (e0,r0,u0),(e1,r1,u1)in zip(old_units,new_units):
  need(A.frozen_abi(u0)==A.frozen_abi(u1),"whole64 ABI/import/export/call contract")
  cb=[x.decode("ascii")for x in M.CALL.findall(r0)];ca=[x.decode("ascii")for x in M.CALL.findall(r1)]
  need(cb==ca,"whole ordered per-unit call targets")
  module_comparisons.append(dict(unit=e0["name"],source_member=A.manifest_member(e0["path"]),source_before=pin(r0),source_after=pin(r1),signatures_before=A.serialized_abi(u0["signatures"]),signatures_after=A.serialized_abi(u1["signatures"]),imports_before=A.serialized_abi(u0["imports"]),imports_after=A.serialized_abi(u1["imports"]),exports_before=u0["exports"],exports_after=u1["exports"],ordered_call_targets_before=cb,ordered_call_targets_after=ca,external_calls_before=sum(n in u0["imports"]for n in cb),external_calls_after=sum(n in u1["imports"]for n in ca)))
 negative=N.run(V);need(negative==R["negative_controls"]and negative["count"]==8,"all eight original rejection controls")
 complete_proof=dict(schema="r47.capacity.complete-ast-abi-proof.v1",functions=complete_ast,totals=totals,negative_controls=negative,module_comparisons=module_comparisons,before=old_summary,after=new_summary,function_ownership_unchanged=True,all_import_export_ABIs_unchanged=True,all_call_targets_and_ordered_effects_preserved=True,branch_conditions_and_argument_values_preserved=True,four_rules=H["four_rule_proofs"])
 need(parse(locked(read,H["complete_ast_abi_proof"]))==complete_proof,"complete AST/ABI proof, with reversible typed ASCII ABI encoding")
 need(P["functions"]==I["functions"]==4453 and P["blocks"]-I["blocks"]==965 and P["instructions"]-I["instructions"]==4117 and P["external_calls"]==I["external_calls"]==25222,"exact aggregate reduction without ABI/effect changes")
 need(M.CALL.findall(new_runtime)==M.CALL.findall(runtime)and len(M.CALL.findall(new_runtime))==R["total_aggregate_call_instructions"]==52008,"all original ordered aggregate calls")
 expected=dict(schema="r47.leaf.capacity.static-source-index.v1",status="PASS_EXACT_FOUR_RULE_SOURCE_ONLY",parent_index=q["parent_index"],frozen_parent_index=H["frozen_parent_index"],**{g:I[g]for g in GROUPS},functions=new_parsed["functions"],blocks=new_parsed["blocks"],instructions=new_parsed["instructions"],external_calls=25222,unit_count=64,limits=M.LIMITS,actual_source="ORIGINAL_BUILDER_COMPLETE_64_SOURCE_GATE_PASSED",actual_cold=None,actual_native=None)
 need(expected==I and H["counts"]==R["counts"]=={k:I[k]for k in COUNTS},"whole current index exact transformation")
 OR=module(read,q["operator_verifier"],PINS["operator_verifier"],"_exact_capacity_source_operator")
 e=q["expected_source"];AR=parse(raw["actual_report"]);RR=parse(raw["receipt"])
 need(e["task_kind"]=="source"and e["controller"]==q["control"]and e["command"]==AR["stage"]["command"]and e["unit"]==AR["stage"]["unit"],"exact actual capacity source command")
 need(e["cwd"]==str(pathlib.Path(q["control"]["path"]).parent)and e["timeout_seconds"]==180 and e["memory_max_bytes"]==2147483648 and e["env"]=={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}and e["stdin"]is None and e["exit_code"]==0,"original actual source resources/env")
 need(e["supervisor_environment_mode"]=="exact-recorded-capacity-source-v1","one explicit new recorded environment variant")
 actual=OR.verify(read,dict(receipt=q["receipt"],observer=q["observer"]),e)
 stdout=locked(read,RR["stdout"]);stderr=locked(read,RR["stderr"]);need(not stderr and len(stdout.splitlines())==1,"whole original capacity stdout/stderr")
 printed=parse(stdout);need(printed==dict(status=R["status"],handoff=q["handoff"],source_index=q["index"],counts=R["counts"],totals=R["totals"]),"whole actual capacity source stdout")
 need(AR["status"]=="PASS_ACTUAL_LEAF_FOUR_RULE_SOURCE_ONLY"and AR["actual_receipt"]==q["receipt"]and AR["candidate_handoff"]==q["handoff"]and AR["index"]==q["index"]and AR["report"]==q["report"]and AR["compiler_executed"]is False and AR["native_executed"]is False and AR["old_native_qualification_transferred"]is False,"complete actual source summary, no inherited native")
 return P,restored,dict(schema="r47.post-generic.capacity-layer-record-check.v1",status="PASS_COMPLETE_CAPACITY_LAYER_RECORDS_ONLY",source_index=q["index"],parent_index=q["parent_index"],complete82_forward_reverse=True,complete28_unchanged=True,complete_original64_and14=True,changed_functions=1190,changed_owners=59,counts_before={k:P[k]for k in COUNTS},counts_after={k:I[k]for k in COUNTS},four_rules=R["totals"],whole_source_inverse=H["full_source_inverse"],complete_function_inverse=H["complete_functions"],complete_ast_abi_proof=H["complete_ast_abi_proof"],all_eight_original_negative_controls=negative,actual_source_receipt=actual,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,old_native_qualification_transferred=False,actual_cold=None,actual_native=None)
