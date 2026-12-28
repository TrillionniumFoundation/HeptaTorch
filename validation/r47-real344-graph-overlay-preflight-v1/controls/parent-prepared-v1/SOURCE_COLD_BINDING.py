"""Read-bound source82/client28 and original64+link evidence; no native execution."""
import hashlib,json,pathlib,struct,types
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
BP="tools/current_runtime/build.py"
MR="tools/current_runtime/source/manifest.json"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def verify(read,q):
 need(q["schema"]in("r47.half-complex-original318-source-cold-endpoint.v1","r47.half-complex-original318-source-cold-endpoint.v2"),"explicit endpoint schema")
 source_variant=q.get("source_variant","frozen_complex17")
 authority_kind=q.get("cold_authority_kind","legacy_h_six")
 need(source_variant in("frozen_complex17","final_generic_fill")and authority_kind in("legacy_h_six","local_operator_v1"),"explicit source and actual authority variants")
 if q["schema"].endswith(".v1"):need(source_variant=="frozen_complex17"and authority_kind=="legacy_h_six","original endpoint keeps original contract")
 need(q["status"]=="FROZEN_ACTUAL_SOURCE_COLD_NOT_318","actual endpoint must be frozen")
 A=json.loads(read(q["source_index"]));cold_index=json.loads(read(q["cold_source_index"]))
 need(len(A["source82"])==82 and A["limits"]==LIMITS and cold_index["limits"]==LIMITS,"source82 and original14 limits")
 before={p:read(e)for p,e in cold_index["source82"].items()}
 after={p:read(e)for p,e in A["source82"].items()}
 need(set(before)==set(after) and all(before[p]==after[p]for p in after),"cold source82 must equal final source82")
 for key in("client14","canonical_client14"):
  need(len(A[key])==14,"complete two client14")
  for e in A[key].values():read(e)
 if cold_index!=A:
  overlay=types.ModuleType("explicit_cold_to_final_clients")
  overlay.__file__=q["client_overlay"]["module"]["path"]
  exec(compile(read(q["client_overlay"]["module"]),overlay.__file__,"exec"),overlay.__dict__)
  overlay_request=json.loads(read(q["client_overlay"]["request"]))
  overlay_fact=overlay.verify(read,overlay_request)
  need(overlay_fact==json.loads(read(q["client_overlay"]["expected_fact"])),"whole final client overlay fact")
 else:
  need(q["client_overlay"] is None,"no implicit overlay")
  overlay_fact=None
 need(pin(after[BP])==BUILDER,"fixed original complete builder")
 m=types.ModuleType("original_complete_source_builder");m.__file__=A["source82"][BP]["path"]
 exec(compile(after[BP],m.__file__,"exec"),m.__dict__)
 need(m.LIMITS==LIMITS,"original limits unchanged")
 for name,expected in(("compiler",m.COMPILER),("linker",m.LINKER)):
  tool=read(q["tools"][name]);need(pin(tool)["sha256"]==expected,"original "+name+" bytes")
 def bind(path,expected=None):
  rows=[e for e in A["source82"].values()if e["path"]==str(path)]
  need(len(rows)==1,"unique bound source path");b=read(rows[0])
  need(expected is None or pin(b)["sha256"]==expected,"source expected digest");return b
 root=pathlib.Path(A["source82"][MR]["path"]).parent
 runtime,units,summary=m.check_sources(json.loads(after[MR]),root,bind)
 need(len(units)==summary["units_planned"]==64,"complete original64 source check")
 runtime_rows=[p for p in after if pathlib.Path(p).name=="runtime.hepta"]
 need(len(runtime_rows)==1 and runtime==after[runtime_rows[0]],"complete runtime envelope")
 product_raw=read(q["product_spec"])
 need(pin(product_raw)=={"bytes":500403,"sha256":"e1dc5fa8a5557b891d7d35c6bd8821102d0504dce7d044669860c4d11f5315fb"},"frozen complex17 product spec")
 product=json.loads(product_raw)
 definitions=m.parse_source(runtime)["definitions"]
 complex_parent_definitions=definitions;generic_fact=None
 if source_variant=="final_generic_fill":
  g=q["generic_chain"];gb=read(g["module"])
  need(pin(gb)=={"bytes":11273,"sha256":"e14d9c20d2e4526846c3cce13f45a61566a17608e3d50dc91732ef5081261a2a"},"fixed explicit generic whole-chain verifier")
  gm=types.ModuleType("complete_generic_source_inverse");gm.__file__=g["module"]["path"]
  exec(compile(gb,gm.__file__,"exec"),gm.__dict__)
  complex_parent_definitions,generic_fact=gm.verify(read,g,A,after,m)
 for name,row in product["whole_replacements"].items():need(definitions[name]==row["whole_after"].encode(),"complete complex function "+name)
 for name,row in product["new_helpers"].items():need(definitions[name]==row["text"].encode(),"complete complex helper "+name)
 for name,edits in product["shared_call_edits"].items():
  body=definitions[name].decode()
  for change in edits:need(body.count(change["after"])==1 and change["before"]not in body,"exact shared predicate call "+name)
 for name,row in product["required_functions"].items():need(definitions[name]==row["body"].encode(),"required format function "+name)
 for name,row in product["required_parent_body_pins"].items():need(pin(definitions[name])==ident(row["pin"]),"required parent union "+name)
 moved=product["move_existing_function"];need(definitions[moved["name"]]==moved["whole_original_utf8"].encode(),"unchanged relocated pure predicate")
 fill=product["fill_increment"]
 need(sum(complex_parent_definitions[fill["target_function"]]==row["whole_after"].encode()for row in fill["variants"])==1,"frozen6+13 fill parent; final generic requires explicit whole inverse")
 frontend={"client14":{"bytes":188927,"sha256":"00b69d5e0d4f3d57537eff75857c7075bb783aa2de9906b3f33f8baa494f5618"},"canonical_client14":{"bytes":136789,"sha256":"f658ddd0cad06fc924f87d41f4ac8591a3abc9d150308c081c5e0d0620ae0e2c"}}
 for key,p in frontend.items():need(pin(read(A[key]["heptatorch/_tensor.py"]))==p,"complete final "+key+" frontend")
 R=json.loads(read(q["cold_report"]));J=json.loads(read(R["original65"]))
 need(R["status"]==q["cold_report_status"] and R["source_index"]==q["cold_source_index"] and R["native"]==q["native"],"exact actual cold report endpoint")
 local_cold_fact=None
 if authority_kind=="legacy_h_six":
  authority_raw=read(q["cold_authority"]);AA=json.loads(authority_raw)
  for key in q["cold_authority_path"]:AA=AA[key]
  ss={n:read(e)for n,e in AA["six"].items()}
  need(set(ss)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"all six original cold files")
  if "whole_six_utf8"in AA:need(all(ss[n]==AA["whole_six_utf8"][n].encode()for n in ss),"whole cold inline six custody")
  ee=json.loads(ss["exit.json"]);ww=json.loads(ss["exit.witness.json"]);rr=json.loads(ss["request.json"])
  for v in(ee,ww,rr):need(v["job_id"]==AA["job_id"] and v["launch_nonce"]==AA["nonce"],"actual job and nonce")
  need(ee["exit_code"]==0 and ee["output_complete"] and ee["output_durable"] and not ee["timed_out"] and not ee["cancelled"] and not ss["stderr.log"],"actual cold full0")
  need(ww["exit_sha256"]==pin(ss["exit.json"])["sha256"] and ss["stdin.bin"]==read(q["cold_request"]),"original stdin and exit witness")
  need(rr["executable"]==q["cold_original_executable"] and rr["args"]==q["cold_original_args"] and rr["cwd"]==q["cold_original_cwd"],"original cold argv/cwd")
  need(rr["timeout_seconds"]==600 and rr["memory_max_bytes"]==4294967296 and rr["cpu_quota_percent"] is None and rr["env"]=={} and rr["nice"]==0,"original cold resources")
  need(json.loads(ss["stdout.log"].splitlines()[-1])["report"]==q["cold_report"],"whole cold stdout report")
 else:
  oc=q["cold_operator"]
  need(q["cold_authority_path"]==[]and q["cold_authority"]==oc["receipt"],"direct genuine operator receipt, no fabricated H nesting")
  vb=read(oc["verifier"]);need(pin(vb)=={"bytes":11863,"sha256":"16ae899dc52e4c579cdd8ac5dd42b9cb58e8fa6221b85cd9026b6622c1aaacd0"},"fixed complete operator verifier")
  ov=types.ModuleType("complete_actual_local_cold");ov.__file__=oc["verifier"]["path"]
  exec(compile(vb,ov.__file__,"exec"),ov.__dict__)
  actual=json.loads(read(oc["receipt"]))
  expected=dict(task_kind="cold",timeout_seconds=600,memory_max_bytes=4294967296,
   command=[q["cold_original_executable"],*q["cold_original_args"]],cwd=q["cold_original_cwd"],env={},
   controller=oc["controller"],interpreter=oc["interpreter"],execution_mode="code",original_launch=oc["original_launch"],
   stdin=actual["stdin"],exit_code=0,unit=oc["unit"])
  local_cold_fact=ov.verify(read,dict(receipt=oc["receipt"],observer=oc["observer"]),expected)
  need(read(actual["stdin"])==read(q["cold_request"]),"whole actual cold stdin matches original controller request")
  stdout=read(actual["stdout"]);stderr=read(actual["stderr"])
  need(not stderr and json.loads(stdout.splitlines()[-1])["report"]==q["cold_report"],"complete genuine cold stdout/stderr")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY" and J["objects_reused"] is False and J["all_inputs_unchanged"] and J["limits"]==m.LIMITS and len(J["units"])==64 and len(J["processes"])==65,"original64+link complete")
 need(J["compiler_sha256"]==m.COMPILER and J["linker_sha256"]==m.LINKER and J["stack_inspector_sha256"]==m.INSPECTOR,"original compiler/linker/inspector")
 inspector_entry=A["source82"]["tools/stack_budget/inspect_stack.py"];ib=read(inspector_entry)
 need(pin(ib)["sha256"]==m.INSPECTOR,"fixed stack inspector")
 inspector=types.ModuleType("original_stack_inspector");exec(compile(ib,inspector_entry["path"],"exec"),inspector.__dict__)
 cr=pathlib.Path(R["original65"]["path"]).parent;objects=[];views=[]
 for (entry,raw,parsed),row,process in zip(units,J["units"],J["processes"][:64]):
  name=entry["name"];need(row["name"]==process["name"]==name and row["source_sha256"]==pin(raw)["sha256"],"unit source identity")
  ob=read({"path":str(cr/(name+".o")),"bytes":row["object_bytes"],"sha256":row["object_sha256"]});objects.append(ob)
  need(process["input_bytes"]==len(raw) and process["input_sha256"]==pin(raw)["sha256"] and process["stdout_bytes"]==len(ob) and process["stdout_sha256"]==pin(ob)["sha256"],"complete compilation input/output")
  need(len(ob)<=m.LIMITS["object_bytes"] and ob[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",ob,16)[0]==1,"relocatable ELF")
  views.append(inspector.inspect(raw,ob))
 for process in J["processes"]:
  need(process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and not process.get("timed_out",False) and process["stderr_bytes"]==0,"all65 actual processes full0")
  read({"path":str(cr/(process["name"]+".stderr")),"bytes":0,"sha256":hashlib.sha256(b"").hexdigest()})
 budget=inspector.longest(views)
 need({k:v for k,v in budget.items()if k!="per_function_path_bytes"}==J["stack"] and budget["maximum_path_bytes"]<=m.LIMITS["stack_path_bytes"],"all original stack paths")
 frame=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects);lp=J["processes"][-1]
 need(len(frame)<=m.LIMITS["link_bytes"] and lp["input_bytes"]==len(frame) and lp["input_sha256"]==pin(frame)["sha256"],"complete original link request")
 need(read({"path":str(cr/"link.request.bin"),**pin(frame)})==frame,"actual link request bytes")
 native=read(q["native"])
 need(len(native)<=m.LIMITS["image_bytes"] and native[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",native,16)[0]==2,"native ELF and image limit")
 need(pin(native)=={"bytes":J["native_bytes"],"sha256":J["native_sha256"]} and lp["stdout_bytes"]==len(native) and lp["stdout_sha256"]==pin(native)["sha256"],"same native linked output")
 fact={"status":"PASS_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY","source_index":q["source_index"],"cold_source_index":q["cold_source_index"],"native":q["native"],"cold_report":q["cold_report"],"cold_authority":q["cold_authority"],"cold_job_id":AA["job_id"]if authority_kind=="legacy_h_six"else None,"cold_nonce":AA["nonce"]if authority_kind=="legacy_h_six"else None,"source82_and_both14_full_read":True,"all65_record_bytes_checked":True,"all_stack_paths_recomputed":True,"all14limits":m.LIMITS,"source_check":summary,"explicit_client_overlay":overlay_fact,"native_executed_by_binding":False,"new318_qualification":None,"prior318_qualification_inherited":False}
 fact.update(source_variant=source_variant,generic_source_chain=generic_fact,cold_authority_kind=authority_kind,genuine_local_cold_record=local_cold_fact)
 return A,fact

verify_original_endpoint=verify

def verify_post_generic(read,q):
 need(q["schema"]=="r47.half-complex-original318-source-cold-endpoint.v3","explicit post-generic endpoint schema")
 need(q["source_variant"]=="final_generic_leaf_capacity"and q["cold_authority_kind"]=="local_operator_v1","explicit leaf and capacity chain")
 need(q["status"]=="FROZEN_ACTUAL_SOURCE_COLD_NOT_318","actual endpoint frozen without318")
 chain=q["post_generic_chain"];b=read(chain["module"])
 need(pin(b)=={"bytes":12725,"sha256":"c8ee714ceffa5abfe30027176cb30b9c4486026d10bbde8553b621bb4a5f48e8"},"fixed whole post-generic source/cold reader")
 cm=types.ModuleType("_post_generic_actual_source_cold");cm.__file__=chain["module"]["path"]
 exec(compile(b,cm.__file__,"exec"),cm.__dict__)
 cq=json.loads(read(chain["request"]))
 need(cq["source_index"]==q["source_index"]==q["cold_source_index"]and cq["native"]==q["native"]and cq["cold_report"]==q["cold_report"],"same current complete source and cold")
 need(cq["cold_authority"]==dict(receipt=q["cold_operator"]["receipt"],observer=q["cold_operator"]["observer"]),"same actual original65 authority")
 m,A,generic_fact=cm.verify(read,cq)
 need(A==json.loads(read(q["source_index"]))and A["limits"]==m.LIMITS==LIMITS,"complete current endpoint and original14")
 need(A["schema"]=="r47.leaf.capacity.static-source-index.v1"and pin(read(q["source_index"]))=={"bytes":37694,"sha256":"51ebf3923133a99beb026ce74218b25284c259bdfb54b13ce907c39019ea3a8d"},"exact actually qualified capacity source")
 need(q["client_overlay"]is None,"no unverified later client overlay")
 after={p:read(e)for p,e in A["source82"].items()}
 need(len(after)==82 and pin(after[BP])==BUILDER,"all82 and original complete builder")
 for key in("client14","canonical_client14"):
  need(len(A[key])==14,"complete two client14")
  for e in A[key].values():read(e)
 frontend={"client14":{"bytes":188927,"sha256":"00b69d5e0d4f3d57537eff75857c7075bb783aa2de9906b3f33f8baa494f5618"},"canonical_client14":{"bytes":136789,"sha256":"f658ddd0cad06fc924f87d41f4ac8591a3abc9d150308c081c5e0d0620ae0e2c"}}
 for key,p in frontend.items():need(pin(read(A[key]["heptatorch/_tensor.py"]))==p,"complete same final frontend")
 need(pin(read(q["product_spec"]))=={"bytes":500403,"sha256":"e1dc5fa8a5557b891d7d35c6bd8821102d0504dce7d044669860c4d11f5315fb"},"unchanged original complex contract")
 need(generic_fact["source"]["capacity_layer"]and generic_fact["source"]["leaf_layer"]and generic_fact["source"]["restored_original_generic_contract"],"complete two inverses and original generic/complex predicates verified")
 for name,expected in(("compiler",m.COMPILER),("linker",m.LINKER)):
  need(q["tools"][name]==cq[name]and pin(read(q["tools"][name]))["sha256"]==expected,"same complete original tool")
 def bind(path,expected=None):
  rows=[e for e in A["source82"].values()if e["path"]==str(path)]
  need(len(rows)==1,"unique bound source path");b=read(rows[0])
  need(expected is None or pin(b)["sha256"]==expected,"source expected digest");return b
 root=pathlib.Path(A["source82"][MR]["path"]).parent
 runtime,units,summary=m.check_sources(json.loads(after[MR]),root,bind)
 need(len(units)==summary["units_planned"]==64,"complete original64 source check")
 runtime_rows=[p for p in after if pathlib.Path(p).name=="runtime.hepta"]
 need(len(runtime_rows)==1 and runtime==after[runtime_rows[0]],"complete runtime envelope")
 source_variant=q["source_variant"];authority_kind=q["cold_authority_kind"];overlay_fact=None
 R=json.loads(read(q["cold_report"]));J=json.loads(read(R["original65"]))
 need(R["status"]==q["cold_report_status"] and R["source_index"]==q["cold_source_index"] and R["native"]==q["native"],"exact actual cold report endpoint")
 local_cold_fact=None
 if authority_kind=="legacy_h_six":
  authority_raw=read(q["cold_authority"]);AA=json.loads(authority_raw)
  for key in q["cold_authority_path"]:AA=AA[key]
  ss={n:read(e)for n,e in AA["six"].items()}
  need(set(ss)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"all six original cold files")
  if "whole_six_utf8"in AA:need(all(ss[n]==AA["whole_six_utf8"][n].encode()for n in ss),"whole cold inline six custody")
  ee=json.loads(ss["exit.json"]);ww=json.loads(ss["exit.witness.json"]);rr=json.loads(ss["request.json"])
  for v in(ee,ww,rr):need(v["job_id"]==AA["job_id"] and v["launch_nonce"]==AA["nonce"],"actual job and nonce")
  need(ee["exit_code"]==0 and ee["output_complete"] and ee["output_durable"] and not ee["timed_out"] and not ee["cancelled"] and not ss["stderr.log"],"actual cold full0")
  need(ww["exit_sha256"]==pin(ss["exit.json"])["sha256"] and ss["stdin.bin"]==read(q["cold_request"]),"original stdin and exit witness")
  need(rr["executable"]==q["cold_original_executable"] and rr["args"]==q["cold_original_args"] and rr["cwd"]==q["cold_original_cwd"],"original cold argv/cwd")
  need(rr["timeout_seconds"]==600 and rr["memory_max_bytes"]==4294967296 and rr["cpu_quota_percent"] is None and rr["env"]=={} and rr["nice"]==0,"original cold resources")
  need(json.loads(ss["stdout.log"].splitlines()[-1])["report"]==q["cold_report"],"whole cold stdout report")
 else:
  oc=q["cold_operator"]
  need(q["cold_authority_path"]==[]and q["cold_authority"]==oc["receipt"],"direct genuine operator receipt, no fabricated H nesting")
  vb=read(oc["verifier"]);need(pin(vb)=={"bytes":11863,"sha256":"16ae899dc52e4c579cdd8ac5dd42b9cb58e8fa6221b85cd9026b6622c1aaacd0"},"fixed complete operator verifier")
  ov=types.ModuleType("complete_actual_local_cold");ov.__file__=oc["verifier"]["path"]
  exec(compile(vb,ov.__file__,"exec"),ov.__dict__)
  actual=json.loads(read(oc["receipt"]))
  expected=dict(task_kind="cold",timeout_seconds=600,memory_max_bytes=4294967296,
   command=[q["cold_original_executable"],*q["cold_original_args"]],cwd=q["cold_original_cwd"],env={},
   controller=oc["controller"],interpreter=oc["interpreter"],execution_mode="code",original_launch=oc["original_launch"],
   stdin=actual["stdin"],exit_code=0,unit=oc["unit"])
  local_cold_fact=ov.verify(read,dict(receipt=oc["receipt"],observer=oc["observer"]),expected)
  need(read(actual["stdin"])==read(q["cold_request"]),"whole actual cold stdin matches original controller request")
  stdout=read(actual["stdout"]);stderr=read(actual["stderr"])
  need(not stderr and json.loads(stdout.splitlines()[-1])["report"]==q["cold_report"],"complete genuine cold stdout/stderr")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY" and J["objects_reused"] is False and J["all_inputs_unchanged"] and J["limits"]==m.LIMITS and len(J["units"])==64 and len(J["processes"])==65,"original64+link complete")
 need(J["compiler_sha256"]==m.COMPILER and J["linker_sha256"]==m.LINKER and J["stack_inspector_sha256"]==m.INSPECTOR,"original compiler/linker/inspector")
 inspector_entry=A["source82"]["tools/stack_budget/inspect_stack.py"];ib=read(inspector_entry)
 need(pin(ib)["sha256"]==m.INSPECTOR,"fixed stack inspector")
 inspector=types.ModuleType("original_stack_inspector");exec(compile(ib,inspector_entry["path"],"exec"),inspector.__dict__)
 cr=pathlib.Path(R["original65"]["path"]).parent;objects=[];views=[]
 for (entry,raw,parsed),row,process in zip(units,J["units"],J["processes"][:64]):
  name=entry["name"];need(row["name"]==process["name"]==name and row["source_sha256"]==pin(raw)["sha256"],"unit source identity")
  ob=read({"path":str(cr/(name+".o")),"bytes":row["object_bytes"],"sha256":row["object_sha256"]});objects.append(ob)
  need(process["input_bytes"]==len(raw) and process["input_sha256"]==pin(raw)["sha256"] and process["stdout_bytes"]==len(ob) and process["stdout_sha256"]==pin(ob)["sha256"],"complete compilation input/output")
  need(len(ob)<=m.LIMITS["object_bytes"] and ob[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",ob,16)[0]==1,"relocatable ELF")
  views.append(inspector.inspect(raw,ob))
 for process in J["processes"]:
  need(process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and not process.get("timed_out",False) and process["stderr_bytes"]==0,"all65 actual processes full0")
  read({"path":str(cr/(process["name"]+".stderr")),"bytes":0,"sha256":hashlib.sha256(b"").hexdigest()})
 budget=inspector.longest(views)
 need({k:v for k,v in budget.items()if k!="per_function_path_bytes"}==J["stack"] and budget["maximum_path_bytes"]<=m.LIMITS["stack_path_bytes"],"all original stack paths")
 frame=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects);lp=J["processes"][-1]
 need(len(frame)<=m.LIMITS["link_bytes"] and lp["input_bytes"]==len(frame) and lp["input_sha256"]==pin(frame)["sha256"],"complete original link request")
 need(read({"path":str(cr/"link.request.bin"),**pin(frame)})==frame,"actual link request bytes")
 native=read(q["native"])
 need(len(native)<=m.LIMITS["image_bytes"] and native[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",native,16)[0]==2,"native ELF and image limit")
 need(pin(native)=={"bytes":J["native_bytes"],"sha256":J["native_sha256"]} and lp["stdout_bytes"]==len(native) and lp["stdout_sha256"]==pin(native)["sha256"],"same native linked output")
 fact={"status":"PASS_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY","source_index":q["source_index"],"cold_source_index":q["cold_source_index"],"native":q["native"],"cold_report":q["cold_report"],"cold_authority":q["cold_authority"],"cold_job_id":AA["job_id"]if authority_kind=="legacy_h_six"else None,"cold_nonce":AA["nonce"]if authority_kind=="legacy_h_six"else None,"source82_and_both14_full_read":True,"all65_record_bytes_checked":True,"all_stack_paths_recomputed":True,"all14limits":m.LIMITS,"source_check":summary,"explicit_client_overlay":overlay_fact,"native_executed_by_binding":False,"new318_qualification":None,"prior318_qualification_inherited":False}
 fact.update(source_variant=source_variant,generic_source_chain=generic_fact,cold_authority_kind=authority_kind,genuine_local_cold_record=local_cold_fact)
 return A,fact


def verify_post_census(read,q):
 need(q["schema"]=="r47.half-complex-original318-source-cold-endpoint.v4","explicit post-census endpoint schema")
 need(q["source_variant"]=="final_generic_leaf_capacity_census"and q["cold_authority_kind"]=="local_operator_v1","explicit corrected census after leaf/capacity chain")
 need(q["status"]=="FROZEN_ACTUAL_SOURCE_COLD_NOT_318","actual endpoint frozen without318")
 chain=q["post_census_chain"];b=read(chain["module"])
 need(pin(b)=={"bytes":9719,"sha256":"038fae9fe96716580e29ab536d44e28ec0805944d6d0a7e04b25412819259e54"},"fixed whole corrected source/fresh cold reader")
 cm=types.ModuleType("_post_generic_actual_source_cold");cm.__file__=chain["module"]["path"]
 exec(compile(b,cm.__file__,"exec"),cm.__dict__)
 cq=json.loads(read(chain["request"]))
 need(cq["source_index"]==q["source_index"]==q["cold_source_index"]and cq["native"]==q["native"]and cq["cold_report"]==q["cold_report"],"same current complete source and cold")
 need(cq["cold_authority"]==dict(receipt=q["cold_operator"]["receipt"],observer=q["cold_operator"]["observer"]),"same actual original65 authority")
 m,A,generic_fact=cm.verify(read,cq)
 need(A==json.loads(read(q["source_index"]))and A["limits"]==m.LIMITS==LIMITS,"complete current endpoint and original14")
 need(A["schema"]==cq["source_schema"]and pin(read(q["source_index"]))!={"bytes":37694,"sha256":"51ebf3923133a99beb026ce74218b25284c259bdfb54b13ce907c39019ea3a8d"},"explicit new corrected source, not old d41 source")
 need(q["client_overlay"]is None,"no unverified later client overlay")
 after={p:read(e)for p,e in A["source82"].items()}
 need(len(after)==82 and pin(after[BP])==BUILDER,"all82 and original complete builder")
 for key in("client14","canonical_client14"):
  need(len(A[key])==14,"complete two client14")
  for e in A[key].values():read(e)
 frontend={"client14":{"bytes":188927,"sha256":"00b69d5e0d4f3d57537eff75857c7075bb783aa2de9906b3f33f8baa494f5618"},"canonical_client14":{"bytes":136789,"sha256":"f658ddd0cad06fc924f87d41f4ac8591a3abc9d150308c081c5e0d0620ae0e2c"}}
 for key,p in frontend.items():need(pin(read(A[key]["heptatorch/_tensor.py"]))==p,"complete same final frontend")
 need(pin(read(q["product_spec"]))=={"bytes":500403,"sha256":"e1dc5fa8a5557b891d7d35c6bd8821102d0504dce7d044669860c4d11f5315fb"},"unchanged original complex contract")
 need(generic_fact["source"]["parent_source"]["capacity_layer"]and generic_fact["source"]["parent_source"]["leaf_layer"]and generic_fact["source"]["parent_source"]["restored_original_generic_contract"]and generic_fact["source"]["correction"],"complete new correction inverse and original capacity/leaf/generic predicates")
 for name,expected in(("compiler",m.COMPILER),("linker",m.LINKER)):
  need(q["tools"][name]==cq[name]and pin(read(q["tools"][name]))["sha256"]==expected,"same complete original tool")
 def bind(path,expected=None):
  rows=[e for e in A["source82"].values()if e["path"]==str(path)]
  need(len(rows)==1,"unique bound source path");b=read(rows[0])
  need(expected is None or pin(b)["sha256"]==expected,"source expected digest");return b
 root=pathlib.Path(A["source82"][MR]["path"]).parent
 runtime,units,summary=m.check_sources(json.loads(after[MR]),root,bind)
 need(len(units)==summary["units_planned"]==64,"complete original64 source check")
 runtime_rows=[p for p in after if pathlib.Path(p).name=="runtime.hepta"]
 need(len(runtime_rows)==1 and runtime==after[runtime_rows[0]],"complete runtime envelope")
 source_variant=q["source_variant"];authority_kind=q["cold_authority_kind"];overlay_fact=None
 R=json.loads(read(q["cold_report"]));J=json.loads(read(R["original65"]))
 need(R["status"]==q["cold_report_status"] and R["source_index"]==q["cold_source_index"] and R["native"]==q["native"],"exact actual cold report endpoint")
 local_cold_fact=None
 if authority_kind=="legacy_h_six":
  authority_raw=read(q["cold_authority"]);AA=json.loads(authority_raw)
  for key in q["cold_authority_path"]:AA=AA[key]
  ss={n:read(e)for n,e in AA["six"].items()}
  need(set(ss)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"all six original cold files")
  if "whole_six_utf8"in AA:need(all(ss[n]==AA["whole_six_utf8"][n].encode()for n in ss),"whole cold inline six custody")
  ee=json.loads(ss["exit.json"]);ww=json.loads(ss["exit.witness.json"]);rr=json.loads(ss["request.json"])
  for v in(ee,ww,rr):need(v["job_id"]==AA["job_id"] and v["launch_nonce"]==AA["nonce"],"actual job and nonce")
  need(ee["exit_code"]==0 and ee["output_complete"] and ee["output_durable"] and not ee["timed_out"] and not ee["cancelled"] and not ss["stderr.log"],"actual cold full0")
  need(ww["exit_sha256"]==pin(ss["exit.json"])["sha256"] and ss["stdin.bin"]==read(q["cold_request"]),"original stdin and exit witness")
  need(rr["executable"]==q["cold_original_executable"] and rr["args"]==q["cold_original_args"] and rr["cwd"]==q["cold_original_cwd"],"original cold argv/cwd")
  need(rr["timeout_seconds"]==600 and rr["memory_max_bytes"]==4294967296 and rr["cpu_quota_percent"] is None and rr["env"]=={} and rr["nice"]==0,"original cold resources")
  need(json.loads(ss["stdout.log"].splitlines()[-1])["report"]==q["cold_report"],"whole cold stdout report")
 else:
  oc=q["cold_operator"]
  need(q["cold_authority_path"]==[]and q["cold_authority"]==oc["receipt"],"direct genuine operator receipt, no fabricated H nesting")
  vb=read(oc["verifier"]);need(pin(vb)=={"bytes":11863,"sha256":"16ae899dc52e4c579cdd8ac5dd42b9cb58e8fa6221b85cd9026b6622c1aaacd0"},"fixed complete operator verifier")
  ov=types.ModuleType("complete_actual_local_cold");ov.__file__=oc["verifier"]["path"]
  exec(compile(vb,ov.__file__,"exec"),ov.__dict__)
  actual=json.loads(read(oc["receipt"]))
  expected=dict(task_kind="cold",timeout_seconds=600,memory_max_bytes=4294967296,
   command=[q["cold_original_executable"],*q["cold_original_args"]],cwd=q["cold_original_cwd"],env={},
   controller=oc["controller"],interpreter=oc["interpreter"],execution_mode="code",original_launch=oc["original_launch"],
   stdin=actual["stdin"],exit_code=0,unit=oc["unit"])
  local_cold_fact=ov.verify(read,dict(receipt=oc["receipt"],observer=oc["observer"]),expected)
  need(read(actual["stdin"])==read(q["cold_request"]),"whole actual cold stdin matches original controller request")
  stdout=read(actual["stdout"]);stderr=read(actual["stderr"])
  need(not stderr and json.loads(stdout.splitlines()[-1])["report"]==q["cold_report"],"complete genuine cold stdout/stderr")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY" and J["objects_reused"] is False and J["all_inputs_unchanged"] and J["limits"]==m.LIMITS and len(J["units"])==64 and len(J["processes"])==65,"original64+link complete")
 need(J["compiler_sha256"]==m.COMPILER and J["linker_sha256"]==m.LINKER and J["stack_inspector_sha256"]==m.INSPECTOR,"original compiler/linker/inspector")
 inspector_entry=A["source82"]["tools/stack_budget/inspect_stack.py"];ib=read(inspector_entry)
 need(pin(ib)["sha256"]==m.INSPECTOR,"fixed stack inspector")
 inspector=types.ModuleType("original_stack_inspector");exec(compile(ib,inspector_entry["path"],"exec"),inspector.__dict__)
 cr=pathlib.Path(R["original65"]["path"]).parent;objects=[];views=[]
 for (entry,raw,parsed),row,process in zip(units,J["units"],J["processes"][:64]):
  name=entry["name"];need(row["name"]==process["name"]==name and row["source_sha256"]==pin(raw)["sha256"],"unit source identity")
  ob=read({"path":str(cr/(name+".o")),"bytes":row["object_bytes"],"sha256":row["object_sha256"]});objects.append(ob)
  need(process["input_bytes"]==len(raw) and process["input_sha256"]==pin(raw)["sha256"] and process["stdout_bytes"]==len(ob) and process["stdout_sha256"]==pin(ob)["sha256"],"complete compilation input/output")
  need(len(ob)<=m.LIMITS["object_bytes"] and ob[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",ob,16)[0]==1,"relocatable ELF")
  views.append(inspector.inspect(raw,ob))
 for process in J["processes"]:
  need(process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and not process.get("timed_out",False) and process["stderr_bytes"]==0,"all65 actual processes full0")
  read({"path":str(cr/(process["name"]+".stderr")),"bytes":0,"sha256":hashlib.sha256(b"").hexdigest()})
 budget=inspector.longest(views)
 need({k:v for k,v in budget.items()if k!="per_function_path_bytes"}==J["stack"] and budget["maximum_path_bytes"]<=m.LIMITS["stack_path_bytes"],"all original stack paths")
 frame=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects);lp=J["processes"][-1]
 need(len(frame)<=m.LIMITS["link_bytes"] and lp["input_bytes"]==len(frame) and lp["input_sha256"]==pin(frame)["sha256"],"complete original link request")
 need(read({"path":str(cr/"link.request.bin"),**pin(frame)})==frame,"actual link request bytes")
 native=read(q["native"])
 need(len(native)<=m.LIMITS["image_bytes"] and native[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",native,16)[0]==2,"native ELF and image limit")
 need(pin(native)=={"bytes":J["native_bytes"],"sha256":J["native_sha256"]} and lp["stdout_bytes"]==len(native) and lp["stdout_sha256"]==pin(native)["sha256"],"same native linked output")
 fact={"status":"PASS_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY","source_index":q["source_index"],"cold_source_index":q["cold_source_index"],"native":q["native"],"cold_report":q["cold_report"],"cold_authority":q["cold_authority"],"cold_job_id":AA["job_id"]if authority_kind=="legacy_h_six"else None,"cold_nonce":AA["nonce"]if authority_kind=="legacy_h_six"else None,"source82_and_both14_full_read":True,"all65_record_bytes_checked":True,"all_stack_paths_recomputed":True,"all14limits":m.LIMITS,"source_check":summary,"explicit_client_overlay":overlay_fact,"native_executed_by_binding":False,"new318_qualification":None,"prior318_qualification_inherited":False}
 fact.update(source_variant=source_variant,generic_source_chain=generic_fact,cold_authority_kind=authority_kind,genuine_local_cold_record=local_cold_fact)
 return A,fact


def verify_post_case397400(read,q):
 need(q["schema"]=="r47.half-complex-original318-source-cold-endpoint.v5","explicit post-census endpoint schema")
 need(q["source_variant"]=="final_generic_leaf_capacity_census_case397400"and q["cold_authority_kind"]=="local_operator_v1","explicit corrected census after leaf/capacity chain")
 need(q["status"]=="FROZEN_ACTUAL_SOURCE_COLD_NOT_318","actual endpoint frozen without318")
 chain=q["post_case397400_chain"];b=read(chain["module"])
 need(pin(b)=={"bytes":9736,"sha256":"4426ee373cc65f90058856607937a2199e342906e65e056c2c9cd596a33fb004"},"fixed whole corrected source/fresh cold reader")
 cm=types.ModuleType("_post_case397400_actual_source_cold");cm.__file__=chain["module"]["path"]
 exec(compile(b,cm.__file__,"exec"),cm.__dict__)
 cq=json.loads(read(chain["request"]))
 need(cq["source_index"]==q["source_index"]==q["cold_source_index"]and cq["native"]==q["native"]and cq["cold_report"]==q["cold_report"],"same current complete source and cold")
 need(cq["cold_authority"]==dict(receipt=q["cold_operator"]["receipt"],observer=q["cold_operator"]["observer"]),"same actual original65 authority")
 m,A,generic_fact=cm.verify(read,cq)
 need(A==json.loads(read(q["source_index"]))and A["limits"]==m.LIMITS==LIMITS,"complete current endpoint and original14")
 need(A["schema"]==cq["source_schema"]and pin(read(q["source_index"]))!={"bytes":38636,"sha256":"0d7b2fdbc62fa13893b07bce6532a82c2c89261f545cc40e9693d0a176d98eb6"},"explicit new corrected source, not old 8e130 source")
 need(q["client_overlay"]is None,"no unverified later client overlay")
 after={p:read(e)for p,e in A["source82"].items()}
 need(len(after)==82 and pin(after[BP])==BUILDER,"all82 and original complete builder")
 for key in("client14","canonical_client14"):
  need(len(A[key])==14,"complete two client14")
  for e in A[key].values():read(e)
 frontend={"client14":{"bytes":188927,"sha256":"00b69d5e0d4f3d57537eff75857c7075bb783aa2de9906b3f33f8baa494f5618"},"canonical_client14":{"bytes":136789,"sha256":"f658ddd0cad06fc924f87d41f4ac8591a3abc9d150308c081c5e0d0620ae0e2c"}}
 for key,p in frontend.items():need(pin(read(A[key]["heptatorch/_tensor.py"]))==p,"complete same final frontend")
 need(pin(read(q["product_spec"]))=={"bytes":500403,"sha256":"e1dc5fa8a5557b891d7d35c6bd8821102d0504dce7d044669860c4d11f5315fb"},"unchanged original complex contract")
 need(generic_fact["source"]["parent_source"]["parent_source"]["capacity_layer"]and generic_fact["source"]["parent_source"]["parent_source"]["leaf_layer"]and generic_fact["source"]["parent_source"]["parent_source"]["restored_original_generic_contract"]and generic_fact["source"]["parent_source"]["correction"]and generic_fact["source"]["correction"],"complete case397400 and census correction inverses and original capacity/leaf/generic predicates")
 for name,expected in(("compiler",m.COMPILER),("linker",m.LINKER)):
  need(q["tools"][name]==cq[name]and pin(read(q["tools"][name]))["sha256"]==expected,"same complete original tool")
 def bind(path,expected=None):
  rows=[e for e in A["source82"].values()if e["path"]==str(path)]
  need(len(rows)==1,"unique bound source path");b=read(rows[0])
  need(expected is None or pin(b)["sha256"]==expected,"source expected digest");return b
 root=pathlib.Path(A["source82"][MR]["path"]).parent
 runtime,units,summary=m.check_sources(json.loads(after[MR]),root,bind)
 need(len(units)==summary["units_planned"]==64,"complete original64 source check")
 runtime_rows=[p for p in after if pathlib.Path(p).name=="runtime.hepta"]
 need(len(runtime_rows)==1 and runtime==after[runtime_rows[0]],"complete runtime envelope")
 source_variant=q["source_variant"];authority_kind=q["cold_authority_kind"];overlay_fact=None
 R=json.loads(read(q["cold_report"]));J=json.loads(read(R["original65"]))
 need(R["status"]==q["cold_report_status"] and R["source_index"]==q["cold_source_index"] and R["native"]==q["native"],"exact actual cold report endpoint")
 local_cold_fact=None
 if authority_kind=="legacy_h_six":
  authority_raw=read(q["cold_authority"]);AA=json.loads(authority_raw)
  for key in q["cold_authority_path"]:AA=AA[key]
  ss={n:read(e)for n,e in AA["six"].items()}
  need(set(ss)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"all six original cold files")
  if "whole_six_utf8"in AA:need(all(ss[n]==AA["whole_six_utf8"][n].encode()for n in ss),"whole cold inline six custody")
  ee=json.loads(ss["exit.json"]);ww=json.loads(ss["exit.witness.json"]);rr=json.loads(ss["request.json"])
  for v in(ee,ww,rr):need(v["job_id"]==AA["job_id"] and v["launch_nonce"]==AA["nonce"],"actual job and nonce")
  need(ee["exit_code"]==0 and ee["output_complete"] and ee["output_durable"] and not ee["timed_out"] and not ee["cancelled"] and not ss["stderr.log"],"actual cold full0")
  need(ww["exit_sha256"]==pin(ss["exit.json"])["sha256"] and ss["stdin.bin"]==read(q["cold_request"]),"original stdin and exit witness")
  need(rr["executable"]==q["cold_original_executable"] and rr["args"]==q["cold_original_args"] and rr["cwd"]==q["cold_original_cwd"],"original cold argv/cwd")
  need(rr["timeout_seconds"]==600 and rr["memory_max_bytes"]==4294967296 and rr["cpu_quota_percent"] is None and rr["env"]=={} and rr["nice"]==0,"original cold resources")
  need(json.loads(ss["stdout.log"].splitlines()[-1])["report"]==q["cold_report"],"whole cold stdout report")
 else:
  oc=q["cold_operator"]
  need(q["cold_authority_path"]==[]and q["cold_authority"]==oc["receipt"],"direct genuine operator receipt, no fabricated H nesting")
  vb=read(oc["verifier"]);need(pin(vb)=={"bytes":11863,"sha256":"16ae899dc52e4c579cdd8ac5dd42b9cb58e8fa6221b85cd9026b6622c1aaacd0"},"fixed complete operator verifier")
  ov=types.ModuleType("complete_actual_local_cold");ov.__file__=oc["verifier"]["path"]
  exec(compile(vb,ov.__file__,"exec"),ov.__dict__)
  actual=json.loads(read(oc["receipt"]))
  expected=dict(task_kind="cold",timeout_seconds=600,memory_max_bytes=4294967296,
   command=[q["cold_original_executable"],*q["cold_original_args"]],cwd=q["cold_original_cwd"],env={},
   controller=oc["controller"],interpreter=oc["interpreter"],execution_mode="code",original_launch=oc["original_launch"],
   stdin=actual["stdin"],exit_code=0,unit=oc["unit"])
  local_cold_fact=ov.verify(read,dict(receipt=oc["receipt"],observer=oc["observer"]),expected)
  need(read(actual["stdin"])==read(q["cold_request"]),"whole actual cold stdin matches original controller request")
  stdout=read(actual["stdout"]);stderr=read(actual["stderr"])
  need(not stderr and json.loads(stdout.splitlines()[-1])["report"]==q["cold_report"],"complete genuine cold stdout/stderr")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY" and J["objects_reused"] is False and J["all_inputs_unchanged"] and J["limits"]==m.LIMITS and len(J["units"])==64 and len(J["processes"])==65,"original64+link complete")
 need(J["compiler_sha256"]==m.COMPILER and J["linker_sha256"]==m.LINKER and J["stack_inspector_sha256"]==m.INSPECTOR,"original compiler/linker/inspector")
 inspector_entry=A["source82"]["tools/stack_budget/inspect_stack.py"];ib=read(inspector_entry)
 need(pin(ib)["sha256"]==m.INSPECTOR,"fixed stack inspector")
 inspector=types.ModuleType("original_stack_inspector");exec(compile(ib,inspector_entry["path"],"exec"),inspector.__dict__)
 cr=pathlib.Path(R["original65"]["path"]).parent;objects=[];views=[]
 for (entry,raw,parsed),row,process in zip(units,J["units"],J["processes"][:64]):
  name=entry["name"];need(row["name"]==process["name"]==name and row["source_sha256"]==pin(raw)["sha256"],"unit source identity")
  ob=read({"path":str(cr/(name+".o")),"bytes":row["object_bytes"],"sha256":row["object_sha256"]});objects.append(ob)
  need(process["input_bytes"]==len(raw) and process["input_sha256"]==pin(raw)["sha256"] and process["stdout_bytes"]==len(ob) and process["stdout_sha256"]==pin(ob)["sha256"],"complete compilation input/output")
  need(len(ob)<=m.LIMITS["object_bytes"] and ob[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",ob,16)[0]==1,"relocatable ELF")
  views.append(inspector.inspect(raw,ob))
 for process in J["processes"]:
  need(process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and not process.get("timed_out",False) and process["stderr_bytes"]==0,"all65 actual processes full0")
  read({"path":str(cr/(process["name"]+".stderr")),"bytes":0,"sha256":hashlib.sha256(b"").hexdigest()})
 budget=inspector.longest(views)
 need({k:v for k,v in budget.items()if k!="per_function_path_bytes"}==J["stack"] and budget["maximum_path_bytes"]<=m.LIMITS["stack_path_bytes"],"all original stack paths")
 frame=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects);lp=J["processes"][-1]
 need(len(frame)<=m.LIMITS["link_bytes"] and lp["input_bytes"]==len(frame) and lp["input_sha256"]==pin(frame)["sha256"],"complete original link request")
 need(read({"path":str(cr/"link.request.bin"),**pin(frame)})==frame,"actual link request bytes")
 native=read(q["native"])
 need(len(native)<=m.LIMITS["image_bytes"] and native[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",native,16)[0]==2,"native ELF and image limit")
 need(pin(native)=={"bytes":J["native_bytes"],"sha256":J["native_sha256"]} and lp["stdout_bytes"]==len(native) and lp["stdout_sha256"]==pin(native)["sha256"],"same native linked output")
 fact={"status":"PASS_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY","source_index":q["source_index"],"cold_source_index":q["cold_source_index"],"native":q["native"],"cold_report":q["cold_report"],"cold_authority":q["cold_authority"],"cold_job_id":AA["job_id"]if authority_kind=="legacy_h_six"else None,"cold_nonce":AA["nonce"]if authority_kind=="legacy_h_six"else None,"source82_and_both14_full_read":True,"all65_record_bytes_checked":True,"all_stack_paths_recomputed":True,"all14limits":m.LIMITS,"source_check":summary,"explicit_client_overlay":overlay_fact,"native_executed_by_binding":False,"new318_qualification":None,"prior318_qualification_inherited":False}
 fact.update(source_variant=source_variant,generic_source_chain=generic_fact,cold_authority_kind=authority_kind,genuine_local_cold_record=local_cold_fact)
 return A,fact


def verify_composed_half_backward_fill_query(read,q):
 need(q["schema"]=="r47.half-complex-original318-source-cold-endpoint.v6","explicit post-census endpoint schema")
 need(q["source_variant"]=="final_generic_leaf_capacity_census_case397400_half_backward_fill_query"and q["cold_authority_kind"]=="local_operator_v1","explicit corrected census after leaf/capacity chain")
 need(q["status"]=="FROZEN_ACTUAL_SOURCE_COLD_NOT_318","actual endpoint frozen without318")
 chain=q["composed_half_chain"];b=read(chain["module"])
 need(pin(b)=={"bytes":10175,"sha256":"272ad3e8a2d83b34e4c24de8bbd3b2940e2baf26ceb5960a69d0686b4b3d207a"},"fixed whole corrected source/fresh cold reader")
 cm=types.ModuleType("_composed_half_backward_fill_query_actual_source_cold");cm.__file__=chain["module"]["path"]
 exec(compile(b,cm.__file__,"exec"),cm.__dict__)
 cq=json.loads(read(chain["request"]))
 need(cq["source_index"]==q["source_index"]==q["cold_source_index"]and cq["native"]==q["native"]and cq["cold_report"]==q["cold_report"],"same current complete source and cold")
 need(cq["cold_authority"]==dict(receipt=q["cold_operator"]["receipt"],observer=q["cold_operator"]["observer"]),"same actual original65 authority")
 m,A,generic_fact=cm.verify(read,cq)
 need(A==json.loads(read(q["source_index"]))and A["limits"]==m.LIMITS==LIMITS,"complete current endpoint and original14")
 need(A["schema"]==cq["source_schema"]=="r47.composed-half-backward-fill-query-source.v1","explicit complete composed source and two-client endpoint")
 need(q["client_overlay"]is None,"no unverified later client overlay")
 after={p:read(e)for p,e in A["source82"].items()}
 need(len(after)==82 and pin(after[BP])==BUILDER,"all82 and original complete builder")
 for key in("client14","canonical_client14"):
  need(len(A[key])==14,"complete two client14")
  for e in A[key].values():read(e)
 frontend={"client14":{"bytes":189385,"sha256":"779145a86aae05028cffadba152e332d816a6cd7593088370f5270526734459e"},"canonical_client14":{"bytes":137247,"sha256":"d76710417f79842dcc8ebdfea36aa554caa61c1629be699e5a65fa50731309c7"}}
 for key,p in frontend.items():need(pin(read(A[key]["heptatorch/_tensor.py"]))==p,"complete same final frontend")
 need(pin(read(q["product_spec"]))=={"bytes":500403,"sha256":"e1dc5fa8a5557b891d7d35c6bd8821102d0504dce7d044669860c4d11f5315fb"},"unchanged original complex contract")
 parent_fact=generic_fact["source"]["parent_source"];correction=generic_fact["source"]["correction"]
 need(parent_fact["parent_source"]["parent_source"]["capacity_layer"]and parent_fact["parent_source"]["parent_source"]["leaf_layer"]and parent_fact["parent_source"]["parent_source"]["restored_original_generic_contract"]and parent_fact["parent_source"]["correction"]and parent_fact["correction"],"preserved complete case397400/census/capacity/leaf/generic predicates")
 need(correction["whole110_forward_inverse"]is True and correction["client_transform"]["whole_four_method_inverse"]is True and correction["client_transform"]["unchanged_members"]==26,"new complete source/client correction and explicit warning method inverse")
 for name,expected in(("compiler",m.COMPILER),("linker",m.LINKER)):
  need(q["tools"][name]==cq[name]and pin(read(q["tools"][name]))["sha256"]==expected,"same complete original tool")
 def bind(path,expected=None):
  rows=[e for e in A["source82"].values()if e["path"]==str(path)]
  need(len(rows)==1,"unique bound source path");b=read(rows[0])
  need(expected is None or pin(b)["sha256"]==expected,"source expected digest");return b
 root=pathlib.Path(A["source82"][MR]["path"]).parent
 runtime,units,summary=m.check_sources(json.loads(after[MR]),root,bind)
 need(len(units)==summary["units_planned"]==64,"complete original64 source check")
 runtime_rows=[p for p in after if pathlib.Path(p).name=="runtime.hepta"]
 need(len(runtime_rows)==1 and runtime==after[runtime_rows[0]],"complete runtime envelope")
 source_variant=q["source_variant"];authority_kind=q["cold_authority_kind"];overlay_fact=None
 R=json.loads(read(q["cold_report"]));J=json.loads(read(R["original65"]))
 need(R["status"]==q["cold_report_status"] and R["source_index"]==q["cold_source_index"] and R["native"]==q["native"],"exact actual cold report endpoint")
 local_cold_fact=None
 if authority_kind=="legacy_h_six":
  authority_raw=read(q["cold_authority"]);AA=json.loads(authority_raw)
  for key in q["cold_authority_path"]:AA=AA[key]
  ss={n:read(e)for n,e in AA["six"].items()}
  need(set(ss)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"all six original cold files")
  if "whole_six_utf8"in AA:need(all(ss[n]==AA["whole_six_utf8"][n].encode()for n in ss),"whole cold inline six custody")
  ee=json.loads(ss["exit.json"]);ww=json.loads(ss["exit.witness.json"]);rr=json.loads(ss["request.json"])
  for v in(ee,ww,rr):need(v["job_id"]==AA["job_id"] and v["launch_nonce"]==AA["nonce"],"actual job and nonce")
  need(ee["exit_code"]==0 and ee["output_complete"] and ee["output_durable"] and not ee["timed_out"] and not ee["cancelled"] and not ss["stderr.log"],"actual cold full0")
  need(ww["exit_sha256"]==pin(ss["exit.json"])["sha256"] and ss["stdin.bin"]==read(q["cold_request"]),"original stdin and exit witness")
  need(rr["executable"]==q["cold_original_executable"] and rr["args"]==q["cold_original_args"] and rr["cwd"]==q["cold_original_cwd"],"original cold argv/cwd")
  need(rr["timeout_seconds"]==600 and rr["memory_max_bytes"]==4294967296 and rr["cpu_quota_percent"] is None and rr["env"]=={} and rr["nice"]==0,"original cold resources")
  need(json.loads(ss["stdout.log"].splitlines()[-1])["report"]==q["cold_report"],"whole cold stdout report")
 else:
  oc=q["cold_operator"]
  need(q["cold_authority_path"]==[]and q["cold_authority"]==oc["receipt"],"direct genuine operator receipt, no fabricated H nesting")
  vb=read(oc["verifier"]);need(pin(vb)=={"bytes":11863,"sha256":"16ae899dc52e4c579cdd8ac5dd42b9cb58e8fa6221b85cd9026b6622c1aaacd0"},"fixed complete operator verifier")
  ov=types.ModuleType("complete_actual_local_cold");ov.__file__=oc["verifier"]["path"]
  exec(compile(vb,ov.__file__,"exec"),ov.__dict__)
  actual=json.loads(read(oc["receipt"]))
  expected=dict(task_kind="cold",timeout_seconds=600,memory_max_bytes=4294967296,
   command=[q["cold_original_executable"],*q["cold_original_args"]],cwd=q["cold_original_cwd"],env={},
   controller=oc["controller"],interpreter=oc["interpreter"],execution_mode="code",original_launch=oc["original_launch"],
   stdin=actual["stdin"],exit_code=0,unit=oc["unit"])
  local_cold_fact=ov.verify(read,dict(receipt=oc["receipt"],observer=oc["observer"]),expected)
  need(read(actual["stdin"])==read(q["cold_request"]),"whole actual cold stdin matches original controller request")
  stdout=read(actual["stdout"]);stderr=read(actual["stderr"])
  need(not stderr and json.loads(stdout.splitlines()[-1])["report"]==q["cold_report"],"complete genuine cold stdout/stderr")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY" and J["objects_reused"] is False and J["all_inputs_unchanged"] and J["limits"]==m.LIMITS and len(J["units"])==64 and len(J["processes"])==65,"original64+link complete")
 need(J["compiler_sha256"]==m.COMPILER and J["linker_sha256"]==m.LINKER and J["stack_inspector_sha256"]==m.INSPECTOR,"original compiler/linker/inspector")
 inspector_entry=A["source82"]["tools/stack_budget/inspect_stack.py"];ib=read(inspector_entry)
 need(pin(ib)["sha256"]==m.INSPECTOR,"fixed stack inspector")
 inspector=types.ModuleType("original_stack_inspector");exec(compile(ib,inspector_entry["path"],"exec"),inspector.__dict__)
 cr=pathlib.Path(R["original65"]["path"]).parent;objects=[];views=[]
 for (entry,raw,parsed),row,process in zip(units,J["units"],J["processes"][:64]):
  name=entry["name"];need(row["name"]==process["name"]==name and row["source_sha256"]==pin(raw)["sha256"],"unit source identity")
  ob=read({"path":str(cr/(name+".o")),"bytes":row["object_bytes"],"sha256":row["object_sha256"]});objects.append(ob)
  need(process["input_bytes"]==len(raw) and process["input_sha256"]==pin(raw)["sha256"] and process["stdout_bytes"]==len(ob) and process["stdout_sha256"]==pin(ob)["sha256"],"complete compilation input/output")
  need(len(ob)<=m.LIMITS["object_bytes"] and ob[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",ob,16)[0]==1,"relocatable ELF")
  views.append(inspector.inspect(raw,ob))
 for process in J["processes"]:
  need(process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and not process.get("timed_out",False) and process["stderr_bytes"]==0,"all65 actual processes full0")
  read({"path":str(cr/(process["name"]+".stderr")),"bytes":0,"sha256":hashlib.sha256(b"").hexdigest()})
 budget=inspector.longest(views)
 need({k:v for k,v in budget.items()if k!="per_function_path_bytes"}==J["stack"] and budget["maximum_path_bytes"]<=m.LIMITS["stack_path_bytes"],"all original stack paths")
 frame=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects);lp=J["processes"][-1]
 need(len(frame)<=m.LIMITS["link_bytes"] and lp["input_bytes"]==len(frame) and lp["input_sha256"]==pin(frame)["sha256"],"complete original link request")
 need(read({"path":str(cr/"link.request.bin"),**pin(frame)})==frame,"actual link request bytes")
 native=read(q["native"])
 need(len(native)<=m.LIMITS["image_bytes"] and native[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",native,16)[0]==2,"native ELF and image limit")
 need(pin(native)=={"bytes":J["native_bytes"],"sha256":J["native_sha256"]} and lp["stdout_bytes"]==len(native) and lp["stdout_sha256"]==pin(native)["sha256"],"same native linked output")
 fact={"status":"PASS_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY","source_index":q["source_index"],"cold_source_index":q["cold_source_index"],"native":q["native"],"cold_report":q["cold_report"],"cold_authority":q["cold_authority"],"cold_job_id":AA["job_id"]if authority_kind=="legacy_h_six"else None,"cold_nonce":AA["nonce"]if authority_kind=="legacy_h_six"else None,"source82_and_both14_full_read":True,"all65_record_bytes_checked":True,"all_stack_paths_recomputed":True,"all14limits":m.LIMITS,"source_check":summary,"explicit_client_overlay":overlay_fact,"native_executed_by_binding":False,"new318_qualification":None,"prior318_qualification_inherited":False}
 fact.update(source_variant=source_variant,generic_source_chain=generic_fact,cold_authority_kind=authority_kind,genuine_local_cold_record=local_cold_fact)
 return A,fact


def verify_composed_half_query_unique_ssa(read,q):
 need(q["schema"]=="r47.half-complex-original318-source-cold-endpoint.v7","explicit post-census endpoint schema")
 need(q["source_variant"]=="final_generic_leaf_capacity_census_case397400_half_backward_fill_query_unique_ssa"and q["cold_authority_kind"]=="local_operator_v1","explicit corrected census after leaf/capacity chain")
 need(q["status"]=="FROZEN_ACTUAL_SOURCE_COLD_NOT_318","actual endpoint frozen without318")
 chain=q["composed_half_chain"];b=read(chain["module"])
 need(pin(b)=={"bytes":9989,"sha256":"8339a4594d154e90fe74f5b707e3ab3acff45d65ffe4d8d94db4c565b6fa94cf"},"fixed whole corrected source/fresh cold reader")
 cm=types.ModuleType("_composed_half_query_unique_ssa_actual_source_cold");cm.__file__=chain["module"]["path"]
 exec(compile(b,cm.__file__,"exec"),cm.__dict__)
 cq=json.loads(read(chain["request"]))
 need(cq["source_index"]==q["source_index"]==q["cold_source_index"]and cq["native"]==q["native"]and cq["cold_report"]==q["cold_report"],"same current complete source and cold")
 need(cq["cold_authority"]==dict(receipt=q["cold_operator"]["receipt"],observer=q["cold_operator"]["observer"]),"same actual original65 authority")
 m,A,generic_fact=cm.verify(read,cq)
 need(A==json.loads(read(q["source_index"]))and A["limits"]==m.LIMITS==LIMITS,"complete current endpoint and original14")
 need(A["schema"]==cq["source_schema"]=="r47.composed-half-query-unique-ssa-source.v1","explicit complete composed source and two-client endpoint")
 need(q["client_overlay"]is None,"no unverified later client overlay")
 after={p:read(e)for p,e in A["source82"].items()}
 need(len(after)==82 and pin(after[BP])==BUILDER,"all82 and original complete builder")
 for key in("client14","canonical_client14"):
  need(len(A[key])==14,"complete two client14")
  for e in A[key].values():read(e)
 frontend={"client14":{"bytes":189385,"sha256":"779145a86aae05028cffadba152e332d816a6cd7593088370f5270526734459e"},"canonical_client14":{"bytes":137247,"sha256":"d76710417f79842dcc8ebdfea36aa554caa61c1629be699e5a65fa50731309c7"}}
 for key,p in frontend.items():need(pin(read(A[key]["heptatorch/_tensor.py"]))==p,"complete same final frontend")
 need(pin(read(q["product_spec"]))=={"bytes":500403,"sha256":"e1dc5fa8a5557b891d7d35c6bd8821102d0504dce7d044669860c4d11f5315fb"},"unchanged original complex contract")
 ssa_source=generic_fact["source"];ssa_correction=ssa_source["correction"]
 need(ssa_source["status"]=="PASS_RECORDED_COMPOSED_HALF_BACKWARD_FILL_QUERY_SSA_SOURCE_ONLY","explicit current SSA source record")
 need(ssa_correction["status"]=="PASS_EXACT_SSA_SOURCE_REPAIR_RECORDS_ONLY"and ssa_correction["whole110_forward_inverse"]is True and ssa_correction["all28_clients_unchanged"]is True and ssa_correction["all_function_declarations_unique"]is True,"complete SSA correction/unchanged frontend/unique native declarations")
 need(ssa_correction["aggregate_functions"]==4455 and ssa_correction["unit_function_instances"]==4483 and ssa_correction["unchanged_other_functions"]==4454,"all actual function declarations checked")
 need(ssa_correction["source_index"]==q["source_index"]and {k:ssa_correction["parent_index"][k]for k in("bytes","sha256")}=={"bytes":38870,"sha256":"8c3bd408437fe67d37460dbdda74be4b3c4cff4e46b176f1683b03f753f8c8af"},"exact adjacent source identity")
 composed_source=ssa_source["parent_source"]
 need(composed_source["source_index"]==ssa_correction["parent_index"]and composed_source["status"]=="PASS_RECORDED_COMPOSED_HALF_BACKWARD_FILL_QUERY_SOURCE_ONLY","complete preceding composed source record")
 parent_fact=composed_source["parent_source"];correction=composed_source["correction"]
 need(parent_fact["parent_source"]["parent_source"]["capacity_layer"]and parent_fact["parent_source"]["parent_source"]["leaf_layer"]and parent_fact["parent_source"]["parent_source"]["restored_original_generic_contract"]and parent_fact["parent_source"]["correction"]and parent_fact["correction"],"preserved complete case397400/census/capacity/leaf/generic predicates")
 need(correction["whole110_forward_inverse"]is True and correction["client_transform"]["whole_four_method_inverse"]is True and correction["client_transform"]["unchanged_members"]==26,"new complete source/client correction and explicit warning method inverse")
 for name,expected in(("compiler",m.COMPILER),("linker",m.LINKER)):
  need(q["tools"][name]==cq[name]and pin(read(q["tools"][name]))["sha256"]==expected,"same complete original tool")
 def bind(path,expected=None):
  rows=[e for e in A["source82"].values()if e["path"]==str(path)]
  need(len(rows)==1,"unique bound source path");b=read(rows[0])
  need(expected is None or pin(b)["sha256"]==expected,"source expected digest");return b
 root=pathlib.Path(A["source82"][MR]["path"]).parent
 runtime,units,summary=m.check_sources(json.loads(after[MR]),root,bind)
 need(len(units)==summary["units_planned"]==64,"complete original64 source check")
 runtime_rows=[p for p in after if pathlib.Path(p).name=="runtime.hepta"]
 need(len(runtime_rows)==1 and runtime==after[runtime_rows[0]],"complete runtime envelope")
 source_variant=q["source_variant"];authority_kind=q["cold_authority_kind"];overlay_fact=None
 R=json.loads(read(q["cold_report"]));J=json.loads(read(R["original65"]))
 need(R["status"]==q["cold_report_status"] and R["source_index"]==q["cold_source_index"] and R["native"]==q["native"],"exact actual cold report endpoint")
 local_cold_fact=None
 if authority_kind=="legacy_h_six":
  authority_raw=read(q["cold_authority"]);AA=json.loads(authority_raw)
  for key in q["cold_authority_path"]:AA=AA[key]
  ss={n:read(e)for n,e in AA["six"].items()}
  need(set(ss)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"all six original cold files")
  if "whole_six_utf8"in AA:need(all(ss[n]==AA["whole_six_utf8"][n].encode()for n in ss),"whole cold inline six custody")
  ee=json.loads(ss["exit.json"]);ww=json.loads(ss["exit.witness.json"]);rr=json.loads(ss["request.json"])
  for v in(ee,ww,rr):need(v["job_id"]==AA["job_id"] and v["launch_nonce"]==AA["nonce"],"actual job and nonce")
  need(ee["exit_code"]==0 and ee["output_complete"] and ee["output_durable"] and not ee["timed_out"] and not ee["cancelled"] and not ss["stderr.log"],"actual cold full0")
  need(ww["exit_sha256"]==pin(ss["exit.json"])["sha256"] and ss["stdin.bin"]==read(q["cold_request"]),"original stdin and exit witness")
  need(rr["executable"]==q["cold_original_executable"] and rr["args"]==q["cold_original_args"] and rr["cwd"]==q["cold_original_cwd"],"original cold argv/cwd")
  need(rr["timeout_seconds"]==600 and rr["memory_max_bytes"]==4294967296 and rr["cpu_quota_percent"] is None and rr["env"]=={} and rr["nice"]==0,"original cold resources")
  need(json.loads(ss["stdout.log"].splitlines()[-1])["report"]==q["cold_report"],"whole cold stdout report")
 else:
  oc=q["cold_operator"]
  need(q["cold_authority_path"]==[]and q["cold_authority"]==oc["receipt"],"direct genuine operator receipt, no fabricated H nesting")
  vb=read(oc["verifier"]);need(pin(vb)=={"bytes":11863,"sha256":"16ae899dc52e4c579cdd8ac5dd42b9cb58e8fa6221b85cd9026b6622c1aaacd0"},"fixed complete operator verifier")
  ov=types.ModuleType("complete_actual_local_cold");ov.__file__=oc["verifier"]["path"]
  exec(compile(vb,ov.__file__,"exec"),ov.__dict__)
  actual=json.loads(read(oc["receipt"]))
  expected=dict(task_kind="cold",timeout_seconds=600,memory_max_bytes=4294967296,
   command=[q["cold_original_executable"],*q["cold_original_args"]],cwd=q["cold_original_cwd"],env={},
   controller=oc["controller"],interpreter=oc["interpreter"],execution_mode="code",original_launch=oc["original_launch"],
   stdin=actual["stdin"],exit_code=0,unit=oc["unit"])
  local_cold_fact=ov.verify(read,dict(receipt=oc["receipt"],observer=oc["observer"]),expected)
  need(read(actual["stdin"])==read(q["cold_request"]),"whole actual cold stdin matches original controller request")
  stdout=read(actual["stdout"]);stderr=read(actual["stderr"])
  need(not stderr and json.loads(stdout.splitlines()[-1])["report"]==q["cold_report"],"complete genuine cold stdout/stderr")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY" and J["objects_reused"] is False and J["all_inputs_unchanged"] and J["limits"]==m.LIMITS and len(J["units"])==64 and len(J["processes"])==65,"original64+link complete")
 need(J["compiler_sha256"]==m.COMPILER and J["linker_sha256"]==m.LINKER and J["stack_inspector_sha256"]==m.INSPECTOR,"original compiler/linker/inspector")
 inspector_entry=A["source82"]["tools/stack_budget/inspect_stack.py"];ib=read(inspector_entry)
 need(pin(ib)["sha256"]==m.INSPECTOR,"fixed stack inspector")
 inspector=types.ModuleType("original_stack_inspector");exec(compile(ib,inspector_entry["path"],"exec"),inspector.__dict__)
 cr=pathlib.Path(R["original65"]["path"]).parent;objects=[];views=[]
 for (entry,raw,parsed),row,process in zip(units,J["units"],J["processes"][:64]):
  name=entry["name"];need(row["name"]==process["name"]==name and row["source_sha256"]==pin(raw)["sha256"],"unit source identity")
  ob=read({"path":str(cr/(name+".o")),"bytes":row["object_bytes"],"sha256":row["object_sha256"]});objects.append(ob)
  need(process["input_bytes"]==len(raw) and process["input_sha256"]==pin(raw)["sha256"] and process["stdout_bytes"]==len(ob) and process["stdout_sha256"]==pin(ob)["sha256"],"complete compilation input/output")
  need(len(ob)<=m.LIMITS["object_bytes"] and ob[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",ob,16)[0]==1,"relocatable ELF")
  views.append(inspector.inspect(raw,ob))
 for process in J["processes"]:
  need(process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and not process.get("timed_out",False) and process["stderr_bytes"]==0,"all65 actual processes full0")
  read({"path":str(cr/(process["name"]+".stderr")),"bytes":0,"sha256":hashlib.sha256(b"").hexdigest()})
 budget=inspector.longest(views)
 need({k:v for k,v in budget.items()if k!="per_function_path_bytes"}==J["stack"] and budget["maximum_path_bytes"]<=m.LIMITS["stack_path_bytes"],"all original stack paths")
 frame=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects);lp=J["processes"][-1]
 need(len(frame)<=m.LIMITS["link_bytes"] and lp["input_bytes"]==len(frame) and lp["input_sha256"]==pin(frame)["sha256"],"complete original link request")
 need(read({"path":str(cr/"link.request.bin"),**pin(frame)})==frame,"actual link request bytes")
 native=read(q["native"])
 need(len(native)<=m.LIMITS["image_bytes"] and native[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",native,16)[0]==2,"native ELF and image limit")
 need(pin(native)=={"bytes":J["native_bytes"],"sha256":J["native_sha256"]} and lp["stdout_bytes"]==len(native) and lp["stdout_sha256"]==pin(native)["sha256"],"same native linked output")
 fact={"status":"PASS_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY","source_index":q["source_index"],"cold_source_index":q["cold_source_index"],"native":q["native"],"cold_report":q["cold_report"],"cold_authority":q["cold_authority"],"cold_job_id":AA["job_id"]if authority_kind=="legacy_h_six"else None,"cold_nonce":AA["nonce"]if authority_kind=="legacy_h_six"else None,"source82_and_both14_full_read":True,"all65_record_bytes_checked":True,"all_stack_paths_recomputed":True,"all14limits":m.LIMITS,"source_check":summary,"explicit_client_overlay":overlay_fact,"native_executed_by_binding":False,"new318_qualification":None,"prior318_qualification_inherited":False}
 fact.update(source_variant=source_variant,generic_source_chain=generic_fact,cold_authority_kind=authority_kind,genuine_local_cold_record=local_cold_fact)
 return A,fact



def verify_retained93_high196267(read,q):
 need(q["schema"]=="r47.half-complex-original318-source-cold-endpoint.v8","explicit post-census endpoint schema")
 need(q["source_variant"]=="final_generic_leaf_capacity_census_case397400_half_backward_fill_query_unique_ssa_retained93_high196267"and q["cold_authority_kind"]=="local_operator_v1","explicit corrected census after leaf/capacity chain")
 need(q["status"]=="FROZEN_ACTUAL_SOURCE_COLD_NOT_318","actual endpoint frozen without318")
 chain=q["retained93_high196267_chain"];b=read(chain["module"])
 need(pin(b)=={"bytes":10335,"sha256":"bcca8fb3e3d4f1e71011e31992048a609a7202c30bcd2beb9c1f8d332eba4065"},"fixed whole corrected source/fresh cold reader")
 cm=types.ModuleType("_retained93_high196267_actual_source_cold");cm.__file__=chain["module"]["path"]
 exec(compile(b,cm.__file__,"exec"),cm.__dict__)
 cq=json.loads(read(chain["request"]))
 need(cq["source_index"]==q["source_index"]==q["cold_source_index"]and cq["native"]==q["native"]and cq["cold_report"]==q["cold_report"],"same current complete source and cold")
 need(cq["cold_authority"]==dict(receipt=q["cold_operator"]["receipt"],observer=q["cold_operator"]["observer"]),"same actual original65 authority")
 m,A,generic_fact=cm.verify(read,cq)
 need(A==json.loads(read(q["source_index"]))and A["limits"]==m.LIMITS==LIMITS,"complete current endpoint and original14")
 need(A["schema"]==cq["source_schema"]=="r47.retained93-high196-selected267.static-source-index.v1","explicit complete composed source and two-client endpoint")
 need(q["client_overlay"]is None,"no unverified later client overlay")
 after={p:read(e)for p,e in A["source82"].items()}
 need(len(after)==82 and pin(after[BP])==BUILDER,"all82 and original complete builder")
 for key in("client14","canonical_client14"):
  need(len(A[key])==14,"complete two client14")
  for e in A[key].values():read(e)
 frontend={"client14":{"heptatorch/_tensor.py":{"bytes":189530,"sha256":"891d550a6ba2d36b1ad6bde7a47a7f359ce7bf09700011977818ad9e931c1caa"},"heptatorch/_rankn.py":{"bytes":6563,"sha256":"01dc52768998f50ddadb5dc12de18f46183f0787cdbbc345502d1e10909522bf"}},"canonical_client14":{"heptatorch/_tensor.py":{"bytes":137391,"sha256":"8e3c08df798ab13ef42bb77207070bed90f2328dbffb38320b0d17b97b0ba86e"},"heptatorch/_rankn.py":{"bytes":6346,"sha256":"97ffc2b58e828c466bcc6ac6875d46db4448c5bb550adbd1cdb3cb282c823751"}}}
 for key,rows in frontend.items():
  for name,p in rows.items():need(pin(read(A[key][name]))==p,"complete exact composed final frontend")
 need(pin(read(q["product_spec"]))=={"bytes":500403,"sha256":"e1dc5fa8a5557b891d7d35c6bd8821102d0504dce7d044669860c4d11f5315fb"},"unchanged original complex contract")
 composed_current_source=generic_fact["source"];composed_correction=composed_current_source["correction"]
 need(composed_current_source["status"]=="PASS_RECORDED_RETAINED93_HIGH196267_SOURCE_ONLY","explicit final retained93 high196267 source")
 need(composed_correction["status"]=="PASS_EXACT_RETAINED93_HIGH196267_SOURCE_RECORDS_ONLY"and composed_correction["whole110_forward_inverse"]is True and composed_correction["full_source_predicates_replayed_readonly"]is True,"complete six-order source/model proof replay")
 need(composed_correction["source_index"]==q["source_index"]and composed_correction["all28_clients_unchanged"]is False and composed_correction["unchanged_client_files"]==24,"current source and explicit four-client update")
 expected_clients=[dict(group=g,path=n)for g in("canonical_client14","client14")for n in("heptatorch/_rankn.py","heptatorch/_tensor.py")]
 need(composed_correction["changed_client_files"]==expected_clients and composed_correction["all_function_declarations_unique"]is True,"all four exact frontend changes and unique declarations")
 need(composed_correction["counts_after"]==dict(functions=4456,blocks=44286,instructions=211219,external_calls=25063,unit_count=64),"exact composed source counts")
 need(composed_correction["native_ssa_counts"]==dict(parent_functions=4455,candidate_functions=4456,parent_unit_instances=4483,candidate_unit_instances=4484,parent_max=2047,candidate_max=2047),"complete original SSA checks")
 need(len(composed_correction["six_complete_source_orders"])==6 and all(x["complete82_forward_equal"]and x["complete82_inverse_equal"]for x in composed_correction["six_complete_source_orders"]),"all six complete source orders")
 ssa_source=composed_current_source["parent_source"];ssa_correction=ssa_source["correction"]
 need(ident(ssa_source["source_index"])==ident(composed_correction["parent_index"])=={"bytes":38745,"sha256":"41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0"}and read(ssa_source["source_index"])==read(composed_correction["parent_index"]),"explicit same-byte41fa parent index relocation")
 need(ssa_source["status"]=="PASS_RECORDED_COMPOSED_HALF_BACKWARD_FILL_QUERY_SSA_SOURCE_ONLY","explicit current SSA source record")
 need(ssa_correction["status"]=="PASS_EXACT_SSA_SOURCE_REPAIR_RECORDS_ONLY"and ssa_correction["whole110_forward_inverse"]is True and ssa_correction["all28_clients_unchanged"]is True and ssa_correction["all_function_declarations_unique"]is True,"complete SSA correction/unchanged frontend/unique native declarations")
 need(ssa_correction["aggregate_functions"]==4455 and ssa_correction["unit_function_instances"]==4483 and ssa_correction["unchanged_other_functions"]==4454,"all actual function declarations checked")
 need(ssa_correction["source_index"]==ssa_source["source_index"]and {k:ssa_correction["parent_index"][k]for k in("bytes","sha256")}=={"bytes":38870,"sha256":"8c3bd408437fe67d37460dbdda74be4b3c4cff4e46b176f1683b03f753f8c8af"},"exact adjacent source identity")
 composed_source=ssa_source["parent_source"]
 need(composed_source["source_index"]==ssa_correction["parent_index"]and composed_source["status"]=="PASS_RECORDED_COMPOSED_HALF_BACKWARD_FILL_QUERY_SOURCE_ONLY","complete preceding composed source record")
 parent_fact=composed_source["parent_source"];correction=composed_source["correction"]
 need(parent_fact["parent_source"]["parent_source"]["capacity_layer"]and parent_fact["parent_source"]["parent_source"]["leaf_layer"]and parent_fact["parent_source"]["parent_source"]["restored_original_generic_contract"]and parent_fact["parent_source"]["correction"]and parent_fact["correction"],"preserved complete case397400/census/capacity/leaf/generic predicates")
 need(correction["whole110_forward_inverse"]is True and correction["client_transform"]["whole_four_method_inverse"]is True and correction["client_transform"]["unchanged_members"]==26,"new complete source/client correction and explicit warning method inverse")
 for name,expected in(("compiler",m.COMPILER),("linker",m.LINKER)):
  need(q["tools"][name]==cq[name]and pin(read(q["tools"][name]))["sha256"]==expected,"same complete original tool")
 def bind(path,expected=None):
  rows=[e for e in A["source82"].values()if e["path"]==str(path)]
  need(len(rows)==1,"unique bound source path");b=read(rows[0])
  need(expected is None or pin(b)["sha256"]==expected,"source expected digest");return b
 root=pathlib.Path(A["source82"][MR]["path"]).parent
 runtime,units,summary=m.check_sources(json.loads(after[MR]),root,bind)
 need(len(units)==summary["units_planned"]==64,"complete original64 source check")
 runtime_rows=[p for p in after if pathlib.Path(p).name=="runtime.hepta"]
 need(len(runtime_rows)==1 and runtime==after[runtime_rows[0]],"complete runtime envelope")
 source_variant=q["source_variant"];authority_kind=q["cold_authority_kind"];overlay_fact=None
 R=json.loads(read(q["cold_report"]));J=json.loads(read(R["original65"]))
 need(R["status"]==q["cold_report_status"] and R["source_index"]==q["cold_source_index"] and R["native"]==q["native"],"exact actual cold report endpoint")
 local_cold_fact=None
 if authority_kind=="legacy_h_six":
  authority_raw=read(q["cold_authority"]);AA=json.loads(authority_raw)
  for key in q["cold_authority_path"]:AA=AA[key]
  ss={n:read(e)for n,e in AA["six"].items()}
  need(set(ss)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"all six original cold files")
  if "whole_six_utf8"in AA:need(all(ss[n]==AA["whole_six_utf8"][n].encode()for n in ss),"whole cold inline six custody")
  ee=json.loads(ss["exit.json"]);ww=json.loads(ss["exit.witness.json"]);rr=json.loads(ss["request.json"])
  for v in(ee,ww,rr):need(v["job_id"]==AA["job_id"] and v["launch_nonce"]==AA["nonce"],"actual job and nonce")
  need(ee["exit_code"]==0 and ee["output_complete"] and ee["output_durable"] and not ee["timed_out"] and not ee["cancelled"] and not ss["stderr.log"],"actual cold full0")
  need(ww["exit_sha256"]==pin(ss["exit.json"])["sha256"] and ss["stdin.bin"]==read(q["cold_request"]),"original stdin and exit witness")
  need(rr["executable"]==q["cold_original_executable"] and rr["args"]==q["cold_original_args"] and rr["cwd"]==q["cold_original_cwd"],"original cold argv/cwd")
  need(rr["timeout_seconds"]==600 and rr["memory_max_bytes"]==4294967296 and rr["cpu_quota_percent"] is None and rr["env"]=={} and rr["nice"]==0,"original cold resources")
  need(json.loads(ss["stdout.log"].splitlines()[-1])["report"]==q["cold_report"],"whole cold stdout report")
 else:
  oc=q["cold_operator"]
  need(q["cold_authority_path"]==[]and q["cold_authority"]==oc["receipt"],"direct genuine operator receipt, no fabricated H nesting")
  vb=read(oc["verifier"]);need(pin(vb)=={"bytes":11863,"sha256":"16ae899dc52e4c579cdd8ac5dd42b9cb58e8fa6221b85cd9026b6622c1aaacd0"},"fixed complete operator verifier")
  ov=types.ModuleType("complete_actual_local_cold");ov.__file__=oc["verifier"]["path"]
  exec(compile(vb,ov.__file__,"exec"),ov.__dict__)
  actual=json.loads(read(oc["receipt"]))
  expected=dict(task_kind="cold",timeout_seconds=600,memory_max_bytes=4294967296,
   command=[q["cold_original_executable"],*q["cold_original_args"]],cwd=q["cold_original_cwd"],env={},
   controller=oc["controller"],interpreter=oc["interpreter"],execution_mode="code",original_launch=oc["original_launch"],
   stdin=actual["stdin"],exit_code=0,unit=oc["unit"])
  local_cold_fact=ov.verify(read,dict(receipt=oc["receipt"],observer=oc["observer"]),expected)
  need(read(actual["stdin"])==read(q["cold_request"]),"whole actual cold stdin matches original controller request")
  stdout=read(actual["stdout"]);stderr=read(actual["stderr"])
  need(not stderr and json.loads(stdout.splitlines()[-1])["report"]==q["cold_report"],"complete genuine cold stdout/stderr")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY" and J["objects_reused"] is False and J["all_inputs_unchanged"] and J["limits"]==m.LIMITS and len(J["units"])==64 and len(J["processes"])==65,"original64+link complete")
 need(J["compiler_sha256"]==m.COMPILER and J["linker_sha256"]==m.LINKER and J["stack_inspector_sha256"]==m.INSPECTOR,"original compiler/linker/inspector")
 inspector_entry=A["source82"]["tools/stack_budget/inspect_stack.py"];ib=read(inspector_entry)
 need(pin(ib)["sha256"]==m.INSPECTOR,"fixed stack inspector")
 inspector=types.ModuleType("original_stack_inspector");exec(compile(ib,inspector_entry["path"],"exec"),inspector.__dict__)
 cr=pathlib.Path(R["original65"]["path"]).parent;objects=[];views=[]
 for (entry,raw,parsed),row,process in zip(units,J["units"],J["processes"][:64]):
  name=entry["name"];need(row["name"]==process["name"]==name and row["source_sha256"]==pin(raw)["sha256"],"unit source identity")
  ob=read({"path":str(cr/(name+".o")),"bytes":row["object_bytes"],"sha256":row["object_sha256"]});objects.append(ob)
  need(process["input_bytes"]==len(raw) and process["input_sha256"]==pin(raw)["sha256"] and process["stdout_bytes"]==len(ob) and process["stdout_sha256"]==pin(ob)["sha256"],"complete compilation input/output")
  need(len(ob)<=m.LIMITS["object_bytes"] and ob[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",ob,16)[0]==1,"relocatable ELF")
  views.append(inspector.inspect(raw,ob))
 for process in J["processes"]:
  need(process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and not process.get("timed_out",False) and process["stderr_bytes"]==0,"all65 actual processes full0")
  read({"path":str(cr/(process["name"]+".stderr")),"bytes":0,"sha256":hashlib.sha256(b"").hexdigest()})
 budget=inspector.longest(views)
 need({k:v for k,v in budget.items()if k!="per_function_path_bytes"}==J["stack"] and budget["maximum_path_bytes"]<=m.LIMITS["stack_path_bytes"],"all original stack paths")
 frame=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects);lp=J["processes"][-1]
 need(len(frame)<=m.LIMITS["link_bytes"] and lp["input_bytes"]==len(frame) and lp["input_sha256"]==pin(frame)["sha256"],"complete original link request")
 need(read({"path":str(cr/"link.request.bin"),**pin(frame)})==frame,"actual link request bytes")
 native=read(q["native"])
 need(len(native)<=m.LIMITS["image_bytes"] and native[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",native,16)[0]==2,"native ELF and image limit")
 need(pin(native)=={"bytes":J["native_bytes"],"sha256":J["native_sha256"]} and lp["stdout_bytes"]==len(native) and lp["stdout_sha256"]==pin(native)["sha256"],"same native linked output")
 fact={"status":"PASS_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY","source_index":q["source_index"],"cold_source_index":q["cold_source_index"],"native":q["native"],"cold_report":q["cold_report"],"cold_authority":q["cold_authority"],"cold_job_id":AA["job_id"]if authority_kind=="legacy_h_six"else None,"cold_nonce":AA["nonce"]if authority_kind=="legacy_h_six"else None,"source82_and_both14_full_read":True,"all65_record_bytes_checked":True,"all_stack_paths_recomputed":True,"all14limits":m.LIMITS,"source_check":summary,"explicit_client_overlay":overlay_fact,"native_executed_by_binding":False,"new318_qualification":None,"prior318_qualification_inherited":False}
 fact.update(source_variant=source_variant,generic_source_chain=generic_fact,cold_authority_kind=authority_kind,genuine_local_cold_record=local_cold_fact)
 return A,fact


def verify_high_half_release_original196(read,q):
 need(q["schema"]=="r47.high-half-release-original196-source-cold-endpoint.v1","explicit post-census endpoint schema")
 need(q["source_variant"]=="final_generic_leaf_capacity_census_case397400_half_backward_fill_query_unique_ssa_retained93_high196267_high_half_release"and q["cold_authority_kind"]=="local_operator_v1","explicit corrected census after leaf/capacity chain")
 need(q["status"]=="FROZEN_ACTUAL_SOURCE_COLD_NOT_196","actual endpoint frozen without318")
 chain=q["high_half_release_chain"];b=read(chain["module"])
 need(pin(b)=={"bytes":10278,"sha256":"7f2f1a47f776a246b1bdc3571781afbf0ca52d00798230028a3381b5581f60cb"},"fixed whole corrected source/fresh cold reader")
 cm=types.ModuleType("_high_half_release_actual_source_cold");cm.__file__=chain["module"]["path"]
 exec(compile(b,cm.__file__,"exec"),cm.__dict__)
 cq=json.loads(read(chain["request"]))
 need(cq["source_index"]==q["source_index"]==q["cold_source_index"]and cq["native"]==q["native"]and cq["cold_report"]==q["cold_report"],"same current complete source and cold")
 need(cq["cold_authority"]==dict(receipt=q["cold_operator"]["receipt"],observer=q["cold_operator"]["observer"]),"same actual original65 authority")
 m,A,generic_fact=cm.verify(read,cq)
 need(A==json.loads(read(q["source_index"]))and A["limits"]==m.LIMITS==LIMITS,"complete current endpoint and original14")
 need(A["schema"]==cq["source_schema"]=="r47.high-half-view-release.static-source-index.v1","explicit complete composed source and two-client endpoint")
 need(q["client_overlay"]is None,"no unverified later client overlay")
 after={p:read(e)for p,e in A["source82"].items()}
 need(len(after)==82 and pin(after[BP])==BUILDER,"all82 and original complete builder")
 for key in("client14","canonical_client14"):
  need(len(A[key])==14,"complete two client14")
  for e in A[key].values():read(e)
 frontend={"client14":{"heptatorch/_tensor.py":{"bytes":189530,"sha256":"891d550a6ba2d36b1ad6bde7a47a7f359ce7bf09700011977818ad9e931c1caa"},"heptatorch/_rankn.py":{"bytes":6563,"sha256":"01dc52768998f50ddadb5dc12de18f46183f0787cdbbc345502d1e10909522bf"}},"canonical_client14":{"heptatorch/_tensor.py":{"bytes":137391,"sha256":"8e3c08df798ab13ef42bb77207070bed90f2328dbffb38320b0d17b97b0ba86e"},"heptatorch/_rankn.py":{"bytes":6346,"sha256":"97ffc2b58e828c466bcc6ac6875d46db4448c5bb550adbd1cdb3cb282c823751"}}}
 for key,rows in frontend.items():
  for name,p in rows.items():need(pin(read(A[key][name]))==p,"complete exact composed final frontend")
 need(pin(read(q["product_spec"]))=={"bytes":500403,"sha256":"e1dc5fa8a5557b891d7d35c6bd8821102d0504dce7d044669860c4d11f5315fb"},"unchanged original complex contract")
 release_source=generic_fact["source"];release_correction=release_source["correction"]
 need(release_source["status"]=="PASS_RECORDED_HIGH_HALF_RELEASE_SOURCE_ONLY","explicit new high-half release source")
 need(release_correction["status"]=="PASS_EXACT_HIGH_HALF_RELEASE_SOURCE_RECORDS_ONLY"and release_correction["whole110_forward_inverse"]is True and release_correction["full_source_predicates_replayed_readonly"]is True,"complete exact release inverse and original predicate replay")
 need(release_source["source_index"]==release_correction["source_index"]==q["source_index"]and release_correction["all28_clients_unchanged"]is True and release_correction["changed_client_files"]==[]and release_correction["unchanged_client_files"]==28,"new actual source and unchanged complete two clients")
 need(release_correction["changed_functions"]==["unifiedhalf2876_previous_tensor_row_release"]and release_correction["new_functions"]==[]and release_correction["unchanged_other_functions"]==4455,"exact single release change and all other complete bodies")
 need(release_correction["all_function_declarations_unique"]is True and release_correction["counts_after"]==dict(functions=4456,blocks=44288,instructions=211235,external_calls=25064,unit_count=64),"new exact counts and native declarations")
 need(release_correction["native_ssa_counts"]==dict(parent_functions=4456,candidate_functions=4456,parent_unit_instances=4484,candidate_unit_instances=4484,parent_max=2047,candidate_max=2047),"same original native SSA bound")
 composed_current_source=release_source["parent_source"];composed_correction=composed_current_source["correction"]
 need(ident(composed_current_source["source_index"])==ident(release_correction["parent_index"])=={"bytes":37656,"sha256":"22c589de7e408a5e3ba8a7ecae91a0d354e0eef40ff7c4e9a953725305474ac5"}and read(composed_current_source["source_index"])==read(release_correction["parent_index"]),"exact frozen22c parent restored without qualification transfer")
 need(composed_current_source["status"]=="PASS_RECORDED_RETAINED93_HIGH196267_SOURCE_ONLY","explicit final retained93 high196267 source")
 need(composed_correction["status"]=="PASS_EXACT_RETAINED93_HIGH196267_SOURCE_RECORDS_ONLY"and composed_correction["whole110_forward_inverse"]is True and composed_correction["full_source_predicates_replayed_readonly"]is True,"complete six-order source/model proof replay")
 need(composed_correction["source_index"]==composed_current_source["source_index"]and composed_correction["all28_clients_unchanged"]is False and composed_correction["unchanged_client_files"]==24,"current source and explicit four-client update")
 expected_clients=[dict(group=g,path=n)for g in("canonical_client14","client14")for n in("heptatorch/_rankn.py","heptatorch/_tensor.py")]
 need(composed_correction["changed_client_files"]==expected_clients and composed_correction["all_function_declarations_unique"]is True,"all four exact frontend changes and unique declarations")
 need(composed_correction["counts_after"]==dict(functions=4456,blocks=44286,instructions=211219,external_calls=25063,unit_count=64),"exact composed source counts")
 need(composed_correction["native_ssa_counts"]==dict(parent_functions=4455,candidate_functions=4456,parent_unit_instances=4483,candidate_unit_instances=4484,parent_max=2047,candidate_max=2047),"complete original SSA checks")
 need(len(composed_correction["six_complete_source_orders"])==6 and all(x["complete82_forward_equal"]and x["complete82_inverse_equal"]for x in composed_correction["six_complete_source_orders"]),"all six complete source orders")
 ssa_source=composed_current_source["parent_source"];ssa_correction=ssa_source["correction"]
 need(ident(ssa_source["source_index"])==ident(composed_correction["parent_index"])=={"bytes":38745,"sha256":"41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0"}and read(ssa_source["source_index"])==read(composed_correction["parent_index"]),"explicit same-byte41fa parent index relocation")
 need(ssa_source["status"]=="PASS_RECORDED_COMPOSED_HALF_BACKWARD_FILL_QUERY_SSA_SOURCE_ONLY","explicit current SSA source record")
 need(ssa_correction["status"]=="PASS_EXACT_SSA_SOURCE_REPAIR_RECORDS_ONLY"and ssa_correction["whole110_forward_inverse"]is True and ssa_correction["all28_clients_unchanged"]is True and ssa_correction["all_function_declarations_unique"]is True,"complete SSA correction/unchanged frontend/unique native declarations")
 need(ssa_correction["aggregate_functions"]==4455 and ssa_correction["unit_function_instances"]==4483 and ssa_correction["unchanged_other_functions"]==4454,"all actual function declarations checked")
 need(ssa_correction["source_index"]==ssa_source["source_index"]and {k:ssa_correction["parent_index"][k]for k in("bytes","sha256")}=={"bytes":38870,"sha256":"8c3bd408437fe67d37460dbdda74be4b3c4cff4e46b176f1683b03f753f8c8af"},"exact adjacent source identity")
 composed_source=ssa_source["parent_source"]
 need(composed_source["source_index"]==ssa_correction["parent_index"]and composed_source["status"]=="PASS_RECORDED_COMPOSED_HALF_BACKWARD_FILL_QUERY_SOURCE_ONLY","complete preceding composed source record")
 parent_fact=composed_source["parent_source"];correction=composed_source["correction"]
 need(parent_fact["parent_source"]["parent_source"]["capacity_layer"]and parent_fact["parent_source"]["parent_source"]["leaf_layer"]and parent_fact["parent_source"]["parent_source"]["restored_original_generic_contract"]and parent_fact["parent_source"]["correction"]and parent_fact["correction"],"preserved complete case397400/census/capacity/leaf/generic predicates")
 need(correction["whole110_forward_inverse"]is True and correction["client_transform"]["whole_four_method_inverse"]is True and correction["client_transform"]["unchanged_members"]==26,"new complete source/client correction and explicit warning method inverse")
 for name,expected in(("compiler",m.COMPILER),("linker",m.LINKER)):
  need(q["tools"][name]==cq[name]and pin(read(q["tools"][name]))["sha256"]==expected,"same complete original tool")
 def bind(path,expected=None):
  rows=[e for e in A["source82"].values()if e["path"]==str(path)]
  need(len(rows)==1,"unique bound source path");b=read(rows[0])
  need(expected is None or pin(b)["sha256"]==expected,"source expected digest");return b
 root=pathlib.Path(A["source82"][MR]["path"]).parent
 runtime,units,summary=m.check_sources(json.loads(after[MR]),root,bind)
 need(len(units)==summary["units_planned"]==64,"complete original64 source check")
 runtime_rows=[p for p in after if pathlib.Path(p).name=="runtime.hepta"]
 need(len(runtime_rows)==1 and runtime==after[runtime_rows[0]],"complete runtime envelope")
 source_variant=q["source_variant"];authority_kind=q["cold_authority_kind"];overlay_fact=None
 R=json.loads(read(q["cold_report"]));J=json.loads(read(R["original65"]))
 need(R["status"]==q["cold_report_status"] and R["source_index"]==q["cold_source_index"] and R["native"]==q["native"],"exact actual cold report endpoint")
 local_cold_fact=None
 if authority_kind=="legacy_h_six":
  authority_raw=read(q["cold_authority"]);AA=json.loads(authority_raw)
  for key in q["cold_authority_path"]:AA=AA[key]
  ss={n:read(e)for n,e in AA["six"].items()}
  need(set(ss)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"all six original cold files")
  if "whole_six_utf8"in AA:need(all(ss[n]==AA["whole_six_utf8"][n].encode()for n in ss),"whole cold inline six custody")
  ee=json.loads(ss["exit.json"]);ww=json.loads(ss["exit.witness.json"]);rr=json.loads(ss["request.json"])
  for v in(ee,ww,rr):need(v["job_id"]==AA["job_id"] and v["launch_nonce"]==AA["nonce"],"actual job and nonce")
  need(ee["exit_code"]==0 and ee["output_complete"] and ee["output_durable"] and not ee["timed_out"] and not ee["cancelled"] and not ss["stderr.log"],"actual cold full0")
  need(ww["exit_sha256"]==pin(ss["exit.json"])["sha256"] and ss["stdin.bin"]==read(q["cold_request"]),"original stdin and exit witness")
  need(rr["executable"]==q["cold_original_executable"] and rr["args"]==q["cold_original_args"] and rr["cwd"]==q["cold_original_cwd"],"original cold argv/cwd")
  need(rr["timeout_seconds"]==600 and rr["memory_max_bytes"]==4294967296 and rr["cpu_quota_percent"] is None and rr["env"]=={} and rr["nice"]==0,"original cold resources")
  need(json.loads(ss["stdout.log"].splitlines()[-1])["report"]==q["cold_report"],"whole cold stdout report")
 else:
  oc=q["cold_operator"]
  need(q["cold_authority_path"]==[]and q["cold_authority"]==oc["receipt"],"direct genuine operator receipt, no fabricated H nesting")
  vb=read(oc["verifier"]);need(pin(vb)=={"bytes":11863,"sha256":"16ae899dc52e4c579cdd8ac5dd42b9cb58e8fa6221b85cd9026b6622c1aaacd0"},"fixed complete operator verifier")
  ov=types.ModuleType("complete_actual_local_cold");ov.__file__=oc["verifier"]["path"]
  exec(compile(vb,ov.__file__,"exec"),ov.__dict__)
  actual=json.loads(read(oc["receipt"]))
  expected=dict(task_kind="cold",timeout_seconds=600,memory_max_bytes=4294967296,
   command=[q["cold_original_executable"],*q["cold_original_args"]],cwd=q["cold_original_cwd"],env={},
   controller=oc["controller"],interpreter=oc["interpreter"],execution_mode="code",original_launch=oc["original_launch"],
   stdin=actual["stdin"],exit_code=0,unit=oc["unit"])
  local_cold_fact=ov.verify(read,dict(receipt=oc["receipt"],observer=oc["observer"]),expected)
  need(read(actual["stdin"])==read(q["cold_request"]),"whole actual cold stdin matches original controller request")
  stdout=read(actual["stdout"]);stderr=read(actual["stderr"])
  need(not stderr and json.loads(stdout.splitlines()[-1])["report"]==q["cold_report"],"complete genuine cold stdout/stderr")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY" and J["objects_reused"] is False and J["all_inputs_unchanged"] and J["limits"]==m.LIMITS and len(J["units"])==64 and len(J["processes"])==65,"original64+link complete")
 need(J["compiler_sha256"]==m.COMPILER and J["linker_sha256"]==m.LINKER and J["stack_inspector_sha256"]==m.INSPECTOR,"original compiler/linker/inspector")
 inspector_entry=A["source82"]["tools/stack_budget/inspect_stack.py"];ib=read(inspector_entry)
 need(pin(ib)["sha256"]==m.INSPECTOR,"fixed stack inspector")
 inspector=types.ModuleType("original_stack_inspector");exec(compile(ib,inspector_entry["path"],"exec"),inspector.__dict__)
 cr=pathlib.Path(R["original65"]["path"]).parent;objects=[];views=[]
 for (entry,raw,parsed),row,process in zip(units,J["units"],J["processes"][:64]):
  name=entry["name"];need(row["name"]==process["name"]==name and row["source_sha256"]==pin(raw)["sha256"],"unit source identity")
  ob=read({"path":str(cr/(name+".o")),"bytes":row["object_bytes"],"sha256":row["object_sha256"]});objects.append(ob)
  need(process["input_bytes"]==len(raw) and process["input_sha256"]==pin(raw)["sha256"] and process["stdout_bytes"]==len(ob) and process["stdout_sha256"]==pin(ob)["sha256"],"complete compilation input/output")
  need(len(ob)<=m.LIMITS["object_bytes"] and ob[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",ob,16)[0]==1,"relocatable ELF")
  views.append(inspector.inspect(raw,ob))
 for process in J["processes"]:
  need(process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and not process.get("timed_out",False) and process["stderr_bytes"]==0,"all65 actual processes full0")
  read({"path":str(cr/(process["name"]+".stderr")),"bytes":0,"sha256":hashlib.sha256(b"").hexdigest()})
 budget=inspector.longest(views)
 need({k:v for k,v in budget.items()if k!="per_function_path_bytes"}==J["stack"] and budget["maximum_path_bytes"]<=m.LIMITS["stack_path_bytes"],"all original stack paths")
 frame=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects);lp=J["processes"][-1]
 need(len(frame)<=m.LIMITS["link_bytes"] and lp["input_bytes"]==len(frame) and lp["input_sha256"]==pin(frame)["sha256"],"complete original link request")
 need(read({"path":str(cr/"link.request.bin"),**pin(frame)})==frame,"actual link request bytes")
 native=read(q["native"])
 need(len(native)<=m.LIMITS["image_bytes"] and native[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",native,16)[0]==2,"native ELF and image limit")
 need(pin(native)=={"bytes":J["native_bytes"],"sha256":J["native_sha256"]} and lp["stdout_bytes"]==len(native) and lp["stdout_sha256"]==pin(native)["sha256"],"same native linked output")
 fact={"status":"PASS_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY","source_index":q["source_index"],"cold_source_index":q["cold_source_index"],"native":q["native"],"cold_report":q["cold_report"],"cold_authority":q["cold_authority"],"cold_job_id":AA["job_id"]if authority_kind=="legacy_h_six"else None,"cold_nonce":AA["nonce"]if authority_kind=="legacy_h_six"else None,"source82_and_both14_full_read":True,"all65_record_bytes_checked":True,"all_stack_paths_recomputed":True,"all14limits":m.LIMITS,"source_check":summary,"explicit_client_overlay":overlay_fact,"native_executed_by_binding":False,"new318_qualification":None,"prior318_qualification_inherited":False}
 fact.update(source_variant=source_variant,generic_source_chain=generic_fact,cold_authority_kind=authority_kind,genuine_local_cold_record=local_cold_fact,new196_qualification=None,prior196_qualification_inherited=False)
 return A,fact

def verify_real344_complex_original344(read,q):
 need(q.get("ready")is True,"new original344 endpoint must be frozen after actual original65 success")
 need(q["schema"]=="r47.real344-complex-original344-source-cold-endpoint.v1","explicit post-census endpoint schema")
 need(q["source_variant"]=="final_generic_leaf_capacity_census_case397400_half_backward_fill_query_unique_ssa_retained93_high196267_high_half_release_real344_complex"and q["cold_authority_kind"]=="local_operator_v1","explicit corrected census after leaf/capacity chain")
 need(q["status"]=="FROZEN_ACTUAL_SOURCE_COLD_NOT_344","actual endpoint frozen without318")
 chain=q["real344_complex_chain"];b=read(chain["module"])
 need(pin(b)=={"bytes":10265,"sha256":"a529bdfc4fa4284ab29d0362e1346752256433411bbe5ba3d8f3068874b5e441"},"fixed whole corrected source/fresh cold reader")
 cm=types.ModuleType("_real344_complex_actual_source_cold");cm.__file__=chain["module"]["path"]
 exec(compile(b,cm.__file__,"exec"),cm.__dict__)
 cq=json.loads(read(chain["request"]))
 need(cq["source_index"]==q["source_index"]==q["cold_source_index"]and cq["native"]==q["native"]and cq["cold_report"]==q["cold_report"],"same current complete source and cold")
 need(cq["cold_authority"]==dict(receipt=q["cold_operator"]["receipt"],observer=q["cold_operator"]["observer"]),"same actual original65 authority")
 m,A,generic_fact=cm.verify(read,cq)
 need(A==json.loads(read(q["source_index"]))and A["limits"]==m.LIMITS==LIMITS,"complete current endpoint and original14")
 need(A["schema"]==cq["source_schema"]=="r47.real344.low-high-complex.static-source-index.v1","explicit complete composed source and two-client endpoint")
 need(q["client_overlay"]is None,"no unverified later client overlay")
 after={p:read(e)for p,e in A["source82"].items()}
 need(len(after)==82 and pin(after[BP])==BUILDER,"all82 and original complete builder")
 for key in("client14","canonical_client14"):
  need(len(A[key])==14,"complete two client14")
  for e in A[key].values():read(e)
 frontend={"client14":{"heptatorch/_tensor.py":{"bytes":189530,"sha256":"891d550a6ba2d36b1ad6bde7a47a7f359ce7bf09700011977818ad9e931c1caa"},"heptatorch/_rankn.py":{"bytes":6563,"sha256":"01dc52768998f50ddadb5dc12de18f46183f0787cdbbc345502d1e10909522bf"}},"canonical_client14":{"heptatorch/_tensor.py":{"bytes":137391,"sha256":"8e3c08df798ab13ef42bb77207070bed90f2328dbffb38320b0d17b97b0ba86e"},"heptatorch/_rankn.py":{"bytes":6346,"sha256":"97ffc2b58e828c466bcc6ac6875d46db4448c5bb550adbd1cdb3cb282c823751"}}}
 for key,rows in frontend.items():
  for name,p in rows.items():need(pin(read(A[key][name]))==p,"complete exact composed final frontend")
 need(pin(read(q["product_spec"]))=={"bytes":500403,"sha256":"e1dc5fa8a5557b891d7d35c6bd8821102d0504dce7d044669860c4d11f5315fb"},"unchanged original complex contract")
 real_source=generic_fact["source"];real_correction=real_source["correction"]
 need(ident(q["source_index"])=={"bytes":37315,"sha256":"7f8557622802f924098f5339b9ac6d6c0826083cea0bd9c01609ea8f8beae238"},"frozen complete real344 complex index")
 need(real_source["status"]=="PASS_RECORDED_REAL344_COMPLEX_SOURCE_ONLY"and real_correction["status"]=="PASS_EXACT_REAL344_COMPLEX_SOURCE_RECORDS_ONLY","explicit real344 source record contract")
 need(real_source["source_index"]==real_correction["source_index"]==q["source_index"]and real_correction["whole110_forward_inverse"]is True and real_correction["full_source_predicates_replayed_readonly"]is True,"complete adjacent110 inverse and original source predicate replay")
 need(real_correction["all28_clients_unchanged"]is True and real_correction["changed_client_files"]==[]and real_correction["unchanged_client_files"]==28,"exact original two clients without later overlay")
 need(real_correction["changed_functions"]==["cast_public_to_copy_r48_v1","native_half_cast_fill_audit_r47_v1","normalization_cast_real_gradient_layout_r47_v1","rankn_cast_ad_header_r46_v1","rankn_to_copy_tensor"]and real_correction["unchanged_other_functions"]==4451 and real_correction["new_functions"]==[],"exact five final complete function changes")
 need(real_correction["all_function_declarations_unique"]is True and real_correction["counts_after"]==dict(functions=4456,blocks=44290,instructions=211298,external_calls=25068,unit_count=64),"exact final counts and unique native declarations")
 need(real_correction["three_complete_orders"]==[["low224","high120","complex"],["low224","complex","high120"],["high120","low224","complex"]],"all original complete three orders")
 need(real_correction["source_clocks_recomputed"]is False and len(real_correction["fixed_two_block_proof_enumeration"])==1,"explicit original source clocks and one narrow proof enumeration projection")
 release_source=real_source["parent_source"];release_correction=release_source["correction"]
 need(ident(release_source["source_index"])==ident(real_correction["parent_index"])=={"bytes":36965,"sha256":"0aac865e408dde80301878c9be97fefab128288d3b78c9fc2514208161855d3b"}and read(release_source["source_index"])==read(real_correction["parent_index"]),"same complete restored0aac parent source; no inherited cold")
 need(release_source["status"]=="PASS_RECORDED_HIGH_HALF_RELEASE_SOURCE_ONLY","explicit new high-half release source")
 need(release_correction["status"]=="PASS_EXACT_HIGH_HALF_RELEASE_SOURCE_RECORDS_ONLY"and release_correction["whole110_forward_inverse"]is True and release_correction["full_source_predicates_replayed_readonly"]is True,"complete exact release inverse and original predicate replay")
 need(release_source["source_index"]==release_correction["source_index"]==real_correction["parent_index"]and release_correction["all28_clients_unchanged"]is True and release_correction["changed_client_files"]==[]and release_correction["unchanged_client_files"]==28,"new actual source and unchanged complete two clients")
 need(release_correction["changed_functions"]==["unifiedhalf2876_previous_tensor_row_release"]and release_correction["new_functions"]==[]and release_correction["unchanged_other_functions"]==4455,"exact single release change and all other complete bodies")
 need(release_correction["all_function_declarations_unique"]is True and release_correction["counts_after"]==dict(functions=4456,blocks=44288,instructions=211235,external_calls=25064,unit_count=64),"new exact counts and native declarations")
 need(release_correction["native_ssa_counts"]==dict(parent_functions=4456,candidate_functions=4456,parent_unit_instances=4484,candidate_unit_instances=4484,parent_max=2047,candidate_max=2047),"same original native SSA bound")
 composed_current_source=release_source["parent_source"];composed_correction=composed_current_source["correction"]
 need(ident(composed_current_source["source_index"])==ident(release_correction["parent_index"])=={"bytes":37656,"sha256":"22c589de7e408a5e3ba8a7ecae91a0d354e0eef40ff7c4e9a953725305474ac5"}and read(composed_current_source["source_index"])==read(release_correction["parent_index"]),"exact frozen22c parent restored without qualification transfer")
 need(composed_current_source["status"]=="PASS_RECORDED_RETAINED93_HIGH196267_SOURCE_ONLY","explicit final retained93 high196267 source")
 need(composed_correction["status"]=="PASS_EXACT_RETAINED93_HIGH196267_SOURCE_RECORDS_ONLY"and composed_correction["whole110_forward_inverse"]is True and composed_correction["full_source_predicates_replayed_readonly"]is True,"complete six-order source/model proof replay")
 need(composed_correction["source_index"]==composed_current_source["source_index"]and composed_correction["all28_clients_unchanged"]is False and composed_correction["unchanged_client_files"]==24,"current source and explicit four-client update")
 expected_clients=[dict(group=g,path=n)for g in("canonical_client14","client14")for n in("heptatorch/_rankn.py","heptatorch/_tensor.py")]
 need(composed_correction["changed_client_files"]==expected_clients and composed_correction["all_function_declarations_unique"]is True,"all four exact frontend changes and unique declarations")
 need(composed_correction["counts_after"]==dict(functions=4456,blocks=44286,instructions=211219,external_calls=25063,unit_count=64),"exact composed source counts")
 need(composed_correction["native_ssa_counts"]==dict(parent_functions=4455,candidate_functions=4456,parent_unit_instances=4483,candidate_unit_instances=4484,parent_max=2047,candidate_max=2047),"complete original SSA checks")
 need(len(composed_correction["six_complete_source_orders"])==6 and all(x["complete82_forward_equal"]and x["complete82_inverse_equal"]for x in composed_correction["six_complete_source_orders"]),"all six complete source orders")
 ssa_source=composed_current_source["parent_source"];ssa_correction=ssa_source["correction"]
 need(ident(ssa_source["source_index"])==ident(composed_correction["parent_index"])=={"bytes":38745,"sha256":"41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0"}and read(ssa_source["source_index"])==read(composed_correction["parent_index"]),"explicit same-byte41fa parent index relocation")
 need(ssa_source["status"]=="PASS_RECORDED_COMPOSED_HALF_BACKWARD_FILL_QUERY_SSA_SOURCE_ONLY","explicit current SSA source record")
 need(ssa_correction["status"]=="PASS_EXACT_SSA_SOURCE_REPAIR_RECORDS_ONLY"and ssa_correction["whole110_forward_inverse"]is True and ssa_correction["all28_clients_unchanged"]is True and ssa_correction["all_function_declarations_unique"]is True,"complete SSA correction/unchanged frontend/unique native declarations")
 need(ssa_correction["aggregate_functions"]==4455 and ssa_correction["unit_function_instances"]==4483 and ssa_correction["unchanged_other_functions"]==4454,"all actual function declarations checked")
 need(ssa_correction["source_index"]==ssa_source["source_index"]and {k:ssa_correction["parent_index"][k]for k in("bytes","sha256")}=={"bytes":38870,"sha256":"8c3bd408437fe67d37460dbdda74be4b3c4cff4e46b176f1683b03f753f8c8af"},"exact adjacent source identity")
 composed_source=ssa_source["parent_source"]
 need(composed_source["source_index"]==ssa_correction["parent_index"]and composed_source["status"]=="PASS_RECORDED_COMPOSED_HALF_BACKWARD_FILL_QUERY_SOURCE_ONLY","complete preceding composed source record")
 parent_fact=composed_source["parent_source"];correction=composed_source["correction"]
 need(parent_fact["parent_source"]["parent_source"]["capacity_layer"]and parent_fact["parent_source"]["parent_source"]["leaf_layer"]and parent_fact["parent_source"]["parent_source"]["restored_original_generic_contract"]and parent_fact["parent_source"]["correction"]and parent_fact["correction"],"preserved complete case397400/census/capacity/leaf/generic predicates")
 need(correction["whole110_forward_inverse"]is True and correction["client_transform"]["whole_four_method_inverse"]is True and correction["client_transform"]["unchanged_members"]==26,"new complete source/client correction and explicit warning method inverse")
 for name,expected in(("compiler",m.COMPILER),("linker",m.LINKER)):
  need(q["tools"][name]==cq[name]and pin(read(q["tools"][name]))["sha256"]==expected,"same complete original tool")
 def bind(path,expected=None):
  rows=[e for e in A["source82"].values()if e["path"]==str(path)]
  need(len(rows)==1,"unique bound source path");b=read(rows[0])
  need(expected is None or pin(b)["sha256"]==expected,"source expected digest");return b
 root=pathlib.Path(A["source82"][MR]["path"]).parent
 runtime,units,summary=m.check_sources(json.loads(after[MR]),root,bind)
 need(len(units)==summary["units_planned"]==64,"complete original64 source check")
 runtime_rows=[p for p in after if pathlib.Path(p).name=="runtime.hepta"]
 need(len(runtime_rows)==1 and runtime==after[runtime_rows[0]],"complete runtime envelope")
 source_variant=q["source_variant"];authority_kind=q["cold_authority_kind"];overlay_fact=None
 R=json.loads(read(q["cold_report"]));J=json.loads(read(R["original65"]))
 need(R["status"]==q["cold_report_status"] and R["source_index"]==q["cold_source_index"] and R["native"]==q["native"],"exact actual cold report endpoint")
 local_cold_fact=None
 if authority_kind=="legacy_h_six":
  authority_raw=read(q["cold_authority"]);AA=json.loads(authority_raw)
  for key in q["cold_authority_path"]:AA=AA[key]
  ss={n:read(e)for n,e in AA["six"].items()}
  need(set(ss)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"all six original cold files")
  if "whole_six_utf8"in AA:need(all(ss[n]==AA["whole_six_utf8"][n].encode()for n in ss),"whole cold inline six custody")
  ee=json.loads(ss["exit.json"]);ww=json.loads(ss["exit.witness.json"]);rr=json.loads(ss["request.json"])
  for v in(ee,ww,rr):need(v["job_id"]==AA["job_id"] and v["launch_nonce"]==AA["nonce"],"actual job and nonce")
  need(ee["exit_code"]==0 and ee["output_complete"] and ee["output_durable"] and not ee["timed_out"] and not ee["cancelled"] and not ss["stderr.log"],"actual cold full0")
  need(ww["exit_sha256"]==pin(ss["exit.json"])["sha256"] and ss["stdin.bin"]==read(q["cold_request"]),"original stdin and exit witness")
  need(rr["executable"]==q["cold_original_executable"] and rr["args"]==q["cold_original_args"] and rr["cwd"]==q["cold_original_cwd"],"original cold argv/cwd")
  need(rr["timeout_seconds"]==600 and rr["memory_max_bytes"]==4294967296 and rr["cpu_quota_percent"] is None and rr["env"]=={} and rr["nice"]==0,"original cold resources")
  need(json.loads(ss["stdout.log"].splitlines()[-1])["report"]==q["cold_report"],"whole cold stdout report")
 else:
  oc=q["cold_operator"]
  need(q["cold_authority_path"]==[]and q["cold_authority"]==oc["receipt"],"direct genuine operator receipt, no fabricated H nesting")
  vb=read(oc["verifier"]);need(pin(vb)=={"bytes":11863,"sha256":"16ae899dc52e4c579cdd8ac5dd42b9cb58e8fa6221b85cd9026b6622c1aaacd0"},"fixed complete operator verifier")
  ov=types.ModuleType("complete_actual_local_cold");ov.__file__=oc["verifier"]["path"]
  exec(compile(vb,ov.__file__,"exec"),ov.__dict__)
  actual=json.loads(read(oc["receipt"]))
  expected=dict(task_kind="cold",timeout_seconds=600,memory_max_bytes=4294967296,
   command=[q["cold_original_executable"],*q["cold_original_args"]],cwd=q["cold_original_cwd"],env={},
   controller=oc["controller"],interpreter=oc["interpreter"],execution_mode="code",original_launch=oc["original_launch"],
   stdin=actual["stdin"],exit_code=0,unit=oc["unit"])
  local_cold_fact=ov.verify(read,dict(receipt=oc["receipt"],observer=oc["observer"]),expected)
  need(read(actual["stdin"])==read(q["cold_request"]),"whole actual cold stdin matches original controller request")
  stdout=read(actual["stdout"]);stderr=read(actual["stderr"])
  need(not stderr and json.loads(stdout.splitlines()[-1])["report"]==q["cold_report"],"complete genuine cold stdout/stderr")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY" and J["objects_reused"] is False and J["all_inputs_unchanged"] and J["limits"]==m.LIMITS and len(J["units"])==64 and len(J["processes"])==65,"original64+link complete")
 need(J["compiler_sha256"]==m.COMPILER and J["linker_sha256"]==m.LINKER and J["stack_inspector_sha256"]==m.INSPECTOR,"original compiler/linker/inspector")
 inspector_entry=A["source82"]["tools/stack_budget/inspect_stack.py"];ib=read(inspector_entry)
 need(pin(ib)["sha256"]==m.INSPECTOR,"fixed stack inspector")
 inspector=types.ModuleType("original_stack_inspector");exec(compile(ib,inspector_entry["path"],"exec"),inspector.__dict__)
 cr=pathlib.Path(R["original65"]["path"]).parent;objects=[];views=[]
 for (entry,raw,parsed),row,process in zip(units,J["units"],J["processes"][:64]):
  name=entry["name"];need(row["name"]==process["name"]==name and row["source_sha256"]==pin(raw)["sha256"],"unit source identity")
  ob=read({"path":str(cr/(name+".o")),"bytes":row["object_bytes"],"sha256":row["object_sha256"]});objects.append(ob)
  need(process["input_bytes"]==len(raw) and process["input_sha256"]==pin(raw)["sha256"] and process["stdout_bytes"]==len(ob) and process["stdout_sha256"]==pin(ob)["sha256"],"complete compilation input/output")
  need(len(ob)<=m.LIMITS["object_bytes"] and ob[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",ob,16)[0]==1,"relocatable ELF")
  views.append(inspector.inspect(raw,ob))
 for process in J["processes"]:
  need(process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and not process.get("timed_out",False) and process["stderr_bytes"]==0,"all65 actual processes full0")
  read({"path":str(cr/(process["name"]+".stderr")),"bytes":0,"sha256":hashlib.sha256(b"").hexdigest()})
 budget=inspector.longest(views)
 need({k:v for k,v in budget.items()if k!="per_function_path_bytes"}==J["stack"] and budget["maximum_path_bytes"]<=m.LIMITS["stack_path_bytes"],"all original stack paths")
 frame=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects);lp=J["processes"][-1]
 need(len(frame)<=m.LIMITS["link_bytes"] and lp["input_bytes"]==len(frame) and lp["input_sha256"]==pin(frame)["sha256"],"complete original link request")
 need(read({"path":str(cr/"link.request.bin"),**pin(frame)})==frame,"actual link request bytes")
 native=read(q["native"])
 need(len(native)<=m.LIMITS["image_bytes"] and native[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",native,16)[0]==2,"native ELF and image limit")
 need(pin(native)=={"bytes":J["native_bytes"],"sha256":J["native_sha256"]} and lp["stdout_bytes"]==len(native) and lp["stdout_sha256"]==pin(native)["sha256"],"same native linked output")
 fact={"status":"PASS_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY","source_index":q["source_index"],"cold_source_index":q["cold_source_index"],"native":q["native"],"cold_report":q["cold_report"],"cold_authority":q["cold_authority"],"cold_job_id":AA["job_id"]if authority_kind=="legacy_h_six"else None,"cold_nonce":AA["nonce"]if authority_kind=="legacy_h_six"else None,"source82_and_both14_full_read":True,"all65_record_bytes_checked":True,"all_stack_paths_recomputed":True,"all14limits":m.LIMITS,"source_check":summary,"explicit_client_overlay":overlay_fact,"native_executed_by_binding":False,"new318_qualification":None,"prior318_qualification_inherited":False}
 fact.update(source_variant=source_variant,generic_source_chain=generic_fact,cold_authority_kind=authority_kind,genuine_local_cold_record=local_cold_fact,new196_qualification=None,prior196_qualification_inherited=False,new344_qualification=None,prior344_qualification_inherited=False)
 return A,fact

def verify(read,q):
 if q.get("schema")=="r47.real344-complex-original344-source-cold-endpoint.v1":return verify_real344_complex_original344(read,q)
 if q.get("schema")=="r47.high-half-release-original196-source-cold-endpoint.v1":return verify_high_half_release_original196(read,q)
 if q.get("schema")=="r47.half-complex-original318-source-cold-endpoint.v8":return verify_retained93_high196267(read,q)
 if q.get("schema")=="r47.half-complex-original318-source-cold-endpoint.v7":return verify_composed_half_query_unique_ssa(read,q)
 if q.get("schema")=="r47.half-complex-original318-source-cold-endpoint.v6":return verify_composed_half_backward_fill_query(read,q)
 if q.get("schema")=="r47.half-complex-original318-source-cold-endpoint.v5":return verify_post_case397400(read,q)
 if q.get("schema")=="r47.half-complex-original318-source-cold-endpoint.v4":return verify_post_census(read,q)
 if q.get("schema")=="r47.half-complex-original318-source-cold-endpoint.v3":return verify_post_generic(read,q)
 return verify_original_endpoint(read,q)
