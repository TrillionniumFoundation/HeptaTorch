"""Read-only current source/cold binding. Actual operator records remain distinct from historical H records."""
import ast,hashlib,json,struct,sys,types,zlib
from pathlib import Path
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
BASE_INDEX={"bytes":39368,"sha256":"d047e02bc6ac52d20f2fb6a17aea3f2e6a9d5b6be7e98bedca4f1e68ac6886cc"}
HELPER={"bytes":28272,"sha256":"e8ef042f17ae92139f15cd23e8600059a695ef80932e281adeb6f2df4f102710"}
OPERATOR={"bytes":11863,"sha256":"16ae899dc52e4c579cdd8ac5dd42b9cb58e8fa6221b85cd9026b6622c1aaacd0"}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
COUNT_KEYS=("functions","blocks","instructions","external_calls","unit_count")
ROLES=("combined-source","unified-half-clients","bfloat16-fill","half-channels-last","half-complex","generic-fill")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def unique(pairs):
 out={}
 for k,v in pairs:need(k not in out,"duplicate record key "+k);out[k]=v
 return out
def parse(b):return json.loads(b,object_pairs_hook=unique)
def module(read,e,name,expected=None):
 b=read(e)
 if expected is not None:need(pin(b)==ident(expected),"complete fixed module "+name)
 ast.parse(b);m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m
 exec(compile(b,e["path"],"exec"),m.__dict__);return m
def read_groups(read,I,helper,root=None):
 result={}
 for group,directory,count in GROUPS:
  need(len(I[group])==count,"complete group population "+group)
  if root is not None:need(helper.members(root/directory)==set(I[group]),"complete physical membership "+group)
  rows={}
  for name,e in I[group].items():
   helper.relative(name);physical=e if root is None else dict(path=str(root/directory/name),**ident(e))
   rows[name]=read(physical)
   if group!="source82":ast.parse(rows[name],filename=group+"/"+name)
  result[group]=rows
 return result
def counts(I):
 if I.get("schema")=="r47.half-complex-draft-source-index.v2":
  c=I["counts"];need(all(k not in I or I[k]==c[k]for k in COUNT_KEYS),"conflicting nested count")
 else:c=I
 need(all(type(c[k])is int and c[k]>=0 for k in COUNT_KEYS),"complete integer counts")
 return {k:c[k]for k in COUNT_KEYS}
def source_records(read,q,SC,OR):
 rows=q["source_stages"]
 need([r["role"]for r in rows]==list(ROLES)==[r["name"]for r in SC["stages"]],"complete six current source stages")
 facts=[];reports=[]
 for row,fixed in zip(rows,SC["stages"]):
  expected=row["expected"];need(expected["task_kind"]=="source"and expected["exit_code"]==0,"actual successful source stage")
  need((expected["timeout_seconds"],expected["memory_max_bytes"])==(fixed["timeout_seconds"],fixed["memory_max_bytes"])==(180,2147483648),"original source stage resources")
  need(pin(read(expected["controller"]))==ident(fixed["controller"]),"whole frozen source controller "+row["role"])
  need(expected["env"]==fixed["env"]and expected["stdin"]is None,"exact recorded source environment/input")
  fact=OR.verify(read,row["authority"],expected);command=expected["command"]
  need(command.count("--output")==1,"one declared source output")
  output=Path(command[command.index("--output")+1])
  need(output.is_absolute()and row["report"]["path"]==str(output/fixed["report"]),"report in actual source output")
  report=parse(read(row["report"]));need(report["status"]==fixed["status"],"exact successful source report "+row["role"])
  facts.append(dict(role=row["role"],record=fact,report=row["report"]));reports.append(report)
 return facts,reports
def source(read,q):
 need(q["schema"]=="r47.cumulative-source-original64-binding.v1","explicit cumulative binding request")
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated exact Python entry")
 SC=parse(read(q["source_contract"]));need(SC["schema"]=="r47.current-cumulative-source-cold-contract.v1","fixed current source contract")
 need(SC["builder"]==BUILDER and SC["baseline_index"]==BASE_INDEX and SC["source_helper"]==HELPER,"exact original source foundations")
 OR=module(read,q["operator_records"],"_current_operator_records",OPERATOR)
 facts,reports=source_records(read,q,SC,OR)
 need(q["static_authority"]==q["source_stages"][-1]["authority"],"final actual generic source authority")
 H=parse(read(q["static_handoff"]));I=parse(read(q["source_index"]));R=parse(read(H["report"]))
 need(H["index"]==R["index"]==q["source_index"]and H["report"]==q["source_stages"][-1]["report"],"exact final source handoff/index/report")
 need(H["status"]==R["status"]==I["status"]=="PASS_ORIGINAL_SOURCE_CHECKS_ONLY"and reports[-1]==R,"actual successful generic source")
 need(I["schema"]=="r47.generic-tocopy-nograd-fill.source-index.v1"and I["actual_cold"]is None and I["actual_native"]is None,"source-only index scope")
 helper=module(read,q["source_helper"],"_current_cumulative_source_helper",HELPER)
 A=module(read,q["generic_apply"],"_current_generic_complete_inverse",SC["generic_apply"])
 spec_raw=read(q["generic_spec"]);need(pin(spec_raw)==ident(SC["generic_spec"]),"fixed complete generic spec");S=parse(spec_raw)
 need(S["schema"]=="r47.generic-tocopy-nograd-fill.exact-source-increment.v1"and S["original_limits"]==helper.LIMITS==SC["limits"]==q["limits"],"unchanged original14")
 need(ident(SC["generic_apply"])==ident(SC["stages"][-1]["controller"]),"same actual generic implementation")
 cmd=q["source_stages"][-1]["expected"]["command"];final_output=Path(cmd[cmd.index("--output")+1])
 need(q["static_handoff"]["path"]==str(final_output/"HANDOFF.json")and q["source_index"]["path"]==str(final_output/"STATIC_SOURCE_INDEX.json"),"actual final source paths")
 root=final_output/"candidate";groups=read_groups(read,I,helper,root)
 for group,directory,_ in GROUPS:
  for name,e in I[group].items():need(e["path"]==str(root/directory/name),"exact final index physical path")
 M=module(read,I["source82"][helper.BP],"_current_original18797_builder",BUILDER)
 need(M.LIMITS==helper.LIMITS==q["limits"]and len(M.LIMITS)==14,"original builder limits")
 current=helper.check(M,groups["source82"],root/"source82"/helper.PREFIX)
 measured={k:current[k]for k in COUNT_KEYS[:-1]};measured["unit_count"]=64
 need(current==R["source_gate"]and counts(I)==q["source_counts"]==SC["source_counts"]==measured,"actual final source counts/original64 gate")
 parent_index=parse(read(I["parent_index"]))
 need(I["parent_index"]==reports[-2]["candidate_index"]and parent_index["schema"]=="r47.half-complex-draft-source-index.v2","exact actual complex predecessor")
 parent=read_groups(read,parent_index,helper)
 need(parent_index["limits"]==M.LIMITS and counts(parent_index)["unit_count"]==64,"actual parent source limits")
 iv=parse(read(R["inverse_identity"]));packed=read(R["inverse"]);d=zlib.decompressobj();raw=d.decompress(packed)+d.flush()
 need(iv["compressed"]==R["inverse"]==H["inverse"]and d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==iv["decoded"],"complete original lossless inverse")
 X=parse(raw)
 need(X["schema"]=="r47.generic-fill.whole-source-and-clients-inverse.v1"and X["specification"]==S and X["parent_index"]==parent_index,"exact full original generic proof")
 need(X["all82_forward_inverse"]is True and X["all28_unchanged"]is True and X["variant"]==R["variant"],"original inverse scope")
 for group,_,count in GROUPS:
  need(A.whole(parent[group],groups[group],count)==X["groups"][group],"whole original group inverse "+group)
  if group!="source82":need(parent[group]==groups[group],"all28 unchanged by generic")
 forward=dict(parent["source82"])
 for op in X["operations"]:
  name,at=op["path"],op["offset"];old=op["removed_utf8"].encode();new=op["inserted_utf8"].encode()
  need(name in forward and type(at)is int and 0<=at<=len(forward[name])and forward[name][at:at+len(old)]==old,"exact recorded forward source span")
  forward[name]=forward[name][:at]+new+forward[name][at+len(old):]
 need(forward==groups["source82"],"complete operation forward")
 for op in reversed(X["operations"]):
  name,at=op["path"],op["offset"];old=op["removed_utf8"].encode();new=op["inserted_utf8"].encode()
  need(forward[name][at:at+len(new)]==new,"exact reverse source span")
  forward[name]=forward[name][:at]+old+forward[name][at+len(new):]
 need(forward==parent["source82"],"complete operation inverse")
 previous=helper.check(M,parent["source82"],Path(I["parent_index"]["path"]).parent/"assembly"/"source82"/helper.PREFIX)
 need(previous==X["original_source_gate"]and current==X["candidate_source_gate"],"original full before/after source gates")
 measured_parent={k:previous[k]for k in COUNT_KEYS[:-1]};measured_parent["unit_count"]=64
 need(counts(parent_index)==measured_parent,"complete original parent counts")
 D,O,U=helper.source_maps(M,parent["source82"]);ND,NO,NU=helper.source_maps(M,groups["source82"])
 need(X["old_owners"]==O and X["new_owners"]==NO,"full aggregate ownership")
 for name,row in S["required_complete_graph_dependencies"].items():
  need(O[name]==row["owner"]and any(pin(D["definitions"][name])==ident(v)for v in row["accepted_complete_bodies"]),"complete graph prerequisite "+name)
 for name,row in S["unchanged_numerical_dependencies"].items():
  need(O[name]==row["owner"]and pin(D["definitions"][name])==ident(row),"complete numeric/writer prerequisite "+name)
 for name,row in S["exact_rng_dependencies"].items():
  support=M.parse_source(parent["source82"][row["owner"]],unit=True)
  need(pin(support["definitions"][name])==ident(row),"exact original support converter "+name)
 F=S["functions"];selected=[r for r in F["native_f32_nograd_fill_admit_v1"]["variants"].values()if D["definitions"]["native_f32_nograd_fill_admit_v1"]==r["whole_before_utf8"].encode()]
 need(len(selected)==1,"one exact generic parent variant")
 rows={"native_f32_nograd_fill_admit_v1":selected[0],"f32_grad_fill_previous_tensor_v1":F["f32_grad_fill_previous_tensor_v1"],"complex_fill_v1":F["complex_fill_v1"]}
 need(D["signatures"]==ND["signatures"]and D["definitions"].keys()==ND["definitions"].keys(),"all original ABIs/definitions")
 need({n for n in D["definitions"]if D["definitions"][n]!=ND["definitions"][n]}==set(rows),"only original generic three function changes")
 for name,row in rows.items():
  b,a=(row[k].encode()for k in("whole_before_utf8","whole_after_utf8"))
  need(pin(b)==ident(row["before"])and pin(a)==ident(row["after"])and D["definitions"][name]==b and ND["definitions"][name]==a,"whole function preimage/postimage "+name)
  need(helper.edits(b,row["edits"],name)==a,"exact original function span inverse "+name)
 expected_owners=dict(O);expected_owners["complex_fill_v1"]=S["relocation"]["new_owner"]
 need(NO==expected_owners and R["relocation"]==S["relocation"],"only original explicit function ownership change")
 expected_changes=sorted({helper.RT,helper.MR,*S["changed_owner_paths"]})
 need(sorted(p for p in parent["source82"]if parent["source82"][p]!=groups["source82"][p])==R["changed_files"]==expected_changes,"only original five source changes")
 for k in("functions","blocks","instructions"):need(current[k]-previous[k]==S["expected_delta"][k],"original exact generic increment "+k)
 baseline_raw=read(q["baseline_index"]);need(pin(baseline_raw)==BASE_INDEX,"complete original recovered822e index")
 baseline_index=parse(baseline_raw);baseline_root=Path(q["baseline_assembly"])
 baseline=read_groups(read,baseline_index,helper,baseline_root)
 need(baseline["source82"][helper.BP]==groups["source82"][helper.BP],"same original baseline builder")
 base_gate=helper.check(M,baseline["source82"],baseline_root/"source82"/helper.PREFIX)
 measured_base={k:base_gate[k]for k in COUNT_KEYS[:-1]};measured_base["unit_count"]=64
 need(counts(baseline_index)==measured_base,"exact baseline counts")
 changed=sorted(Path(p).stem for p in baseline["source82"]if "/source/units/"in p and baseline["source82"][p]!=groups["source82"][p])
 need(changed==q["changed_source_owners"]==SC["changed_source_owners"],"complete fixed cumulative source owner changes")
 for key,digest in(("compiler",M.COMPILER),("linker",M.LINKER)):
  need(pin(read(q[key]))["sha256"]==digest,"exact original tool "+key)
 need(pin(groups["source82"][helper.BP])==q["builder"]==BUILDER,"complete original builder pin")
 fact=dict(status="PASS_RECORDED_CUMULATIVE_SOURCE_AND_ORIGINAL_SOURCE_GATE_ONLY",source_index=q["source_index"],
  counts=counts(I),changed_source_owners=changed,source_baseline=q["baseline_index"],all110_current_members_read=True,
  generic_all82_and28_forward_inverse=True,generic_operation_inverse=True,original14_limits=True,
  actual_local_source_stages=facts,actual_final_source=q["static_authority"],full_current_source_gate=current,
  all_previous_source_stages_reexecuted_by_binding=False,old_H_jobs_replayed=False,compiler_executed=False,native_executed=False)
 return dict(index=I,groups=groups,builder=M,handoff=H,fact=fact)
def verify(read,q):
 v=source(read,q);M,I=v["builder"],v["index"];source82=v["groups"]["source82"]
 OR=module(read,q["operator_records"],"_current_cold_operator_records",OPERATOR)
 need(q["cold_expected"]["task_kind"]=="cold"and q["cold_expected"]["timeout_seconds"]==600 and q["cold_expected"]["memory_max_bytes"]==4294967296 and q["cold_expected"]["exit_code"]==0,"original600s/4GiB actual cold")
 r=OR.verify(read,q["cold_authority"],q["cold_expected"])
 H=json.loads(read(q["cold_handoff"]));R=json.loads(read(q["cold_report"]));J=json.loads(read(H["original65"]))
 assert H["report"]==q["cold_report"]and H["native"]==R["native"]==q["native"]
 assert R["status"]==H["status"]=="PASS_CUMULATIVE_SOURCE_ORIGINAL64_COLD_BUILD_ONLY"
 assert R["source_index"]==q["source_index"]and R["original65"]==H["original65"]and len(R["children"])==65
 assert J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]and J["objects_reused"]is False
 assert len(J["processes"])==len(J["units"])+1==65 and J["units_planned"]==64 and J["limits"]==M.LIMITS
 assert J["complete_core_bodies_matched"]==I["functions"]==q["source_counts"]["functions"] and J["link_exit"]==0 and J["stack"]["maximum_path_bytes"]<=M.LIMITS["stack_path_bytes"]
 root=Path(H["original65"]["path"]).parent;objects=[]
 for row,p in zip(J["units"],J["processes"][:64]):
  n=row["name"];assert p["name"]==n and p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)
  b=source82["tools/current_runtime/source/units/"+n+".hepta"]
  assert pin(b)==dict(bytes=p["input_bytes"],sha256=p["input_sha256"])and row["source_sha256"]==pin(b)["sha256"]
  assert read(dict(path=str(root/(n+".hepta")),**pin(b)))==b
  ob=read(dict(path=str(root/(n+".o")),bytes=row["object_bytes"],sha256=row["object_sha256"]))
  assert pin(ob)==dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"])and len(ob)<=M.LIMITS["object_bytes"]
  assert ob[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<2H",ob,16)==(1,62)
  assert read(dict(path=str(root/(n+".stderr")),bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]))==b"";objects.append(ob)
 payload=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in objects)
 p=J["processes"][-1];assert p["name"]=="link"and p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)
 assert read(dict(path=str(root/"link.request.bin"),bytes=p["input_bytes"],sha256=p["input_sha256"]))==payload and len(payload)<=M.LIMITS["link_bytes"]
 nb=read(q["native"]);assert pin(nb)==dict(bytes=J["native_bytes"],sha256=J["native_sha256"])==dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"])
 assert len(nb)<=M.LIMITS["image_bytes"]and nb[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<2H",nb,16)==(2,62)
 assert read(dict(path=str(root/"link.stderr"),bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]))==b""
 for i,c in enumerate(R["children"]):
  tool=str(root/"toolchain"/("stack-module-compiler"if i<64 else"stack-linker-session"))
  assert c==dict(executable=tool,argv=[tool],cwd=str(root),env={"PATH":""})
 for n,e in J["inputs"].items():read(dict(path=n,**e))
 for e in R["watched_inputs"].values():read(e)
 return M,I,dict(status="PASS_RECORDED_CUMULATIVE_SOURCE_AND_ACTUAL65_ONLY",source=v["fact"],native=q["native"],source_index=q["source_index"],cold_authority=q["cold_authority"],actual_operator_cold=r,new_local_execution=True,new_CI_execution=False,original_ai395_jobs_recovered=False)
