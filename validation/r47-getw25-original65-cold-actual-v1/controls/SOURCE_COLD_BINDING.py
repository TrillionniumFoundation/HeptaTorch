"""Exact ef9b/getw25 component and structure binding; original65 machine measurement only."""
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
NEW_PARENT={"bytes":38888,"sha256":"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"}
NEW_INDEX={"bytes":37677,"sha256":"f774b5acfd11bdeacd0eb37eca6d37406defb42797ec3ed778b4d1d5faff0d1d"}
NEW_SPEC={"bytes":53831,"sha256":"847b429953d39f41c3c14251696fd768827787e574e7711bdcec1bc8efa37cdc"}
NEW_TRANSFORM={"bytes":5632,"sha256":"e9db23e70ad94d322df6e0ecc5bdfdfcc70f439db96582e22ca2c8ac964cbe23"}
NEW_CONTROLLERS={"component":{"bytes":25753,"sha256":"294789cb849f472d01f1cc860d3cdca69effaf32aa0167153545db91a9dc042d"},"structure":{"bytes":12888,"sha256":"d9065ab8b5a7d58f039f774487ca15fee0791c219ca4d87ee9a9f3eec934d096"}}
NEW_RUNNERS={"component":{"bytes":2961,"sha256":"39fc3c9565581dab9139476a5f66096855ca48230cad602c9bd1f4c43e04d4a7"},"structure":{"bytes":2980,"sha256":"2662f4616da7f33c8b15bc4c70b29174528acd0a99f6f2a71ee0a9344ebc8836"}}
NEW_COUNTS={"functions":4459,"blocks":44249,"instructions":210876,"external_calls":25193,"unit_count":64}
NEW_TOOLS={"compiler":{"bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"},"linker":{"bytes":450560,"sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}}
NEW_ENV={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}
NEW_RUNTIME="tools/current_runtime/source/runtime.hepta"
NEW_MANIFEST="tools/current_runtime/source/manifest.json"
NEW_BUILD="tools/current_runtime/build.py"
NEW_UNITS="tools/current_runtime/source/"
def component_plain(v):
 if isinstance(v,bytes):return v.decode("ascii")
 if isinstance(v,dict):return {k:component_plain(x)for k,x in sorted(v.items())}
 if isinstance(v,(set,frozenset)):return [component_plain(x)for x in sorted(v)]
 if isinstance(v,(tuple,list)):return [component_plain(x)for x in v]
 return v
def component_packed(read,e):
 need(e["codec"]=="zlib"and type(e["decoded"]["bytes"])is int and 0<e["decoded"]["bytes"]<200000000,"bounded complete zlib proof")
 packed=read(e["file"]);d=zlib.decompressobj();raw=d.decompress(packed,e["decoded"]["bytes"]+1)
 need(len(raw)<=e["decoded"]["bytes"]and d.eof and not d.unused_data and not d.unconsumed_tail,"single complete proof stream")
 raw+=d.flush();need(pin(raw)==ident(e["decoded"]),"whole decoded proof pin");return raw,parse(raw)
def component_actual(read,role,entry):
 controller=read(entry["controller"]);runner=read(entry["runner"])
 need(pin(controller)==NEW_CONTROLLERS[role]and pin(runner)==NEW_RUNNERS[role],"frozen complete controller and original supervisor")
 ast.parse(controller);ast.parse(runner)
 actual=parse(read(entry["actual"]));request=parse(read(entry["request"]));launch=parse(read(entry["launch"]));inputs=parse(read(entry["inputs"]));report=parse(read(entry["report"]));handoff=parse(read(entry["handoff"]))
 prefix="r47.getw25-component"if role=="component"else"r47.getw25-native-structure"
 need(actual["schema"]==prefix+"-process-actual.v1"and request["schema"]==prefix+"-process-request.v1","explicit actual POSIX execution schema")
 need(actual["request"]==entry["request"]and actual["exit_code"]==0 and actual["timed_out"]is False and actual["error"]is None and actual["output_complete"]is True,"complete successful current process")
 need(actual["cgroup_limit_claimed"]is False and request["cgroup_limit_claimed"]is False,"structure records are POSIX, not cold cgroup receipts")
 need(request["timeout_seconds"]==180 and request["address_space_limit_bytes"]==2147483648 and request["env"]==NEW_ENV and request["cwd"]=="/home/qq/HeptaTorch-work","original180s/2GiB and child environment")
 need(launch["controller"]==entry["controller"]==request["controller"]and launch["inputs"]==request["inputs"]==[entry["inputs"]],"complete declared controller and input pins")
 need(launch["arguments"]==["--inputs",entry["inputs"]["path"],"--output",entry["product_root"]],"exact declared input and product root")
 need(request["command"]==["/usr/bin/python3","-I","-S","-B",entry["controller"]["path"],*launch["arguments"]],"original complete current command")
 need(launch["output"]==str(Path(entry["actual"]["path"]).parent),"actual supervisor output root")
 need(inputs["budget"]=={"timeout_seconds":180,"address_space_limit_bytes":2147483648,"cgroup_limit_claimed":False},"input budget unchanged")
 observed=report["observed_process"]
 need(observed["pid"]==observed["session"]==actual["pid"]and observed["rlimit_as"]==[2147483648,2147483648]and observed["nice"]==0,"actual child PID/session/AS/nice")
 need(observed["cwd"]==request["cwd"]and observed["env"]==NEW_ENV,"actual child cwd/environment")
 need(actual["streams"]["stdout.log"]==entry["stdout"]and actual["streams"]["stderr.log"]==entry["stderr"],"whole original streams bound")
 stdout=read(entry["stdout"]);need(read(entry["stderr"])==b"","complete empty original stderr")
 printed=parse(stdout);need(printed["report"]==entry["report"]and printed["handoff"]==entry["handoff"],"original stdout binds exact report/handoff")
 need(handoff["report"]==entry["report"],"handoff report pin")
 if role=="component":
  need(report["status"]==handoff["status"]==printed["status"]=="PASS_GETW25_COMPONENT_APPLY_ONLY","actual component status")
  need(report["controller"]==entry["controller"]and report["inputs"]==entry["inputs"],"component controller/input")
  need(report["actual_models_executed"]is False and report["full_source_qualification"]is False and report["compiler_executed"]is False and report["native_executed"]is False,"component-only scope")
 else:
  need(report["status"]==handoff["status"]==printed["status"]=="PASS_GETW25_ORIGINAL_NATIVE_SOURCE_STRUCTURE","actual structure status")
  need(report["semantic_models_executed"]is False and report["full_SOURCE_qualification"]is False and report["compiler_executed"]is False and report["native_executed"]is False,"structure-only scope")
  need(report["aggregate_functions"]==4459 and report["unit_function_instances"]==4487 and report["SSA_maximum_highest_slot"]<=2047,"all8946 native function instances")
 return inputs,report,handoff,{"actual":entry["actual"],"request":entry["request"],"launch":entry["launch"],"controller":entry["controller"],"runner":entry["runner"],"report":entry["report"],"handoff":entry["handoff"],"pid":actual["pid"],"elapsed_seconds":actual["elapsed_seconds"],"timeout_seconds":180,"address_space_limit_bytes":2147483648,"cgroup_limit_claimed":False,"complete_streams":actual["streams"],"compiler_executed":False,"native_executed":False}
def source(read,q):
 need(q["schema"]=="r47.getw25.machine-original65-binding.v1"and q.get("ready")is True,"explicit ready getw25 machine-only endpoint")
 need(q["machine_measurement_only"]is True,"no full SOURCE or behavior qualification")
 SC=parse(read(q["source_contract"]))
 need(SC["schema"]=="r47.getw25.machine-original65-contract.v1"and SC["ready"]is True and SC["machine_measurement_only"]is True,"fixed machine measurement contract")
 for key in("source_index","static_handoff","source_counts","changed_source_owners","limits","static_authority"):
  need(q[key]==SC[key],"complete frozen source contract field "+key)
 need(ident(q["source_index"])==NEW_INDEX and ident(SC["parent_index"])==NEW_PARENT,"exact ef9b parent and component candidate identities")
 parent_raw=read(SC["parent_index"]);parent=parse(parent_raw);iraw=read(q["source_index"]);I=parse(iraw);H=parse(read(q["static_handoff"]))
 need(H["source_index"]==q["source_index"]and H["assembly"]==SC["assembly"],"exact actual component product")
 need(I["schema"]==q["source_schema"]=="r47.getw25.capacity-component.static-source-index.v1","explicit component index schema")
 need(I["status"]==H["status"]=="PASS_GETW25_COMPONENT_APPLY_ONLY"and I["actual_component_apply"]is True,"complete component status")
 need(all(I[k]is None and H[k]is None for k in("actual_source","actual_cold","actual_native")),"component cannot inherit SOURCE/cold/native")
 need({k:I[k]for k in COUNT_KEYS}==SC["source_counts"]==NEW_COUNTS and len(I["limits"])==14 and I["limits"]==parent["limits"]==q["limits"],"full actual counts and original fourteen limits")
 need(set(SC["stages"])=={"component","structure"}and q["static_authority"]=={n:SC["stages"][n]["actual"]for n in("component","structure")},"exact two current actual stages")
 cq,CR,CH,ca=component_actual(read,"component",SC["stages"]["component"])
 sq,SR,SH,sa=component_actual(read,"structure",SC["stages"]["structure"])
 need(CH==H and CR["artifacts"]["source_index"]==q["source_index"]and CR["after_counts"]==NEW_COUNTS,"component report current index/counts")
 need(cq["parent_index"]==SC["parent_index"]and ident(cq["spec"])==NEW_SPEC and ident(cq["transform"])==NEW_TRANSFORM,"component exact frozen parent/spec/transform")
 need(sq["component_index"]==SR["component_index"]==q["source_index"]and sq["component_report"]==SR["component_report"]==SC["stages"]["component"]["report"],"structure exact candidate and component report")
 need(sq["candidate_root"]==SR["candidate_root"]==H["assembly"]and SR["counts"]==NEW_COUNTS and SR["limits"]==I["limits"],"structure product and counts")
 root=Path(H["assembly"]);need(root.is_absolute()and not any(p.is_symlink()for p in(root,*root.parents)),"ordinary current candidate root")
 groups={}
 for group,folder,count in GROUPS:
  rows=I[group];need(len(rows)==count and set(rows)==set(parent[group]),"exact whole role population")
  need({p.relative_to(root/folder).as_posix()for p in(root/folder).rglob("*")if p.is_file()}==set(rows),"exact actual role membership")
  groups[group]={}
  for name,e in rows.items():
   relative=Path(name);need(not relative.is_absolute()and ".."not in relative.parts and str(relative)==name,"normalized role member")
   need(e["path"]==str(root/folder/name),"whole current member locator");raw=read(e)
   if group!="source82":ast.parse(raw,filename=e["path"])
   groups[group][name]=raw
 _,inverse=component_packed(read,H["full_source_inverse"])
 need(inverse["schema"]=="r47.getw25.capacity-component.complete110-inverse.v1"and inverse["whole_forward_inverse"]is True,"complete getw25 inverse schema")
 need(inverse["before_index"]==parent and inverse["after_index"]==I and inverse["before_index_utf8"].encode()==parent_raw and inverse["after_index_utf8"].encode()==iraw,"both entire original index bytes")
 need(set(inverse["groups"])=={g for g,_,_ in GROUPS},"exact complete inverse roles")
 before={}
 for group,folder,count in GROUPS:
  rows=inverse["groups"][group];need(set(rows)==set(I[group]),"all inverse members");before[group]={}
  for name,e in rows.items():
   old=e["before_utf8"].encode();new=e["after_utf8"].encode()
   need(pin(old)==ident(e["before"])==ident(parent[group][name])and pin(new)==ident(e["after"])==ident(I[group][name])and new==groups[group][name],"complete110 forward/reverse bytes")
   before[group][name]=old
 M=module(read,I["source82"][NEW_BUILD],"_getw25_original_cold_builder",BUILDER)
 need(q["builder"]==BUILDER and M.LIMITS==q["limits"]and M.SUPPORT==cq["support_sha256"],"unchanged original builder/limits and both supports")
 T=module(read,cq["transform"],"_getw25_frozen_typed_forwarding",NEW_TRANSFORM);S=T.validate_spec(read(cq["spec"]))
 need(S["parent_source_index"]==NEW_PARENT and S["original_limits"]==M.LIMITS,"exact component specification")
 old_manifest=parse(before["source82"][NEW_MANIFEST]);new_manifest=parse(groups["source82"][NEW_MANIFEST])
 old_paths={parent["source82"][n]["path"]:b for n,b in before["source82"].items()}
 new_paths={I["source82"][n]["path"]:b for n,b in groups["source82"].items()}
 def memory_bind(paths,p,digest=None):
  need(str(p)in paths,"builder complete-envelope read belongs to frozen82");raw=paths[str(p)]
  need(digest is None or pin(raw)["sha256"]==digest,"whole parser envelope SHA");return raw
 old_runtime,old_units,old_summary=M.check_sources(old_manifest,Path(parent["source82"][NEW_MANIFEST]["path"]).parent,lambda p,digest=None:memory_bind(old_paths,p,digest))
 runtime,units,summary=M.check_sources(new_manifest,root/"source82"/"tools/current_runtime/source",lambda p,digest=None:memory_bind(new_paths,p,digest))
 need(len(old_units)==len(units)==64 and old_runtime==before["source82"][NEW_RUNTIME]and runtime==groups["source82"][NEW_RUNTIME],"both complete64 original envelope gates")
 oldp=M.parse_source(old_runtime);newp=M.parse_source(runtime);need(oldp["signatures"]==newp["signatures"]and set(oldp["definitions"])==set(newp["definitions"]),"all original aggregate prototypes")
 expected_runtime,edits=T.apply_bodies(old_runtime,S);need(expected_runtime==runtime and inverse["body_edits"]["runtime"]==edits,"entire aggregate exact25 forward projection")
 old_by={e["name"]:(e,b,p)for e,b,p in old_units};new_by={e["name"]:(e,b,p)for e,b,p in units}
 external=S["canonical"]["whole_utf8"].encode().split(b"\n",1)[0].replace(b"entry(b0)",b"external()")+b"\n"
 changes={NEW_RUNTIME,NEW_MANIFEST};new_edges=[];unit_proof={};cross_before=cross_after=0
 need(set(inverse["body_edits"])=={"runtime",*S["owners"]},"only exact25 owner and aggregate edits")
 for owner in sorted(S["owners"]):
  e,old,p=old_by[owner];member=NEW_UNITS+e["path"];changes.add(member)
  need(pin(old)==S["owners"][owner]["before"]and len(p["signatures"])==S["owners"][owner]["signatures_before"],"complete selected owner preimage")
  expected,body=T.apply_bodies(old,S,owner=owner)
  if S["owners"][owner]["append_getw_import"]:expected+=external
  need(expected==new_by[owner][1]and body==inverse["body_edits"][owner],"full selected owner forward/inverse")
 need(len(changes)==27 and set(inverse["changed_source_files"])==set(CR["changed_source_files"])==changes,"all27 complete source edits")
 for group,folder,count in GROUPS:
  for name,raw in groups[group].items():
   if group!="source82"or name not in changes:need(raw==before[group][name],"all83 untouched source/client files")
 need(sum(groups["source82"][n]!=before["source82"][n]for n in groups["source82"])==27,"exact changed source population")
 for e in S["kept_aliases"]:
  need(oldp["definitions"][e["name"]]==newp["definitions"][e["name"]]and pin(oldp["definitions"][e["name"]])==e["before"],"all7 refused aliases retained")
  need(old_by[e["owner"]][1]==new_by[e["owner"]][1]and len(old_by[e["owner"]][2]["signatures"])==256 and e["conservative_signatures_after"]==257,"all7 original256 units retained")
 manifest=before["source82"][NEW_MANIFEST]
 for edit in inverse["manifest_edits"]:
  a=edit["before_utf8"].encode();b=edit["after_utf8"].encode()
  need(pin(a)==edit["before"]and pin(b)==edit["after"]and manifest.count(a)==1,"unique complete manifest forward edit");manifest=manifest.replace(a,b,1)
 need(manifest==groups["source82"][NEW_MANIFEST],"whole raw manifest forward equality")
 for edit in reversed(inverse["manifest_edits"]):
  a=edit["before_utf8"].encode();b=edit["after_utf8"].encode()
  need(manifest.count(b)==1,"unique complete manifest reverse edit");manifest=manifest.replace(b,a,1)
 need(manifest==before["source82"][NEW_MANIFEST],"whole raw manifest restored")
 target=parse(json.dumps(old_manifest).encode());target["runtime"].update(sha256=pin(runtime)["sha256"],**{k:NEW_COUNTS[k]for k in("functions","blocks","instructions")})
 for e in target["units"]:
  if e["name"]in S["owners"]:e["sha256"]=pin(groups["source82"][NEW_UNITS+e["path"]])["sha256"]
 need(target==new_manifest and "expected_native_sha256"not in new_manifest,"only frozen manifest fields; no inherited native pin")
 for owner,(e,old,p)in old_by.items():
  _,new,z=new_by[owner];added={"getw"}if owner in S["owners"]and S["owners"][owner]["append_getw_import"]else set()
  need(p["exports"]==z["exports"]and set(p["definitions"])==set(z["definitions"]),"all64 original exports/definitions")
  need(set(z["imports"])==set(p["imports"])|added and all(z["signatures"][n]==a for n,a in p["signatures"].items()),"all original import and prototype bytes/types retained")
  if added:need(z["imports"]["getw"]==oldp["signatures"]["getw"],"only exact canonical getw import")
  olddeps=set(old_summary["module_dependencies"][owner]);newdeps=set(summary["module_dependencies"][owner])
  need(olddeps<=newdeps and newdeps-olddeps<=({"scan3920v1_00"}if added else set()),"only original canonical provider edge")
  new_edges += [[owner,n]for n in sorted(newdeps-olddeps)]
  cross_before+=sum(1 for b in p["definitions"].values()for call in M.CALL.findall(b)if call.decode()in p["imports"])
  cross_after+=sum(1 for b in z["definitions"].values()for call in M.CALL.findall(b)if call.decode()in z["imports"])
  unit_proof[owner]={"before":pin(old),"after":pin(new),"definitions_before":{n:pin(b)for n,b in sorted(p["definitions"].items())},"definitions_after":{n:pin(b)for n,b in sorted(z["definitions"].items())},"exports":p["exports"],"original_signatures":component_plain(p["signatures"]),"final_signatures":component_plain(z["signatures"]),"imports_before":component_plain(p["imports"]),"imports_after":component_plain(z["imports"]),"counts_before":{k:p[k]for k in("functions","blocks","instructions")},"counts_after":{k:z[k]for k in("functions","blocks","instructions")}}
 need(cross_before==cross_after==NEW_COUNTS["external_calls"]and summary["global_exports"]==old_summary["global_exports"],"complete external call and global export counts")
 _,abi=component_packed(read,H["complete_unit_abi_dag_proof"])
 expected_abi={"schema":"r47.getw25.capacity-component.complete64-abi-dag.v1","before_summary":old_summary,"after_summary":summary,"all64":unit_proof,"new_edges":new_edges,"exact_two_support_units":{n:pin(old_by[n][1])for n in sorted(M.SUPPORT)},"all_original_exports_and_abis_preserved":True,"original_module_dag_check_executed":True,"original_limits":M.LIMITS}
 need(abi==expected_abi,"complete original64 ABI/DAG proof equality")
 refinement=T.structural_proof(S,runtime,old_runtime)
 need(parse(read(H["refinement"]))==refinement==parse(read(SR["proofs"]["refinement"])),"complete typed forwarding proof from both actual gates")
 need(parse(read(H["model_projection"]))==refinement["model_inline_projection"]and refinement["model_inline_projection"]["model_executed"]is False,"explicit exact model inline projection, no model execution")
 proof_status={"SSA":"PASS_ORIGINAL_NATIVE_SSA_CAPACITY","declarations":"PASS_COMPLETE_DECLARATION_UNIQUENESS","CFG":"PASS_ALL_NATIVE_CFG_REACHABILITY"}
 for name,status in proof_status.items():
  _,proof=component_packed(read,SR["proofs"][name])
  need(proof["status"]==status and not proof["violations"]and proof["aggregate_functions"]==4459 and proof["unit_function_instances"]==4487,"complete original native guard proof "+name)
  if name=="SSA":need(proof["maximum_highest_slot"]==SR["SSA_maximum_highest_slot"]and proof["maximum_highest_slot"]<=2047,"exact original native2047 limit")
 read(H["input_readback"]);read(SR["proofs"]["inputs"])
 progress_raw=read(H["progress"]);need(progress_raw.endswith(b"\n"),"complete progress file")
 progress=[parse(line)for line in progress_raw.splitlines()];done=[e for e in progress if e["event"]=="file_complete"]
 need(len(done)==110 and len({e["task_ordinal"]for e in done})==110 and len({e["output"]["path"]for e in done})==110,"all110 file completions")
 need(all(e["sequence"]==i+1 for i,e in enumerate(progress))and progress[-1]["event"]=="all_original_checks_complete","complete ordered progress")
 for e in done:need(e["output"]==I[e["group"]][e["member"]],"every complete file event belongs to current candidate")
 need(progress[-1]["pid"]==ca["pid"],"progress actual process")
 for name,e in NEW_TOOLS.items():need(q[name]==SC[name]and pin(read(q[name]))==e,"same original complete compiler/linker bytes")
 need(pin(read(q["operator_records"]))==OPERATOR,"unchanged original cold record verifier")
 owners=sorted(S["owners"]);need(len(owners)==25 and owners==q["changed_source_owners"],"exact25 selected changed owner population")
 for group,folder,count in GROUPS:
  for name,e in I[group].items():need(read(e)==groups[group][name],"whole110 final binding readback")
 fact=dict(status="PASS_RECORDED_GETW25_COMPONENT_AND_NATIVE_STRUCTURE_ONLY",candidate_machine_measurement_only=True,full_source_qualification=False,semantic_models_executed=False,compiler_executed=False,native_executed=False,parent_native_qualification_inherited=False,source_index=q["source_index"],parent_source_index=SC["parent_index"],counts=NEW_COUNTS,limits=M.LIMITS,changed_source_owners=owners,changed_source_files=sorted(changes),all110_current_members_read=True,complete110_forward_inverse=True,all83_unchanged_files_equal=True,unchanged_clients=28,complete_typed_forwarding_proof=True,complete_model_inline_projection=True,model_projection_executed=False,parent_inputs_reexecuted=False,parent_bytes_reconstructed_from_complete_pinned_inverse=True,actual_component=ca,actual_original_structure=sa,complete_source_inverse=H["full_source_inverse"],complete_original64_abi_dag_proof=H["complete_unit_abi_dag_proof"],original_native_structure_proofs=SR["proofs"],SSA_maximum_highest_slot=SR["SSA_maximum_highest_slot"],source_before_summary=old_summary,source_after_summary=summary,original_tools={n:q[n]for n in NEW_TOOLS},new_machine_bytes=None,new_native_stack_measurement=None,old_H_jobs_replayed=False)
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
