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
