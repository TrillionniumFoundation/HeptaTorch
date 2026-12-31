"""One original 180s/2GiB current physical SOURCE with every original population.
The outer verifier reuses only pure read/validation methods of the exact frozen child
controllers. It never constructs a child task or starts a second model process.
"""
import hashlib,json,os,sys,time,traceback,types,zlib
from pathlib import Path
PENDING=("owner_complete","adjoint_complete","integer_getter_complete","client_diagnostics_complete","graph_lifecycle_complete")
RESOURCE=dict(timeout_seconds=180,memory_max_bytes=2147483648)
COUNTS={'functions': 4470, 'blocks': 44441, 'instructions': 210404, 'external_calls': 26562, 'unit_count': 64}
LIMITS=dict(blocks=2560,blocks_per_function=256,functions=256,image_bytes=16777216,instructions=8192,link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096)
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
RP="tools/current_runtime/source/runtime.hepta"
UNIT='heptatorch-r47-c188-r56-current110-source147-ci-v1-followupv2.service'
STATUS="PASS_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS"
QUAL="PASS_ORIGINAL64_14_CURRENT4470_CLIENT_OWNER_ADJOINT_ALL_QUERY"
SCOPE='PHYSICAL_CURRENT110_OWNER147_AND_COMPLETE_ORIGINAL_POPULATIONS'
LEGACY=Path("/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2")
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
EP={'member_path_map': {'bytes': 90851, 'path': '/heptatorch/current110-source147-inputs-v1/MEMBER_PATH_MAP.json', 'sha256': '8f3892961edd158a090fa4d099afca30c4b142c990148cf3a65e28f89f4cb812'}, 'original_index': {'bytes': 42712, 'path': '/heptatorch/current110-source147-inputs-v1/ORIGIN_SOURCE_INDEX.json', 'sha256': 'b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c'}, 'source_index': {'bytes': 42712, 'path': '/heptatorch/current110-source147-inputs-v1/SOURCE_INDEX.json', 'sha256': 'b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c'}}
CONTROL_PINS={'core': {'bytes': 137873, 'sha256': '7b35208a113a484d5ca6934c4f029791d069370e0d1a2c3bf324c717edf391e2'}, 'core_task': {'bytes': 40188, 'sha256': '8b618ba43b3bc6a2f8a6bd6ff3c0eda4cba7991d8093ef262e00c840cf39a031'}, 'helper': {'bytes': 87748, 'sha256': '5c4d59544a174a7f9951e3b1a07c84e3950d96a85a4598a50146a855d7308580'}, 'query': {'bytes': 350582, 'sha256': '6337613b90c1cf70a1ffae40c487d18a5d0e0b1ff25a4cb08bee513caf1b5706'}, 'query_task': {'bytes': 26663, 'sha256': '54f2a1e2d6271d2adeb2de1dbcfa22327e2585f987a974f684705162179511b5'}}
SOURCE_CURRENT={'bytes': 56887, 'sha256': '9a3960ef08043c6fa872ed6dac43c8a111d55fc6ddd3594b61ede92b493d62ea'}
SUPPORT={'bytes': 22364, 'sha256': 'f75d4cf1f2a9f550a7f53f38da5233e996a52b35cd9ee979943caf490ce336a8'}
PHYSICAL={'bytes': 15697409, 'sha256': '38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'}
SEMANTIC={'bytes': 15713632, 'sha256': '45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c'}
BASELINE=dict(bytes=15614669,sha256="b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"entire bytes");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(rows):
 result={}
 for k,v in rows:need(k not in result,"unique JSON key");result[k]=v
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def read_json(S,row):return parse(S.read(row["path"],row))
def module(S,row,expected,name):
 raw=S.read(row["path"],row);need(pin(raw)==expected,"whole frozen verifier "+name)
 m=types.ModuleType(name);m.__file__=row["path"];sys.modules[name]=m
 exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def packed(S,row):
 need(type(row)is dict and set(row)=={"compressed","decoded"}and 0<=row["decoded"]["bytes"]<=134217728,"bounded whole packed record")
 raw=S.read(row["compressed"]["path"],row["compressed"]);d=zlib.decompressobj();decoded=d.decompress(raw,row["decoded"]["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==row["decoded"],"whole single-stream packed bytes and decoded identity")
 return parse(decoded)
def all110(I):return {g:I[g]for g,d,n in GROUPS}
def ci147_verify_previous_source_endpoint(S,endpoint,q,H,EP,COUNTS):
 source=endpoint["index"];origin=endpoint["origin"];I=source
 need(endpoint["endpoint"]==q["current_endpoint"]==EP,"exact old unified source input domain, not an old execution report")
 need(source["limits"]==origin["limits"]==I["limits"]==LIMITS,"unchanged complete fourteen native limits")
 need(all(source[k]==origin[k]==I[k]==v for k,v in COUNTS.items()),"all complete actual current counts")
 selected=endpoint["selected_index"];old_current=endpoint["original_current_endpoint"]
 old_matching=endpoint["previous_matching_endpoint"];numeric=endpoint["numeric_endpoint"];smallint=endpoint["unified_semantic_inputs"]["smallint"]
 need(all(len(x)==16 for e in(endpoint,old_current,old_matching,numeric,smallint)for x in(e["index"],e["origin"]))and len(selected)==18,"all complete current and ancestor16 indexes and selected18")
 need(source["original_index"]==EP["original_index"]and source["parent_index"]==origin["parent_index"]==origin["original_index"]==numeric["endpoint"]["source_index"],
  "entire merged-to-numeric ancestry")
 for before,after in ((smallint,numeric),(old_current,smallint),(old_current,old_matching)):
  need(after["index"]["original_index"]==after["endpoint"]["original_index"]
   and after["index"]["parent_index"]==after["origin"]["parent_index"]==after["origin"]["original_index"]==before["endpoint"]["source_index"],"each complete historical numeric/matching ancestry link")
 need(old_current["index"]["parent_index"]==old_current["origin"]["parent_index"]==old_current["origin"]["original_index"]==q["current_relation"]["selected_index"],"complete original canonical16 and selected18 ancestry")
 lineage=endpoint["matching_inspection_lineage"]
 need(lineage["current_endpoint"]==EP and lineage["original_endpoint"]==numeric["endpoint"]
  and lineage["previous_matching_endpoint"]==old_matching["endpoint"]and lineage["original_canonical_endpoint"]==old_current["endpoint"]
  and lineage["unchanged_members"]==109 and len(lineage["changed_members"])==1
  and lineage["previous_matching_unchanged_members"]==102 and len(lineage["previous_matching_changed_members"])==8,
  "both complete independently recalculated merged source lineage domains")
 for g,d,count in GROUPS:
  need(len(I[g])==count and set(I[g])==set(source[g]),"every SOURCE-written original member role")
  for name,row in I[g].items():
   raw=S.read(row["path"],row)
   need(raw==endpoint["after"][g][name]and ident(row)==ident(source[g][name])==ident(endpoint["actual_local_members"][g][name]),
    "every whole canonical, materialized and SOURCE-written member identical")
 need(sum(v["bytes"]for g in endpoint["actual_local_members"].values()for v in g.values())==32994456,"all current110 bytes independently added")
 Prior,prior_q=H.prior_environment(q,S.read);prior=Prior.load_endpoint(prior_q,S.read)
 endpoint["prior_helper"]=Prior;endpoint["prior_request"]=prior_q;endpoint["prior_endpoint"]=prior
 # H.load_endpoint already holds the complete old-matching static read plan; never replace it with a narrower prior47 plan.
 need(set(r["path"]for r in Prior.static_input_plan(prior_q,prior))<=set(r["path"]for r in endpoint["original_static_plan"]),"all original prior47 input roles remain in the complete old matching plan")
 return endpoint

def current_endpoint(S,r,I,current):
 H=current["modules"]["helper"];q=current["static"]
 need({k:r[k]for k in EP}=={k:I[k]for k in EP}==q["current_endpoint"]==EP,"same complete current canonical, origin and member-map endpoint")
 prepared=H.prepare_physical_binding(q,S.read)
 endpoint=prepared["endpoint"];source=endpoint["index"];origin=endpoint["origin"]
 old=endpoint["ci_previous_unified_endpoint"];old_q=endpoint["ci_previous_unified_request"];Old=endpoint["ci_previous_unified_helper"]
 old=ci147_verify_previous_source_endpoint(S,old,old_q,Old,old_q["current_endpoint"],dict(Old.K["counts"]))
 need(source["limits"]==origin["limits"]==I["limits"]==LIMITS,"unchanged complete fourteen native limits")
 need(all(source[k]==origin[k]==I[k]==v for k,v in COUNTS.items()),"all complete actual current147 counts")
 need(endpoint["profile"]["source_origin_index"]==pin(endpoint["origin_raw"]) and endpoint["map"]["canonical_profile"]==pin(endpoint["profile_raw"]),"entire canonical110 profile and map")
 for g,d,count in GROUPS:
  need(len(I[g])==count and set(I[g])==set(source[g]),"every SOURCE-written original member role")
  for name,row in I[g].items():
   raw=S.read(row["path"],row)
   need(raw==endpoint["after"][g][name] and ident(row)==ident(source[g][name])==ident(endpoint["actual_local_members"][g][name]),"every whole canonical, materialized and SOURCE-written member identical")
 need(sum(v["bytes"]for g in endpoint["actual_local_members"].values()for v in g.values())==32967803,"all current110 bytes independently added")
 for name in("prior_helper","prior_request","prior_endpoint"):endpoint[name]=old[name]
 endpoint["ci_outer_physical_context"]=prepared["physical_context"]
 endpoint["ci_outer_complete_prior_delta"]=prepared["prior47_function_delta"]
 need(set(r["path"]for r in old["original_static_plan"])<=set(r["path"]for r in endpoint["original_static_plan"]),"all original historical static roles retained")
 return endpoint

def bind_inputs(S,here,manifest,q,AIIO):
 cirow=dict(path=str(here/"CURRENT_INPUTS.json"),**manifest["files"]["CURRENT_INPUTS.json"]);ci=read_json(S,cirow)
 need(ci["legacy_controls"]==str(LEGACY)and ci["current_endpoint"]==EP and ci["resource"]==RESOURCE,"entire explicit current/legacy scope")
 need(ident(ci["support"])==SUPPORT and set(ci["modules"])==set(CONTROL_PINS)
      and all(ident(ci["modules"][n])==p for n,p in CONTROL_PINS.items()),"whole frozen current controls")
 need(ci["source"]==dict(path=str(here/"SOURCE_CURRENT.py"),**manifest["files"]["SOURCE_CURRENT.py"])and ident(ci["source"])==SOURCE_CURRENT,"exact actual SOURCE script")
 P=module(S,ci["support"],SUPPORT,"_current_outer_support")
 source_raw=S.read(ci["source"]["path"],ci["source"])
 current=P.load_inputs(ci,cirow,Path(ci["source"]["path"]),source_raw,S.read)
 lm=current["legacy_manifest"]
 need({p.relative_to(AIIO.directory(LEGACY)).as_posix()for p in AIIO.directory(LEGACY).rglob("*")if p.is_file()}==set(lm["files"])|{"CONTROL_MANIFEST.json"},"closed original445 controls and manifest remain at original paths")
 for n,row in lm["files"].items():S.read(LEGACY/n,row)
 c=current["static"]["construction"]
 def group_root(groups):
  first=next(iter(groups["source82"].items()));suffix="/source82/"+first[0];path=first[1]["path"]
  need(path.endswith(suffix),"entire original group path");root=path[:-len(suffix)]
  for g,d,count in GROUPS:
   need(len(groups[g])==count and all(r["path"]==str(Path(root)/d/n)for n,r in groups[g].items()),"all complete group locators under one actual original root")
  return root
 need(group_root(c["base_members"])==c["base_root"],"original donor root")
 argv=["/usr/bin/python3","-I","-S","-B",ci["source"]["path"],"--package",str(LEGACY/"component"),
       "--base-assembly",c["base_root"],"--base-index",c["base_index"]["path"],
       "--physical-parent-assembly",group_root(c["physical_parent_members"]),
       "--physical-parent-index",c["physical_parent_index"]["path"],"--output",q["proposal_output"],
       "--current-inputs",cirow["path"],"--io-bindings",str(here/"IO_BINDINGS.json")]
 need(q["stage"]["name"]=='r54-unified-matching-copy-phase64-source-v1'and q["stage"]["unit"]==UNIT
      and q["stage"]["script"]=="SOURCE_CURRENT.py"and q["stage"]["command"]==argv
      and q["stage"]["timeout_seconds"]==180 and q["stage"]["memory_max_bytes"]==2147483648,"one exact current SOURCE CLI and unchanged original budget")
 original_row=current["original_source"]
 O=module(S,original_row,dict(bytes=46957,sha256="0c91b110f862e81b87ec960c02059ef1b4fbff6b28c102c0c083c23bd03a40d2"),"_original_source_definitions_only")
 current["expected_source_argv"]=argv
 return P,current,O
def verify_read_roles(S,r,I,current,O,initial,final_reads):
 lm=current["legacy_manifest"];c=current["static"]["construction"]
 def old_json(n):return parse(S.read(LEGACY/n,lm["files"][n]))
 core_config=old_json("FULL_SEMANTIC_INPUTS.json");query_input=old_json("QUERY_FIXED_INPUTS.json");root_input=old_json("ROOT_INPUTS.json")
 component=old_json("component/MANIFEST.json");model_inputs=old_json("MODEL_SOURCE_INPUTS.json");obligation=old_json("SEMANTIC_OBLIGATIONS.json")
 package=LEGACY/"component";jobs={}
 jobs["semantic35"]=[(LEGACY/"semantic_core"/n,p)for n,p in core_config["files"].items()]
 jobs["query163"]=[(LEGACY/"query_core"/n,p)for n,p in query_input["files"].items()]
 jobs["root12"]=[(LEGACY/"root_component"/n,p)for n,p in root_input["files"].items()]
 jobs["component26"]=[(package/n,p)for n,p in component["files"].items()]
 donor=read_json(S,c["base_index"]);parent=read_json(S,c["physical_parent_index"]);seen={}
 for label,index,rows in(("donor",donor,c["base_members"]),("physical",parent,c["physical_parent_members"])):
  for g,d,count in GROUPS:
   need(set(index[g])==set(rows[g])and len(rows[g])==count,"all original initial endpoint members")
   calls=[]
   for n,p in index[g].items():
    actual=rows[g][n];need(ident(actual)==ident(p),"original source row and selected physical locator bytes")
    calls.append((actual["path"],p));seen[actual["path"]]=ident(p)
   jobs[label+"_"+g]=calls
 jobs["candidate110"]=[(p["path"],p)for g,d,count in GROUPS for n,p in I[g].items()]
 need(list(jobs)==list(O.INITIAL_READ_POPULATIONS),"all original eleven role groups retained")
 for batch in initial["batches"]:
  expected=[O.initial_read_key(tuple(x))for x in jobs[batch["scope"]]]
  need([x["call"]for x in batch["rows"]]==expected,"each complete original initial role and full expected argument")
 blobs={n:None for n in component["files"]};blobs.update({"LOCK.json":None,"MANIFEST.json":None})
 args=dict(q=types.SimpleNamespace(base_index=Path(c["base_index"]["path"]),physical_parent_index=Path(c["physical_parent_index"]["path"])),
  here=LEGACY,root_dir=LEGACY/"root_component",root_program=None,root_input_raw=None,root_fixed=root_input["files"],root_input=root_input,
  core_program=None,core_input_raw=None,core_contract_raw=None,core_task_program=None,core_root=LEGACY/"semantic_core",
  core_fixed=core_config["files"],core_config=core_config,query_root=LEGACY/"query_core",query_fixed=query_input["files"],query_input=query_input,
  query_program=None,query_gate_program=None,query_task_program=None,query_input_raw=None,physical_parent_raw=None,seen=seen,ix=None,
  model_code=None,model_input_raw=None,model_inputs=model_inputs,fixed_model_index=None,obligation_raw=None,obligation=obligation,historical=None,
  blobs=blobs,package=package,after_rows=all110(I),root_joint=None)
 expected=O.final_readback_plan(**args)
 keys=[O.initial_read_key(tuple(x))for x in expected]
 need(len(keys)==587 and [x["call"]for x in final_reads["rows"]]==keys,"entire unchanged original587 plan with current110 endpoint")
 for row in final_reads["rows"][:477]:
  call=row["call"]
  if call["arity"]==1:
   rel=Path(call["path"]).relative_to(LEGACY).as_posix()
   need(row["result"]==lm["files"][rel],"every no-argument component read independently bound to the complete original manifest")
 need(sum(x["result"]["bytes"]for x in final_reads["rows"][:477])==78620494
      and sum(x["result"]["bytes"]for x in final_reads["rows"][477:])==32967803
      and final_reads["total_read_bytes"]==111588297,"entire unchanged477 byte sum and current110-only delta")
 need(111446653-32826159+32967803==111588297,"explicit original to current read-total relation")
 return dict(original_initial_roles=566,original_final_roles=587,unchanged_first477_bytes=78620494,
  current_final110_bytes=32967803,original_final110_bytes=32826159,complete_current_final_bytes=111588297,
  original_final_plan_called_without_model_or_process=True)

def verify_core_collection(S,r,I,current):
 T=current["modules"]["core_task"];ci=current["q"]
 early=read_json(S,r["core_group_actual"]);a=read_json(S,early["actual"]);waited=read_json(S,early["wait4"])
 invocation=read_json(S,early["input"]);grant=read_json(S,early["gate"]);collection=read_json(S,early["ordered_collection_readback"])
 manifest_raw=S.read(ci["core_assets"]["path"],ci["core_assets"]);assets=parse(manifest_raw)
 expected_controls=dict(schema="r47.current47.core-control-binding.v1",manifest=ci["core_assets"],source=ci["source"],core=ci["modules"]["core"],source_unit=UNIT)
 need(invocation["controller"]==ci["modules"]["core_task"]and invocation["source"]==ci["source"]and invocation["core"]==ci["modules"]["core"]
      and invocation["current_controls"]==expected_controls and invocation["all_current_inputs"]==T.current_asset_rows(assets),"whole actual Core invocation and every current control")
 need(invocation["physical_all110"]==all110(I)and invocation["expected_counts"]==COUNTS and invocation["original14_limits"]==LIMITS
      and invocation["expected_semantic_runtime"]==SEMANTIC and invocation["core_physical_runtime"]==invocation["current_physical_runtime"]==PHYSICAL
      and invocation["outer_resource"]==RESOURCE and invocation["parent_argv"]==current["expected_source_argv"],"complete actual current physical and semantic endpoints")
 need(a["pid"]==a["process_group"]==waited["pid"]and waited["exit_code"]==0 and waited["direct_child_reaped"]is True
      and waited["both_streams_EOF"]is True and waited["descendants_at_child_exit"]==waited["live_descendants_after_cleanup"]==[],"entire Core process group terminal and descendant collection")
 need(a["ppid"]==invocation["parent_pid"]and a["initial_cgroup"]==a["final_cgroup"]==invocation["parent_cgroup"]
      and a["initial_cgroup"]["path"].endswith("/"+UNIT)and a["initial_cgroup"]["memory_max"].strip()=="2147483648","exact original shared SOURCE cgroup")
 need(grant["input"]==early["input"]and grant["launch"]==early["launch"]and grant["source"]==ci["source"]
      and grant["current_controls"]==expected_controls and grant["current_asset_manifest"]==pin(manifest_raw)
      and grant["parent_pid"]==invocation["parent_pid"]and grant["child_pid"]==grant["child_process_group"]==a["pid"]
      and grant["parent_cgroup"]==a["initial_cgroup"]and grant["outer_resource"]==RESOURCE,"complete actual gate invocation and exact process identities")
 for name in("stdout","stderr"):
  need(waited[name]["path"]==str(Path(early["actual"]["path"]).parent/(name+".log")),"exact Core stream path")
  S.read(waited[name]["path"],waited[name])
 config=parse(S.read(LEGACY/"FULL_SEMANTIC_INPUTS.json",current["legacy_manifest"]["files"]["FULL_SEMANTIC_INPUTS.json"]))
 expected_fixed={n:dict(path=str(LEGACY/"semantic_core"/n),**p)for n,p in config["files"].items()}
 need(invocation["all35_original_inputs"]==expected_fixed and len(expected_fixed)==35,"all original35 input locators and bytes")
 fixed={n:S.read(row["path"],row)for n,row in expected_fixed.items()}
 holder=types.SimpleNamespace(root=Path(early["actual"]["path"]).parent,read=S.read,wait=lambda:waited,authorized=True,
  pid=a["pid"],parent_pid=invocation["parent_pid"],input_pin=early["input"],launch_pin=early["launch"],
  cg=invocation["parent_cgroup"],grant=early["gate"],grant_raw=S.read(early["gate"]["path"],early["gate"]),
  controls=expected_controls,manifest_raw=manifest_raw,manifest=assets,current_inputs=T.current_asset_rows(assets),
  expected_semantic=SEMANTIC,expected_core_physical=PHYSICAL,fixed=fixed,fixed_root=LEGACY/"semantic_core",
  controller_path=Path(ci["modules"]["core_task"]["path"]),controller_raw=S.read(ci["modules"]["core_task"]["path"],ci["modules"]["core_task"]),
  core_path=Path(ci["modules"]["core"]["path"]),core_raw=S.read(ci["modules"]["core"]["path"],ci["modules"]["core"]),
  source_path=Path(ci["source"]["path"]),source_raw=S.read(ci["source"]["path"],ci["source"]),
  qraw=S.read(early["input"]["path"],early["input"]),wait_pin=early["wait4"],receipt=None)
 jobs,original_jobs=T.CoreGroupTask.collection_plan(holder)
 keys=[T.collection_key(tuple(x))for x in jobs];old_keys=[T.collection_key(tuple(x))for x in original_jobs]
 need(collection["schema"]=="r47.current47.complete-core-collection-readback.v1"
      and collection["status"]=="PASS_ALL_ORIGINAL77_AND_CURRENT_TERMINAL_COLLECTION_READS"
      and collection["logical_reads"]==len(keys)==85+len(holder.current_inputs)==138 and collection["original_logical_roles"]==len(old_keys)==77
      and collection["max_workers"]==collection["maximum_pending"]==4,"complete current138 with all original77 logical roles and two exact current getter proof reads")
 for k in("all_workers_joined","original_reader_unchanged","all_original_collector_predicates_retained","no_input_or_result_cache","all_logical_roles_retained"):need(collection[k]is True,"original Core collection obligation "+k)
 need([x["index"]for x in collection["rows"]]==list(range(138))
      and [x["call"]for x in collection["rows"]]==keys,"every actual current collection call and argument")
 indices=[];at=0
 for key in old_keys:
  while at<len(keys)and keys[at]!=key:at+=1
  need(at<len(keys),"every original Core role occurs in original relative order")
  indices.append(at);at+=1
 need(collection["original_role_indices"]==indices
      and collection["total_read_bytes"]==sum(x["result"]["bytes"]for x in collection["rows"]),"independently derived original77 subsequence and complete byte sum")
 cursor=0
 def replay_read(*args):
  nonlocal cursor
  need(cursor<138 and T.collection_key(args)==keys[cursor],"same complete original collector read call")
  raw=S.read(*args);need(pin(raw)==collection["rows"][cursor]["result"],"every actual collection result independently read in full")
  cursor+=1;return raw
 holder.read=replay_read
 core,projection=T.CoreGroupTask._complete_original(holder)
 need(cursor==138 and holder.receipt=={k:v for k,v in early.items()if k!="ordered_collection_readback"},"entire frozen pure collector reproduced with no task construction or model execution")
 need(core==read_json(S,r["historical_semantic_core"])and core["schema"]=="r47.current47.five-complete-original-populations.v1"
      and core["original_Owner_baseline_function_count"]==4456 and core["root_component_scope"]=="Historical e09, prior47 and original130/132/134 complete relations retained; current147+14 reconstructs all4470 semantic definitions.","entire40-field current result and explicit legacy reference")
 need(projection==r["full_source_inverse"]==r["proofs"]["COMPLETE_CURRENT_STATIC_CONSTRUCTION.json.zlib"],"one complete current33 and147plus14 construction; old P8 and prior47 proofs remain separately named")
 need(core["compiler_executed"]is False and core["native_executed"]is False and core["prior_qualification_transferred"]is False,"no later or inherited Core qualification")
 need(grant["all110"]==all110(I)and grant["counts"]==COUNTS and grant["physical_gate_proof"]==r["proofs"]["PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib"]
      and grant["parent_gate_returned"]is True and early["gate"]==r["actual_physical_gate_grant"],"entire actual current physical gate authority")
 need(grant["gate_context_fields"]==list(T.GATE_FIELDS)and grant["all_seven_context_outputs_retained_in_parent"]is True
      and r["all_seven_original_context_outputs_retained"]is True,"all seven complete original physical context outputs")
 proof=T.unpack_gate(S.read,grant["physical_gate_proof"]);shape=proof["physical"]
 need(shape["counts"]==COUNTS and shape["original_limits"]==LIMITS and len(shape["unit_comparisons"])==64
      and shape["all64_original14"]is True and shape["original_native_ssa_limit"]==2047
      and shape["all_declared_names_unique"]is True and shape["all_CFGs_reachable"]is True and shape["physical_source_not_projected"]is True,"all current64 original native predicates")
 need(proof["original_SSA"]["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and proof["original_SSA"]["maximum_highest_slot"]<=2047
      and proof["original_SSA"]["aggregate_functions"]==4470 and proof["original_SSA"]["unit_function_instances"]==4498
      and proof["full_declarations"]["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"
      and proof["full_CFG"]["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and proof["full_CFG"]["aggregate_functions"]==4470
      and proof["full_CFG"]["unit_function_instances"]==4498,"entire current SSA, declaration and CFG populations")
 return core,a,proof,dict(logical_reads=138,original_logical_roles=77,original_role_indices=indices,
  all_complete_call_arguments_and_results_rechecked=True,frozen_complete_collector_reexecuted_as_pure_reader=True,new_process_or_model_started=False)
def verify_query_collection(S,r,I,current,core_actual):
 T=current["modules"]["query_task"];ci=current["q"];qr=read_json(S,r["query_group_actual"])
 a=read_json(S,qr["actual"]);waited=read_json(S,qr["wait4"]);invocation=read_json(S,qr["input"])
 need(invocation["controller"]==ci["modules"]["query_task"]and invocation["physical_all110"]==all110(I)
      and invocation["counts"]==COUNTS and invocation["current_physical_runtime"]==PHYSICAL
      and invocation["page_cursor"]==dict(current_endpoint=EP,page_inputs=current["query"]["page_inputs"])
      and invocation["outer_resource"]==RESOURCE and invocation["parent_argv"]==current["expected_source_argv"],"whole current Query invocation and page-cursor controls")
 need(a["pid"]==waited["pid"]and a["ppid"]==core_actual["ppid"]and waited["exit_code"]==0 and waited["both_streams_EOF"]is True
      and a["initial_cgroup"]==a["final_cgroup"]==core_actual["initial_cgroup"]
      and a["initial_cgroup"]["path"].endswith("/"+UNIT)and a["initial_cgroup"]["memory_max"].strip()=="2147483648","all actual models share one original SOURCE budget")
 need(qr["same_original_cgroup"]is True and qr["original180_seconds_total"]is True and qr["memory_max_bytes"]==2147483648,"original complete Query resource receipt")
 for name in("stdout","stderr"):
  need(waited[name]["path"]==str(Path(qr["actual"]["path"]).parent/(name+".log")),"exact Query stream path")
  S.read(waited[name]["path"],waited[name])
 config=parse(S.read(LEGACY/"QUERY_FIXED_INPUTS.json",current["legacy_manifest"]["files"]["QUERY_FIXED_INPUTS.json"]))
 expected={n:dict(path=str(LEGACY/"query_core"/n),**p)for n,p in config["files"].items()}
 need(invocation["all163_original_inputs"]==expected and len(expected)==163,"every complete original Query input")
 fixed={n:S.read(row["path"],row)for n,row in expected.items()}
 holder=types.SimpleNamespace(root=Path(qr["actual"]["path"]).parent,read=S.read,wait=lambda:waited,pid=a["pid"],parent_pid=a["ppid"],
  cg=invocation["parent_cgroup"],q=invocation,input_pin=qr["input"],launch_pin=qr["launch"],wait_pin=qr["wait4"],
  controller_path=Path(ci["modules"]["query_task"]["path"]),controller_raw=S.read(ci["modules"]["query_task"]["path"],ci["modules"]["query_task"]),
  qraw=S.read(qr["input"]["path"],qr["input"]),fixed=fixed,fixed_root=LEGACY/"query_core",receipt=None)
 query=T.QueryGroupTask.complete(holder)
 need(holder.receipt==qr and query==read_json(S,r["query_models"]),"entire frozen Query collector and all artifact readbacks reproduced without a new task")
 original,now=T.checked_page_cursor_layers(query,PHYSICAL,invocation["page_cursor"],a["pid"],a["initial_cgroup"])
 for k in("reference_all110_equal_independent_corner","original_complete_callables_and_VM_unchanged","whole_proofs_equal_original","all163_inputs_unchanged","physical_source_not_projected"):need(original[k]is True,"complete original Query predicate "+k)
 need(original["qualification_transferred"]is False and original["native_qualification"]is None and original["outer_SOURCE_budget"]==RESOURCE,"original four-model qualification boundary")
 need(read_json(S,now["original_result"])==original and read_json(S,now["record"])=={k:v for k,v in now.items()if k!="record"},"entire persisted original and current Query layers")
 return query,dict(original_populations=invocation["populations"],current_full_function_cases=67,current_descriptors=65535,current_page_tails=256,
  current_target_closure=395,current_namespace=4470,factory_binding_negatives=12,
  semantic_negatives=6,binding_negatives=6,same_process=a["pid"],same_cgroup=a["initial_cgroup"],new_process_or_model_started=False)
LEGACY_NUMERIC=dict(changed_old_functions_from_ef9b=43,changed_functions_from_actual_FP8_parent=6,new_functions_from_ef9b=1,
  new_functions_from_actual_FP8_parent=0,other4416_ef9b_functions_unchanged=True,other4454_FP8_parent_functions_unchanged=True,
  all_original_ABI_preserved=True,changed_source_files=37,changed_client_files_from_ef9b=2,
  other26_clients_unchanged_from_actual_FP8_parent=True,other26_client_files_unchanged_from_ef9b=True,
  all110_both_orders_equal=True,all110_both_inverses_equal_parent=True,exact32_original_P8_table_unchanged=True,
  all4427_nonquery_nongetter_model_bodies_and_calls_unchanged=True,complete_query_whole_body_projection_explicit=True,
  changed_functions_from_c6d8=4,other4456_c6d8_functions_unchanged=True,changed_source_files_from_c6d8=5,
  changed_client_files_from_c6d8=2,all103_other_c6d8_files_unchanged=True,exact_e09_physical110=True,
  original_diagnostic_external_calls=25249,recomputed_all64_external_calls=25246,diagnostic_qualification_transferred=False,
  owner_current_function_rows=19,all_four_root_HIA_bodies_retained_in_models=True,root_after_FP8_dependency_retained=True)

def verify_legacy_reference(S,r,current):
 legacy=read_json(S,r["legacy_e09_reference"]);q=current["static"];old=read_json(S,q["files"]["e09_index"])
 need(legacy["schema"]=="r47.page-cursor.complete-legacy-e09-construction-reference.v1"
      and legacy["status"]=="PASS_COMPLETE_LEGACY_E09_CONSTRUCTION_REFERENCE_ONLY"
      and legacy["full_SOURCE_admission"]is None and legacy["current_source_qualification_transferred"]is False
      and legacy["source_index"]==q["files"]["e09_index"]and ident(legacy["source_index"])==dict(bytes=38509,sha256="7082130c5ff7d8a5cb8f5945699e14e24a1d474151855b10713bbcdf3bd71f73"),"explicit complete old reference without current qualification")
 need(legacy["counts"]==dict(functions=4460,blocks=44257,instructions=211191,external_calls=25246,unit_count=64)
      and legacy["original_numeric_scope_predicates"]==LEGACY_NUMERIC,"all original numeric/body/client predicates preserved in their actual legacy scope")
 need(not(set(LEGACY_NUMERIC)&set(r)),"legacy numeric predicates are not labeled current physical scope")
 root_input=parse(S.read(LEGACY/"ROOT_INPUTS.json",current["legacy_manifest"]["files"]["ROOT_INPUTS.json"]))
 before_raw=S.read(LEGACY/"root_component/C6D8_SOURCE_INDEX.original.json",root_input["files"]["C6D8_SOURCE_INDEX.original.json"]);before=parse(before_raw)
 target=S.read(LEGACY/"root_component/E09_DIAGNOSTIC_SOURCE_INDEX.original.json",root_input["files"]["E09_DIAGNOSTIC_SOURCE_INDEX.original.json"])
 need(parse(target)==old and pin(target)==root_input["target_index"]and pin(before_raw)==root_input["parent_index"],"both entire original root endpoints")
 correction=parse(S.read(LEGACY/"root_component/DIAGNOSTIC_COUNT_CORRECTION.json",root_input["diagnostic_index_count_correction"]))
 need(old["external_calls"]==25249 and correction["edits"]==[dict(pointer="/external_calls",before=25249,after=25246)]
      and old["full_SOURCE_admission"]is None and old["qualification"]is None,"original diagnostic scalar and lack of qualification remain unchanged")
 inverse=packed(S,legacy["full_source_inverse"])
 need(inverse["schema"]=="r47.e09.complete110-source-inverse.v1"and inverse["before_index"]==before
      and inverse["after_index"]==old and set(inverse["groups"])=={g for g,d,n in GROUPS},"both whole historical indexes and entire inverse membership")
 changed=0
 for g,d,count in GROUPS:
  need(set(inverse["groups"][g])==set(old[g])==set(before[g])and len(old[g])==count,"complete original root110 groups")
  for n,row in inverse["groups"][g].items():
   a,b=ident(before[g][n]),ident(old[g][n])
   need(row["before"]==a and row["after"]==b,"all original110 before/after pins")
   if row["changed"]:
    need(a!=b and pin(row["before_utf8"].encode())==a and pin(row["after_utf8"].encode())==b
         and row["unchanged_bytes_source"]is None,"entire changed original member bodies")
    changed+=1
   else:need(a==b and row["unchanged_bytes_source"]=="candidate","entire original unchanged member identity")
 need(changed==7 and inverse["all103_other_files_byte_equal"]is True and inverse["all26_other_clients_byte_equal"]is True
      and inverse["all110_forward_inverse"]is True,"all original seven changed and103 unchanged member relations")
 need(legacy["root_component"]==current["modules"]["helper"].K["root_program"],"entire original root integration identity")
 S.read(LEGACY/"ROOT_INTEGRATION.py",legacy["root_component"])
 for n in("root_inputs","root_composition","root_model_relation","original_FP8_inverse","original_query_inverse","original_projection"):
  value=legacy[n]
  if "compressed"in value:packed(S,value)
  else:S.read(value["path"],value)
 return legacy,old
def verify_prior47_construction_bytes(S,proof,prior_q,endpoint,legacy_index,H):
 F=H.fixed_files(prior_q,S.read);value=packed(S,proof)
 current=dict(static=prior_q);I=endpoint["actual_local_members"];EP=endpoint["endpoint"]
 PHYSICAL={"bytes":15692695,"sha256":"25e2b5b38bb224baa356889c1b62d4b913039f251f3bec31cffb4e510a07962e"}
 SEMANTIC={"bytes":15708918,"sha256":"d259a9809f0d54988447bddcc6201d174a8b9d59226eda97e713bcf59051557c"}
 need(value["schema"]=="r47.page-cursor.complete-current-static-semantic-construction.v1"
      and value["status"]=="PASS_COMPLETE_CURRENT_SOURCE_CONSTRUCTION_ONLY"and value["current_endpoint"]==EP
      and value["physical_runtime"]==PHYSICAL and value["semantic_runtime"]==SEMANTIC and value["owner_baseline"]==BASELINE
      and value["current_function_count"]==4461 and value["original_baseline_count"]==4456
      and value["owner_function_rows"]==70 and value["owner_helper_rows"]==5,"entire current source-construction domain")
 need(set(value["full_raw_indexes"])=={"legacy_e09_index","canonical_source_index","original_source_index"},"all three complete unmodified raw indexes")
 expected=dict(legacy_e09_index=(current["static"]["files"]["e09_index"],current["static"]["files"]["e09_index"],legacy_index),
  canonical_source_index=(EP["source_index"],endpoint["map"]["original_index_bytes"],endpoint["index"]),
  original_source_index=(EP["original_index"],endpoint["map"]["original_origin_index_bytes"],endpoint["origin"]))
 for name,(row,local,obj)in expected.items():
  record=value["full_raw_indexes"][name]
  need(set(record)=={"row","local_copy","whole_utf8","parsed"}and record["row"]==row and record["local_copy"]==local,"entire canonical/local raw-index provenance")
  raw=record["whole_utf8"].encode()
  need(pin(raw)==ident(row)==ident(local)and raw==S.read(local["path"],local)
       and parse(raw)==record["parsed"]==obj,"every original index byte, JSON field and locator")
 actual={g:{n:S.read(row["path"],row)for n,row in I[g].items()}for g,d,count in GROUPS}
 parent,prior,page_inverse=H.inverse_page_cursor(actual,endpoint["origin"],endpoint["index"],F)
 need(enc(page_inverse)==enc(value["complete_current_page_cursor_inverse"]),"complete original12 edits, three member inverses and107 unchanged members independently recalculated")
 prior_delta=parse(F["source_delta"]);need(value["complete_e09_to_prior_whole_functions"]==prior_delta,"entire frozen original63+1 function and110 member relation")
 delta=value["complete_e09_to_current_function_delta"];rows={row["function"]:row for row in delta["rows"]}
 need(len(rows)==len(delta["rows"])==4461 and delta["legacy_functions"]==4460 and delta["current_functions"]==4461
      and delta["removed"]==[]and delta["unchanged"]==4396 and len(delta["changed"])==64 and len(delta["added"])==1
      and delta["changed"]==sorted(set(prior_delta["changed"])|{H.TARGET})and delta["added"]==sorted(prior_delta["added"])
      and [x["function"]for x in delta["rows"]]==sorted(rows),"entire sorted current64+1 function population")
 for n,row in rows.items():
  if n in prior_delta["changed"]:
   old=prior_delta["changed"][n]
   need(row["before"]==ident(old["before"])and row["after"]==ident(old["after"])
        and pin(old["before"]["text"].encode())==row["before"]and pin(old["after"]["text"].encode())==row["after"]
        and old["ABI_unchanged"]is True,"entire prior changed function bodies and retained ABI")
  elif n==H.TARGET:need(row["before"]==pin(F["query_before"])and row["after"]==pin(F["query_after"]),"one complete additional Query body")
  elif n in prior_delta["added"]:
   added=prior_delta["added"][n];need(row["before"]is None and row["after"]==ident(added)==pin(added["text"].encode()),"entire added helper")
  else:need(row["before"]==row["after"]and row["before"]is not None,"all4396 complete unchanged function identities")
 need(len(prior_delta["original47_body_pins"])==47 and all(rows[n]["after"]==ident(p)for n,p in prior_delta["original47_body_pins"].items()),"all original47 current body identities")
 seen=set()
 for row in prior_delta["member_rows"]:
  g,n=row["group"],row["name"];need((g,n)not in seen,"one complete old-to-prior member row");seen.add((g,n))
  need(ident(row["before"])==ident(legacy_index[g][n])and ident(row["after"])==pin(prior[g][n])
       and row["changed"]==(ident(row["before"])!=ident(row["after"])),"all complete old and prior source member identities")
 need(seen=={(g,n)for g,d,c in GROUPS for n in I[g]},"all110 old-to-prior relations")
 original_projection=parse(F["projection"]);projections=value["complete33_current_projections"]
 need(len(projections)==33 and {x["function"]for x in projections}==set(original_projection["functions"]),"all original33 projection rows")
 semantic=actual["source82"][RP]
 for row in projections:
  n=row["function"];fixed=original_projection["functions"][n];a=row["current_physical"]["text"].encode();b=row["semantic"]["text"].encode()
  need(row["semantic"]==fixed["semantic"]and row["previous_physical"]==fixed["physical"]
       and pin(a)==ident(row["current_physical"])and pin(b)==ident(row["semantic"])
       and a==(F["query_after"]if n==H.TARGET else fixed["physical"]["text"].encode()),"complete current physical and original semantic projection bodies")
  semantic=H.once(semantic,a,b,"whole current projection")
 need(semantic==F["semantic_reference"]and pin(semantic)==SEMANTIC,"entire current semantic runtime")
 reverse=semantic
 for row in reversed(projections):reverse=H.once(reverse,row["semantic"]["text"].encode(),row["current_physical"]["text"].encode(),"whole physical inverse")
 need(reverse==actual["source82"][RP],"entire current physical runtime restored");del reverse
 union=parse(F["union_spec"]);old_spec=parse(F["old_owner_spec"])
 need(value["complete70_plus5_union"]==union and len(union["functions"])==70 and len(union["new_helpers"])==5
      and union["parent_runtime"]==BASELINE and old_spec["parent_runtime"]==BASELINE,"whole original-baseline/current70+5 union")
 inverse=semantic;retained=[]
 for n,row in union["functions"].items():
  a,b=row["before"]["text"].encode(),row["after"]["text"].encode()
  need(pin(a)==ident(row["before"])and pin(b)==ident(row["after"]),"whole Owner union body identities")
  body=a
  for edit in row["exact_edits"]:body=H.once(body,edit["before"].encode(),edit["after"].encode(),"complete union forward")
  need(body==b,"entire union function forward")
  for edit in reversed(row["exact_edits"]):body=H.once(body,edit["after"].encode(),edit["before"].encode(),"complete union reverse")
  need(body==a,"entire union function inverse");inverse=H.once(inverse,b,a,"whole runtime union inverse")
  if n in old_spec["functions"]:
   old=old_spec["functions"][n];need(row["before"]==old["before"]and row["exact_edits"][:len(old["exact_edits"])]==old["exact_edits"],"every original19 full edit prefix")
   retained.append(n)
 removed=value["full_helper_removal_and_insertion_positions"]
 need(len(removed)==5 and {x["function"]for x in removed}==set(union["new_helpers"])
      and [x["function"]for x in removed]==sorted(union["new_helpers"],key=lambda n:semantic.index(union["new_helpers"][n]["text"].encode())),"all complete helpers at original actual removal order")
 for row in removed:
  body=row["whole_utf8"].encode();fixed=union["new_helpers"][row["function"]]
  need(body==fixed["text"].encode()and pin(body)==ident(row)==ident(fixed)and inverse.count(body)==1
       and inverse.index(body)==row["offset_after_prior_removals"],"entire helper bytes and actual whole-source position")
  at=row["offset_after_prior_removals"];inverse=inverse[:at]+inverse[at+len(body):]
 need(inverse==F["owner_baseline"]and pin(inverse)==BASELINE,"entire4456-function original baseline restored")
 for row in reversed(removed):
  at=row["offset_after_prior_removals"];body=row["whole_utf8"].encode();need(0<=at<=len(inverse),"original helper insertion offset")
  inverse=inverse[:at]+body+inverse[at:]
 for n,row in union["functions"].items():inverse=H.once(inverse,row["before"]["text"].encode(),row["after"]["text"].encode(),"whole union reconstruction")
 need(inverse==semantic and sorted(retained)==value["all19_original_edit_prefixes"]and len(retained)==19,"whole current semantic bytes and all original19 prefixes regenerated")
 clients={(x["group"],x["name"]):x for x in value["complete_four_client_source_relations"]}
 need(len(clients)==4 and set(clients)=={(g,n)for g in("client14","canonical_client14")for n in("heptatorch/_tensor.py","heptatorch/_rankn.py")},"four complete current client relations")
 for g in("client14","canonical_client14"):
  for n,body in actual[g].items():
   if (g,n)in clients:
    row=clients[(g,n)];need(pin(row["before"]["whole_utf8"].encode())==ident(row["before"])==ident(legacy_index[g][n])
     and row["after"]["whole_utf8"].encode()==body and ident(row["after"])==pin(body),"whole changed client before/after bytes")
   else:need(pin(body)==ident(legacy_index[g][n]),"all24 other entire client files unchanged")
 for k in("all24_other_current_client_files_equal_legacy","all4428_ordinary_current_bodies_and_calls_equal_physical","all_current_ABI_preserved",
          "whole_physical_semantic_inverse","whole_owner_baseline_semantic_inverse","original_source_indices_unmodified"):need(value[k]is True,"entire source relation predicate "+k)
 need(value["model_executed"]is False and value["compiler_executed"]is False and value["native_executed"]is False and value["full_SOURCE_admission"]is None,"pure construction never transfers model qualification")
 return value

def ci147_verify_previous_unified_physical(S,q,endpoint,static_gate,M,H,actual,cp,pp,delta,e09_delta,previous_rows,old_current,prior,legacy_index,EP,COUNTS):
 binding=static_gate["physical"]["complete_current_input_binding"]
 PG=module(S,q["physical_gate"],ident(q["physical_gate"]),"_unified_outer_complete_physical_gate")
 numeric=endpoint["numeric_endpoint"];old_matching=endpoint["previous_matching_endpoint"]
 B=dict(current_endpoint=EP,source_index_raw=endpoint["index_raw"],origin_index_raw=endpoint["origin_raw"],
  member_path_map_raw=endpoint["map_raw"],actual_local_members=endpoint["actual_local_members"],counts=COUNTS)
 whole_numeric=PG.unified_endpoint_relation(M,B,numeric,endpoint["unified_lineage_raws"],actual)
 old_parsed=M.parse_source(old_matching["after"]["source82"][RP])
 a,b,four=PG.unified_four_function_relation(M,old_matching["after"]["source82"][RP],actual["source82"][RP],old_parsed,cp)
 old_delta=H.function_delta(pp,old_parsed)
 need(len(old_delta["changed"])==65 and len(old_delta["added"])==9 and not old_delta["removed"]and old_delta["unchanged"]==4396,
  "all original previous matching65plus9 whole-function rows remain separately verified")
 four_names=set(four["prior_matching_to_unified"]["changed"])
 need(len(four_names)==4 and not(four_names&set(old_delta["changed"]))and set(delta["changed"])==set(old_delta["changed"])|four_names
  and delta["added"]==old_delta["added"]and delta["removed"]==old_delta["removed"]==[],
  "exact four additional complete HIA functions and every original65 change retained")
 old_e09_rows=[dict(function=name,before=previous_rows[name]["before"]if name in previous_rows else None,after=pin(old_parsed["definitions"][name]))for name in sorted(old_parsed["definitions"])]
 old_e09_delta=dict(legacy_functions=4460,current_functions=4470,added=[x["function"]for x in old_e09_rows if x["before"]is None],
  removed=[],changed=[x["function"]for x in old_e09_rows if x["before"]is not None and x["before"]!=x["after"]],
  unchanged=sum(x["before"]==x["after"]for x in old_e09_rows),rows=old_e09_rows)
 current_delta=dict(schema="r54.unified.complete-four-function-physical-delta.v1",**four,
  complete_prior47_to_current_function_delta=delta,complete_e09_to_current_function_delta=e09_delta)
 need(binding["schema"]=="r54.unified.complete-current-physical-input-binding.v1"and binding["current_endpoint"]==EP
  and binding["complete_numeric_to_merged_binding"]==whole_numeric==endpoint["matching_inspection_lineage"]["complete_numeric_to_merged_binding"]
  and binding["complete_physical_function_relation"]==current_delta
  and binding["complete_prior47_to_current_function_delta"]==delta and binding["complete_e09_to_current_function_delta"]==e09_delta,
  "entire new physical binding equals independently recomputed numeric/source/function relations")
 previous_shape=static_gate["physical"]["complete_previous_matching_gate"]
 old_matching_binding=binding["complete_previous_matching_binding"]
 need(previous_shape["complete_current_input_binding"]==old_matching_binding
  and previous_shape["counts"]==dict(functions=4470,blocks=44361,instructions=211340,external_calls=26478,unit_count=64)
  and previous_shape["all64_original14"]is True and previous_shape["original_limits"]==LIMITS
  and len(previous_shape["unit_comparisons"])==64 and previous_shape["original_native_ssa_limit"]==2047
  and previous_shape["all_declared_names_unique"]is True and previous_shape["all_CFGs_reachable"]is True
  and previous_shape["physical_source_not_projected"]is True and previous_shape["original_prior47_gate_reexecuted"]is True
  and static_gate["physical"]["all_previous_matching64_gates_reexecuted"]is True
  and static_gate["physical"]["four_whole_HIA_function_changes_bound"]is True,
  "complete actual original matching64 gate and all original14 SSA CFG predicates retained")
 old_binding=old_matching_binding["complete_original_c8fd_input_binding"]
 expected_members=[];expected_old_members=[]
 for group,directory,count in GROUPS:
  for name,row in old_matching["index"][group].items():
   canonical=old_current["index"][group][name];old_body=old_current["after"][group][name]
   expected_members.append(dict(group=group,name=name,before=canonical,after=row,whole_bytes_equal=old_body==old_matching["after"][group][name]))
   expected_old_members.append(dict(group=group,name=name,original=canonical,desktop=old_current["actual_local_members"][group][name],
    current=pin(old_body),prior47=pin(prior["after"][group][name]),legacy=ident(legacy_index[group][name])))
 need(old_matching_binding["schema"]=="r54.matching-inspection.current-physical-input-binding.v2"
  and old_matching_binding["current_endpoint"]==old_matching["endpoint"]
  and old_matching_binding["matching_inspection_lineage"]==old_matching["matching_inspection_lineage"]
  and old_matching_binding["unchanged_members"]==109
  and old_matching_binding["changed_members"]==old_matching["matching_inspection_lineage"]["changed_members"]
  and old_matching_binding["members"]==expected_members and len(expected_members)==110
  and sum(x["whole_bytes_equal"]for x in expected_members)==109,
  "every original matching/canonical whole-member comparison and one client change retained")
 need(old_binding["schema"]=="r54.c8fd.current-physical-input-binding.v1"
  and old_binding["current_endpoint"]==old_current["endpoint"]and old_binding["members"]==expected_old_members
  and old_binding["complete_prior47_to_current_function_delta"]==old_matching_binding["complete_prior47_to_current_function_delta"]==old_delta
  and old_binding["complete_e09_to_current_function_delta"]==old_matching_binding["complete_e09_to_current_function_delta"]==old_e09_delta,
  "entire original canonical binding and all4470 original matching delta rows independently checked")
 for original_binding in(binding,old_matching_binding,old_binding):
  for key in("every_current_member_bound_to_two_original_indexes","legacy_reconstructed_in_current_process","prior47_binding_reexecuted_in_current_process"):
   need(original_binding[key]is True,"original full physical binding predicate "+key)
  need(original_binding["historical_SOURCE_or_machine_qualification_transferred"]is False,"no original endpoint qualification transfer")
 for key in("all109_original_members_whole_byte_equal","all82_HIA_source_files_whole_byte_equal","complete_original_binding_reexecuted"):
  need(old_matching_binding[key]is True,"preserved original matching physical binding predicate "+key)
 need(binding["previous_matching_full_gate_reexecuted_in_current_process"]is True,"whole actual previous physical gate reexecuted")
 return dict(complete_binding=binding,all_original_unified_matching_canonical_predicates_reexecuted=True)

def verify_current_construction(S,r,I,current,endpoint,legacy_index,physical_proof):
 H=current["modules"]["helper"];q=current["static"];relation=q["current_relation"]
 value=packed(S,r["full_source_inverse"])
 need(value["schema"]=="r54.c8fd.complete-current-static-semantic-construction.v1"
  and value["status"]=="PASS_COMPLETE_CURRENT_SOURCE_CONSTRUCTION_ONLY"and value["current_endpoint"]==EP
  and value["physical_runtime"]==PHYSICAL and value["semantic_runtime"]==SEMANTIC and value["owner_baseline"]==BASELINE
  and value["current_function_count"]==4470 and value["original_baseline_count"]==4456
  and value["owner_function_rows"]==147 and value["owner_helper_rows"]==14,
  "complete actual current4470 construction and147plus14 original-baseline relation")
 need(value["matching_inspection_lineage"]==endpoint["matching_inspection_lineage"],
  "entire actual construction lineage equals freshly rerun original and current endpoints")
 old_current=endpoint["original_current_endpoint"];old_indexes=value["matching_original_current_raw_indexes"]
 need(set(old_indexes)=={"source","origin"},"both complete original current index envelopes retained")
 for name,key,obj in(("source","source_index","index"),("origin","original_index","origin")):
  row=old_current["endpoint"][key];record=old_indexes[name];raw=record["whole_utf8"].encode()
  need(set(record)=={"row","local_copy","whole_utf8","parsed"}and record["row"]==record["local_copy"]==row
   and pin(raw)==ident(row)and raw==S.read(row["path"],row)and parse(raw)==record["parsed"]==old_current[obj],
   "every original current index byte and ancestry field independently checked")
 Prior=endpoint["prior_helper"];prior_q=endpoint["prior_request"];prior=endpoint["prior_endpoint"]
 previous=verify_prior47_construction_bytes(S,value["complete_prior47_static_construction"],prior_q,prior,legacy_index,Prior)
 need(set(value["full_raw_indexes"])=={"legacy_e09_index","canonical_source_index","original_source_index"}
  and set(value["complete_ancestry_raw_indexes"])=={"selected_original18","prior47_canonical","prior47_origin"},
  "all six complete current and ancestry raw indexes")
 expected=dict(
  legacy_e09_index=(q["files"]["e09_index"],q["files"]["e09_index"],legacy_index),
  canonical_source_index=(EP["source_index"],endpoint["endpoint"]["source_index"],endpoint["index"]),
  original_source_index=(EP["original_index"],endpoint["endpoint"]["original_index"],endpoint["origin"]),
  selected_original18=(relation["selected_index"],relation["selected_index"],endpoint["selected_index"]),
  prior47_canonical=(prior["endpoint"]["source_index"],prior["map"]["original_index_bytes"],prior["index"]),
  prior47_origin=(prior["endpoint"]["original_index"],prior["map"]["original_origin_index_bytes"],prior["origin"]))
 for name,(row,local,obj)in expected.items():
  records=value["full_raw_indexes"]if name in value["full_raw_indexes"]else value["complete_ancestry_raw_indexes"]
  record=records[name];raw=record["whole_utf8"].encode()
  need(set(record)=={"row","local_copy","whole_utf8","parsed"}and record["row"]==row and record["local_copy"]==local
   and pin(raw)==ident(row)==ident(local)and raw==S.read(local["path"],local)
   and parse(raw)==record["parsed"]==obj,"every entire source and ancestry index")
 actual={g:{n:S.read(row["path"],row)for n,row in I[g].items()}for g,d,count in GROUPS}
 need(actual==endpoint["after"],"all110 SOURCE-written bytes equal the canonical source")
 F=Prior.fixed_files(prior_q,S.read);builder=I["source82"][H.BP]
 need(actual["source82"][H.BP]==prior["after"]["source82"][H.BP],"whole original source parser unchanged")
 M=module(S,builder,ident(builder),"_r54_outer_complete_source_parser")
 need(M.LIMITS==LIMITS,"the same original fourteen source limits")
 cp=M.parse_source(actual["source82"][RP]);pp=M.parse_source(prior["after"]["source82"][RP])
 need({k:cp[k]for k in("functions","blocks","instructions")}=={k:COUNTS[k]for k in("functions","blocks","instructions")}
  and len(cp["definitions"])==4470 and len(pp["definitions"])==4461
  and set(pp["definitions"])<=set(cp["definitions"])
  and all(pp["signatures"][n]==cp["signatures"][n]for n in pp["definitions"]),
  "all current and prior whole function definitions and retained ABI")
 delta=H.function_delta(pp,cp)
 need(delta==value["complete_prior47_to_current_function_delta"]
  and len(delta["added"])==9 and delta["removed"]==[] and H.ci147_delta_counts(delta)==value["complete_current_source_relation"]["physical_delta_counts"],
  "all4470 full physical rows and independently derived complete current delta")
 previous_rows={x["function"]:x for x in previous["complete_e09_to_current_function_delta"]["rows"]}
 need(len(previous_rows)==4461 and set(previous_rows)<=set(cp["definitions"]),"all original prior4461 ancestry rows retained")
 e09_rows=[dict(function=n,before=previous_rows[n]["before"]if n in previous_rows else None,after=pin(cp["definitions"][n]))for n in sorted(cp["definitions"])]
 added=[x["function"]for x in e09_rows if x["before"]is None]
 changed=[x["function"]for x in e09_rows if x["before"]is not None and x["before"]!=x["after"]]
 e09_delta=dict(legacy_functions=4460,current_functions=4470,added=added,removed=[],changed=changed,
  unchanged=sum(x["before"]==x["after"]for x in e09_rows),rows=e09_rows)
 need(value["complete_e09_to_current_function_delta"]==e09_delta,
  "every complete original e09 to current row follows the independently checked prior relation")
 Factory=module(S,relation["factory"],H.K["factory"],"_r54_outer_complete_semantic_union_factory")
 product=H.unified_semantic_product(Factory,F,endpoint,prior["after"])
 need(product["semantic"]==S.read(relation["semantic"]["path"],relation["semantic"])and pin(product["semantic"])==SEMANTIC
  and enc(product["union"])==S.read(relation["union"]["path"],relation["union"])
  and product["union"]==value["complete_current147_plus14_union"]
  and product["proof"]==value["complete_current_source_relation"],
  "whole current physical/semantic/baseline forward and reverse construction independently regenerated")
 need(value["complete_original24_construction_negatives"]==product["negative_controls"]
  and value["all_original130_and132_relations_reexecuted"]is True
  and all(x["count"]==8 for x in product["negative_controls"].values())
  and set(product["negative_controls"])=={"original_c8fd","previous_smallint","current"},
  "all24 construction refusals and both complete130/132 historical domains freshly regenerated")
 need(value["all_original134_relations_reexecuted"]is True and value["complete_current147_construction_negatives"]==product["current147_negative_controls"] and value["complete_current147_pin_cache_controls"]==product["current147_pin_cache_controls"],"all original134, current147 seventeen refusal controls and twelve pin-cache controls freshly rerun")
 need(len(product["union"]["functions"])==147 and len(product["union"]["new_helpers"])==14
  and product["parsed"]["functions"]==4470,"entire original-baseline current union and namespace")
 source_rows=product["proof"]["complete_prior_to_current_physical_rows"]
 need(product["proof"]["physical_delta_counts"]==H.ci147_delta_counts(delta) and product["proof"]["previous134_relation"]["physical_delta_counts"]==dict(changed=69,added=9,removed=0,unchanged=4392)
  and len(source_rows)==4470 and len({x["function"]for x in source_rows})==4470,
  "all complete source factory physical relations")
 by_name={x["function"]:x for x in delta["rows"]}
 for x in source_rows:
  need(x["before"]==by_name[x["function"]]["before"]and x["after"]==by_name[x["function"]]["after"],
   "source factory and independent full parser agree on every current body")
 client_raw=S.read(relation["client_relation"]["compressed"]["path"],relation["client_relation"]["compressed"])
 d=zlib.decompressobj();client_decoded=d.decompress(client_raw,relation["client_relation"]["decoded"]["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(client_decoded)==relation["client_relation"]["decoded"],
  "entire current28 client source relation")
 client_current,client_inverse=H.ci147_client_metadata_relation(client_decoded,endpoint["index_raw"],endpoint["ci_previous_unified_endpoint"]["index_raw"])
 need(client_inverse==endpoint["ci_client_relation_inverse"]==product["proof"]["complete_client28_selected_index_inverse"],"entire explicit client selected-index inverse")
 client_prepared=dict(prior47=dict(endpoint=prior),endpoint=endpoint,expected_client_relation_raw=client_current)
 clients=H.complete_client_relation(client_prepared)
 need(clients==value["complete_current28_client_source_relation"]and len(clients["changed"])==8 and len(clients["unchanged"])==20,
  "all eight complete changed and twenty byte-identical current client members")
 for k in("all_original70_and19_edit_prefixes_retained","all4437_ordinary_current_bodies_and_calls_equal_physical",
          "all_current_ABI_preserved","whole_physical_semantic_inverse","whole_owner_baseline_semantic_inverse",
          "original_source_indices_unmodified"):
  need(value[k]is True,"complete original and current construction predicate "+k)
 need(value["model_executed"]is False and value["compiler_executed"]is False and value["native_executed"]is False
  and value["full_SOURCE_admission"]is None,"pure source construction does not confer model or native qualification")
 static=read_json(S,r["current_static_verification"])
 need(static["schema"]=="r54.c8fd.shared-complete-static-verification.v1"
  and static["status"]=="PASS_COMPLETE_CURRENT_CONSTRUCTION_AND_PHYSICAL64_ONLY"
  and {k:static[k]for k in EP}==EP and static["actual_local_members"]==endpoint["actual_local_members"]
  and static["canonical_source_index_bytes"]==ident(endpoint["endpoint"]["source_index"])
  and static["original_index_bytes"]==ident(endpoint["endpoint"]["original_index"])
  and static["helper"]==current["q"]["modules"]["helper"]and static["physical_gate_controller"]==q["physical_gate"]
  and static["pure_parser_reuse_controller"]==q["parser_memo"]
  and static["complete_current_construction"]==r["full_source_inverse"]and static["complete_static_inputs"]==r["current_static_inputs"],
  "whole current static fact and exact input and output bindings")
 need(static["matching_inspection_lineage"]==endpoint["matching_inspection_lineage"],"complete final static matching lineage independently bound")
 need(static["counts"]==COUNTS and static["all14_limits"]==LIMITS and static["unit_function_instances"]==4498
  and static["owner_baseline_functions"]==4456 and static["owner_function_rows"]==147 and static["owner_helper_rows"]==14
  and static["ordinary_current_functions"]==4437,"all complete current static populations")
 for k in("original_e09_construction_reexecuted","all110_current_members_complete","whole_current_semantic_inverse",
          "all_content_reads_injected","all_content_writes_injected","canonical_index_unmodified"):
  need(static[k]is True,"current static obligation "+k)
 need(all(static[k]is False for k in("model_executed","compiler_executed","native_executed"))and static["full_SOURCE_admission"]is None,
  "static fact retains its exact scope")
 static_gate=packed(S,static["complete_current_physical_gate"])
 need(static_gate["schema"]=="r54.c8fd.complete-current-physical-gate-proof.v1"
  and static_gate["physical"]==physical_proof["physical"]and static_gate["ssa"]==physical_proof["original_SSA"]
  and static_gate["declarations"]==physical_proof["full_declarations"]and static_gate["cfg"]==physical_proof["full_CFG"],
  "all actual current physical records identical at SOURCE parent and original model grant")
 old_endpoint=endpoint["ci_previous_unified_endpoint"];old_q=endpoint["ci_previous_unified_request"];Old=endpoint["ci_previous_unified_helper"]
 old_cp=M.parse_source(old_endpoint["after"]["source82"][RP]);old_delta=H.function_delta(pp,old_cp)
 need(H.ci147_delta_counts(old_delta)==dict(changed=69,added=9,removed=0,unchanged=4392),"complete original unified69/9/4392 population retained")
 old_e09_rows=[dict(function=n,before=previous_rows[n]["before"]if n in previous_rows else None,after=pin(old_cp["definitions"][n]))for n in sorted(old_cp["definitions"])]
 old_e09_delta=dict(legacy_functions=4460,current_functions=4470,added=[x["function"]for x in old_e09_rows if x["before"]is None],removed=[],
  changed=[x["function"]for x in old_e09_rows if x["before"]is not None and x["before"]!=x["after"]],unchanged=sum(x["before"]==x["after"]for x in old_e09_rows),rows=old_e09_rows)
 shape=static_gate["physical"];old_shape=shape["complete_previous_unified_gate"]
 previous_review=ci147_verify_previous_unified_physical(S,old_q,old_endpoint,dict(physical=old_shape),M,Old,
  old_endpoint["after"],old_cp,pp,old_delta,old_e09_delta,previous_rows,old_current,prior,legacy_index,old_q["current_endpoint"],dict(Old.K["counts"]))
 PG=module(S,q["physical_gate"],ident(q["physical_gate"]),"_source147_outer_complete_physical_gate")
 context=endpoint["ci_outer_physical_context"];previous_context=PG.ci_previous_unified_context(context)
 need(context["after"]==actual and context["physical_parsed"]==cp and previous_context["after"]==old_endpoint["after"] and previous_context["physical_parsed"]==old_cp,"two independently read and parsed actual source domains")
 whole_current=PG.ci_canonical_source_endpoint(context);whole_delta=PG.ci_complete_physical_delta(context,previous_context)
 need(whole_delta["complete_prior47_to_current_function_delta"]==delta and whole_delta["complete_e09_to_current_function_delta"]==e09_delta,"all current4470 and entire historical deltas independently agree")
 binding=shape["complete_current_input_binding"]
 expected_binding=dict(schema="heptatorch.current110.complete-canonical-physical-input-binding.v1",current_endpoint=EP,
  complete_source110_binding=whole_current,complete_previous_unified_binding=previous_review["complete_binding"],
  complete_physical_function_relation=whole_delta,complete_prior47_to_current_function_delta=delta,complete_e09_to_current_function_delta=e09_delta,
  all_previous_unified_gates_reexecuted_in_current_process=True,historical_SOURCE_or_machine_qualification_transferred=False)
 need(binding==expected_binding and old_shape["complete_current_input_binding"]==previous_review["complete_binding"],"complete current147 physical binding equals all independent source and historical relations")
 need(shape["schema"]=="heptatorch.current110.complete-physical-source-gates.v1" and shape["counts"]==COUNTS
  and shape["all_previous_unified64_gates_reexecuted"]is True and shape["eighteen_whole_HIA_function_changes_bound"]is True
  and shape["all64_original14"]is True and shape["original_limits"]==LIMITS and shape["original_native_ssa_limit"]==2047
  and shape["all_declared_names_unique"]is True and shape["all_CFGs_reachable"]is True and shape["physical_source_not_projected"]is True
  and shape["original_prior47_gate_reexecuted"]is True and len(shape["unit_comparisons"])==64,"all current64 original14 SSA CFG and historical gate predicates")
 return dict(all_six_original_raw_indexes_verified=True,all110_current_members_verified=True,
  complete_matching_lineage_independently_recomputed=True,both_original_current_raw_indexes_verified=True,
  prior47_original9126_byte_predicate_body_reexecuted=True,full33_physical_semantic_inverse_recomputed=True,
  full134_plus14_whole_runtime_inverse_recomputed=True,full147_plus14_whole_runtime_inverse_recomputed=True,
  all70_and19_original_edit_prefixes_verified=True,all_original130_132_134_relations_reexecuted=True,
  complete_original69_changed9_added4392_unchanged_functions_verified=True,
  complete_current18_function_change_domain_verified=True,complete_current_delta=H.ci147_delta_counts(delta),
  all_original24_and_current17_construction_refusals_reexecuted=True,all12_pin_cache_controls_reexecuted=True,
  complete_current64_and4498_proof_equal=True,all28_current_client_members_verified=True,new_model_or_native_started=False)

def verify_extra_reads(S,r,current,endpoint,final_reads,P):
 extra=read_json(S,r["final_extra_readback"]);expected=P.current_input_plan(current,endpoint)
 need(extra["schema"]=="r54.c8fd.complete-post-model-current-readback.v1"
      and extra["status"]=="PASS_ORIGINAL587_AND_ALL_ADDED_CURRENT_INPUTS"
      and extra["original_logical_reads"]==587 and extra["original_total_bytes"]==111588297
      and extra["complete_current_inputs"]==expected,"all complete added current inputs after the original587 tail")
 for k in("all_workers_joined","original_reader_unchanged","no_input_or_result_cache","all_reads_after_models_and_collection"):need(extra[k]is True,"complete current post-model readback "+k)
 covered={}
 for row in final_reads["rows"]:
  item=dict(path=row["call"]["path"],**row["result"])
  need(item["path"]not in covered or covered[item["path"]]==item,"same whole repeated original final input")
  covered[item["path"]]=item
 jobs=[row for row in expected if row["path"]not in covered]
 need(extra["additional_logical_reads"]==len(jobs)==len(extra["additional_rows"])
      and extra["maximum_pending"]==min(4,len(jobs)),"entire bounded added-input population")
 for i,(item,actual)in enumerate(zip(jobs,extra["additional_rows"])):
  need(actual==dict(index=i,input=item,result=item),"every complete ordered added-input result")
  need(pin(S.read(item["path"],item))==ident(item),"entire added input independently read after SOURCE")
  covered[item["path"]]=item
 need(all(covered[row["path"]]==row for row in expected),"complete current input union is covered by fresh original or added reads")
 static_rows=current["modules"]["helper"].static_input_plan(current["static"],endpoint)
 need(extra["complete_static_final_input_rows"]==[covered[row["path"]]for row in static_rows]
      and extra["all_complete_input_output_rows"]==P.row_union(covered.values()),"every shared-static and complete I/O endpoint row")
 inventory=read_json(S,r["current_static_inputs"])
 need(inventory["schema"]=="r54.c8fd.complete-static-input-inventory.v1"
      and inventory["inputs"]==static_rows and inventory["count"]==len(static_rows)
      and inventory["complete_bytes"]==sum(row["bytes"]for row in static_rows)
      and inventory["all_final_inputs_reread"]is True,"same complete current static input inventory")
 need(len(current["query_rows"])==26 and all(covered[row["path"]]==row for row in current["query_rows"])
      and len(current["core_rows"])==53 and all(covered[row["path"]]==row for row in current["core_rows"]),"all26 Query inputs and all53 current Core inputs retained in the final closure")
 return dict(original_logical_reads=587,additional_logical_reads=len(jobs),complete_current_input_count=len(expected),
  complete_static_input_count=len(static_rows),all26_query_inputs_included=True,all53_current_Core_inputs_included=True,
  original_tail_and_all_added_rows_independently_bound=True)

def verify_current_corners(S,r,I,current,endpoint):
 corners=read_json(S,r["complete_model_corners"])
 need(corners["schema"]=="r54.c8fd.complete-model-corners.v1"and corners["current_endpoint"]==EP
      and corners["physical_runtime"]==PHYSICAL and corners["semantic_runtime"]==SEMANTIC
      and corners["complete_current_physical_semantic_union"]==r["full_source_inverse"]
      and corners["complete_legacy_e09_reference"]==r["legacy_e09_reference"],"separate whole current and legacy model corners")
 for k in("five_original_populations_reexecuted_on_complete_current_semantic_endpoint","all_original_population_results_compared",
          "original_owner_adjoint_getter_graph_callables_unchanged","physical_all110_never_projected_for_gate","canonical_index_unmodified"):need(corners[k]is True,"whole current corner obligation "+k)
 need(corners["all_verifier_callables_original"]is False and corners["diagnostic_source_native_qualification_transferred"]is False
      and corners["historical_native_qualification_transferred"]is False,"declared current client adapter and no inherited qualification")
 need(corners["query_component_models"]==I["query_models"]==r["query_models"]
      and corners["query_group_actual"]==r["query_group_actual"]and corners["core_group_actual"]==r["core_group_actual"]
      and corners["actual_physical_gate_grant"]==r["actual_physical_gate_grant"]
      and corners["source_written_member_map"]==I["source_written_member_map"]==r["source_written_member_map"]
      and I["complete_model_corners"]==r["complete_model_corners"]and I["legacy_e09_reference"]==r["legacy_e09_reference"],"all actual physical, model and locator artifacts agree")
 core=read_json(S,r["historical_semantic_core"])
 need(corners["current_client_verifier"]==core["current_client_verifier"]and r["model_qualification"]==r["historical_semantic_core"],"current model admission comes from the actual complete current Core")
 binding=read_json(S,r["original_model_record_binding"])
 model_inputs=parse(S.read(LEGACY/"MODEL_SOURCE_INPUTS.json",current["legacy_manifest"]["files"]["MODEL_SOURCE_INPUTS.json"]))
 need(binding["status"]=="PASS_EXISTING_MODELS_BOUND_TO_IDENTICAL_PHYSICAL110"and binding["original_models_replayed"]is False
      and binding["fixed_modeled_index"]==model_inputs["physical_index"]
      and corners["original_model_record_binding"]==r["original_model_record_binding"]and r["model_records_reverified"]is True,"unchanged original record binding is explicitly a separate legacy endpoint")
 parent=current["static"]["construction"]["physical_parent_members"]
 need(corners["original_model_record_runtime"]==ident(parent["source82"][RP])
      and corners["original_model_record110"]=={g:{n:ident(row)for n,row in parent[g].items()}for g,d,c in GROUPS},"all original110 record-binding bytes remain separate from current physical110")
 written=read_json(S,r["source_written_member_map"])
 rows=[dict(group=g,name=n,canonical=original,materialized=endpoint["actual_local_members"][g][n],source_written=I[g][n])
       for g,d,c in GROUPS for n,original in endpoint["index"][g].items()]
 need(written["schema"]=="r54.c8fd.current-source-written-member-map.v1"and {k:written[k]for k in EP}==EP
      and written["members"]==rows and written["member_counts"]=={g:c for g,d,c in GROUPS}
      and written["total_bytes"]==32967803 and written["only_locator_changes"]is True,"entire canonical/materialized/actually-written110 bijection")
 negative=read_json(S,r["proofs"]["PROJECTION_NEGATIVE_CONTROLS.json"])
 need(negative["schema"]=="r47.e09.exact-query32-projection-boundaries.v1"and negative["actual_negative_controls"]==8
      and len(negative["query_negative_controls"])==4 and all(x["rejected"]is True for x in negative["query_negative_controls"])
      and len(negative["original32_controls"]["negative_controls"])==4
      and all(x["rejected"]is True for x in negative["original32_controls"]["negative_controls"])
      and negative["all_original_rejections_retained"]is True and negative["current_root_feature_in_every_positive_corner"]is True
      and negative["HIA_model_executed"]is False and negative["native_executed"]is False,"all four original32 and four original Query projection rejection controls remain complete")
 for key in("all64_original14_structural_checks","all_SSA2047_and_declarations_unique","all_CFGs_reachable","all_query_original_populations_reexecuted",
            "current_page_cursor_whole_SSA_reexecuted","all_original_population_results_compared","original_owner_adjoint_getter_graph_callables_unchanged",
            "all_inputs_unchanged","canonical_index_unmodified","all_current110_physical_members_bound"):need(r[key]is True,"complete actual current report predicate "+key)
 need(r["all_verifier_callables_original"]is False and r["current_function_count"]==4470 and r["current_owner_function_rows"]==147
      and r["current_owner_helper_rows"]==14 and r["current_ordinary_functions"]==4437
      and I["counts"]==COUNTS and I["scope"]==SCOPE and I["full_original_semantic_core_reexecuted"]is True
      and I["all_original_population_results_compared"]is True,"all current SOURCE/index scope and populations")
 extra=read_json(S,r["final_extra_readback"]);inventory=read_json(S,r["complete_source_inputs"])
 need(inventory["schema"]=="r54.c8fd.complete-source-input-output-read-inventory.v1"and inventory["current_endpoint"]==EP
      and inventory["inputs"]==extra["all_complete_input_output_rows"]and inventory["current_inputs"]==extra["complete_current_inputs"]
      and inventory["original_final_readback"]==r["final_readback"]and inventory["additional_final_readback"]==r["final_extra_readback"]
      and inventory["all_reads_after_models_collection_and_comparison"]is True,"entire final SOURCE input/output read inventory")
 for row in r["proofs"].values():
  if "compressed"in row:S.read(row["compressed"]["path"],row["compressed"])
  else:S.read(row["path"],row)
 return dict(entire_current_and_legacy_corners_separately_bound=True,all110_written_member_rows_verified=True,
  all_eight_original_projection_negatives_retained=True,complete_SOURCE_read_inventory_bound=True,
  current_model_qualification_is_actual_full_Core=True)
def verify_lifetime_observations(S,r,core_actual):
 names=("core_legacy_projection_complete_before_release","core_legacy_projection_released",
  "core_current_construction_complete_before_release","core_current_construction_released",
  "parent_actual_gate_complete_before_release","parent_redundant_contexts_released")
 rows=r["memory_lifetime_observations"]
 need(type(rows)is dict and set(rows)==set(names),"all six fixed side-only lifetime observations")
 need(type(core_actual["pid"])is int and type(core_actual["ppid"])is int
      and core_actual["pid"]>0 and core_actual["ppid"]>0 and core_actual["pid"]!=core_actual["ppid"],
      "distinct actual SOURCE and Core process identities")
 records={};previous={}
 for index,name in enumerate(names):
  row=rows[name];expected=Path(r["controller"]["path"]).parent/"memory-lifetime"/(name+".json")
  need(type(row)is dict and set(row)=={"path","bytes","sha256"}and row["path"]==str(expected),
       "exact complete side-observation artifact locator")
  value=read_json(S,row)
  need(type(value)is dict and set(value)=={"schema","phase","source_elapsed_ns","self_cpu_ns","process_id",
       "self_maxrss_kib","cgroup","resource","diagnostic_only","full_SOURCE_admission"},
       "complete side-observation fields")
  need(value["schema"]=="r47.current47.source-lifetime-memory-observation.v1"and value["phase"]==name
       and value["resource"]==RESOURCE and value["diagnostic_only"]is True
       and value["full_SOURCE_admission"]is None,"side observations do not confer SOURCE qualification")
  pid=core_actual["pid"]if index<4 else core_actual["ppid"]
  need(type(value["process_id"])is int and value["process_id"]==pid,"actual side-observation process")
  for field in("source_elapsed_ns","self_cpu_ns","self_maxrss_kib"):
   need(type(value[field])is int and value[field]>=0,"nonnegative actual side-observation counter")
  if pid in previous:
   need(value["source_elapsed_ns"]>=previous[pid]["source_elapsed_ns"]
        and value["self_cpu_ns"]>=previous[pid]["self_cpu_ns"],"same-process observation ordering")
  previous[pid]=value
  cg=value["cgroup"]
  need(type(cg)is dict and set(cg)=={"current_bytes","peak_bytes","events","raw"}
       and type(cg["raw"])is dict and set(cg["raw"])=={"memory.current","memory.peak","memory.events"}
       and all(type(x)is str for x in cg["raw"].values()),"complete original raw cgroup memory observation")
  raw=cg["raw"];events={}
  need(raw["memory.current"].strip().isdecimal()and raw["memory.peak"].strip().isdecimal(),
       "actual decimal cgroup memory counters")
  for line in raw["memory.events"].splitlines():
   fields=line.split()
   need(len(fields)==2 and fields[0]not in events and fields[1].isdecimal(),"all unique actual memory events")
   events[fields[0]]=int(fields[1])
  current,peak=int(raw["memory.current"]),int(raw["memory.peak"])
  need(type(cg["current_bytes"])is int and type(cg["peak_bytes"])is int
       and cg["current_bytes"]==current and cg["peak_bytes"]==peak
       and cg["events"]==events and all(type(v)is int for v in cg["events"].values()),
       "entire raw and parsed cgroup memory record")
  need(0<=current<=peak<=2147483648 and events.get("oom_kill")==0,"unchanged original total memory predicate")
  records[name]=value
 return dict(schema="r47.current47.complete-side-lifetime-observations.v1",diagnostic_only=True,
  records=rows,complete_observations=records,logical_reads=6,
  original180_seconds_and2GiB_unchanged=True,semantic_model_or_static_fact_changed=False,
  full_SOURCE_admission=None)

def bind_ai_io(strict,stage,settings_path):
 stage=Path(stage).absolute();settings_path=Path(settings_path).absolute()
 helper_row={'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v1/AI_SOURCE_IO.py', 'bytes': 56083, 'sha256': '9bf830dc856b3994ffdfc880eb76552cace410effe147a39f97a9cbae8627b22'}
 settings_row={'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v1/IO_BINDINGS.json', 'bytes': 422184, 'sha256': 'cac633c4f2b9244e83ebc2423564e0e47cd06f9484abd4a3c10b28fe0c05e8ae'}
 need(stage==Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v1")and settings_path==Path(settings_row["path"]),"explicit new AI stage and fixed IO bindings")
 manifest_raw=strict(stage/"CONTROL_MANIFEST.json");manifest=parse(manifest_raw)
 need(set(manifest["files"])=={"SOURCE_CURRENT.py","RUN_SOURCE_CURRENT.py","AI_SOURCE_IO.py","IO_BINDINGS.json","ORIGINAL_SOURCE_SUPERVISOR.py","SOURCE_SUPERVISOR_CPU_WEIGHT.py","LOCAL_STAGE_ENTRY.py","CURRENT_INPUTS.json","RUN_SOURCE_INPUTS.json","MODEL_ENTITY_RELOCATION.py","CHECK_MODELS_RELOCATED.py","MODEL_BINDING_CHECK_RELOCATED.py","MODEL_ENTITY_BINDING.json","ORIGINAL_POSTCHECK_WHOLE_INVERSE.json","ORIGINAL_BINDING_WHOLE_INVERSE.json","CURRENT_ASSETS.json","FULL_SEMANTIC_CORE_CURRENT.py","CORE_GROUP_TASK_CURRENT.py","CURRENT_SOURCE_SUPPORT.py","PAGE_CURSOR_QUERY_INTEGRATION.py","PAGE_CURSOR_QUERY_GROUP_TASK.py","PAGE_CURSOR_QUERY_INPUTS.json","QUERY_ASSET_UNIT_BINDING.json","CURRENT_TARGET_INTEGRATION.py","CURRENT_STATIC_REQUEST.json","CURRENT_PHYSICAL_GATE.py"},"all23 original roles plus three exact shared controls and complete manifest")
 need(manifest["resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)
  and manifest["files"]["AI_SOURCE_IO.py"]=={k:helper_row[k]for k in("bytes","sha256")}
  and manifest["files"]["IO_BINDINGS.json"]=={k:settings_row[k]for k in("bytes","sha256")},"fixed original budget and whole new IO controls")
 helper_raw=strict(helper_row["path"],helper_row);settings_raw=strict(settings_path,settings_row)
 helper=types.ModuleType("_explicit_ai_source_locations");helper.__file__=helper_row["path"]
 exec(compile(helper_raw,helper.__file__,"exec"),helper.__dict__)
 return helper.load(strict,settings_raw,settings_row,manifest,dict(path=str(stage/"CONTROL_MANIFEST.json"),**pin(manifest_raw)))
def verify_ai_io(S,r,I,current,AIIO,endpoint):
 binding=r["explicit_ai_io_binding"]
 need(type(binding)is dict and set(binding)=={"settings","complete_readback","query_binding"}
  and binding==I["explicit_ai_io_binding"]and binding["settings"]==AIIO.settings_row,"exact explicit AI source/index binding")
 need(binding["complete_readback"]["path"]==str(AIIO.output_roots[0]/"AI_COMPLETE_INPUT_READBACK.json")
  and binding["query_binding"]["path"]==str(AIIO.output_roots[0]/"AI_QUERY_IO.json"),"exact independent IO proof paths")
 complete=read_json(S,binding["complete_readback"]);fresh=AIIO.final_readback()
 need(complete==fresh,"all1046 original inputs, every explicitly declared current input, all10 real directory closures and the complete stage independently reread")
 query=read_json(S,r["query_models"]);model_request=query["current_page_cursor"]["model"]["request"]
 query_record=read_json(S,binding["query_binding"])
 AIIO.bind_current_query_context(endpoint["ci_outer_physical_context"])
 reviewed=AIIO.verify_query_record(query_record,model_request)
 model_review=AIIO.verify_model_record_result(read_json(S,r["original_model_record_binding"]))
 return dict(settings=binding["settings"],complete_readback=binding["complete_readback"],
  query_binding=binding["query_binding"],complete_file_count=1046,complete_input_bytes=249582537,
  complete_real_directory_scopes=10,all_original_reader_and_expected_authority_semantics_preserved=True,
  current_exact_input_count=len(AIIO.current_declared),current_exact_input_bytes=sum(x["bytes"]for x in AIIO.current_declared),
  no_current_directory_allowance=True,exact_current_Query_SSA_original23_readback=reviewed,
  exact_original_model_record_entity_relation=model_review,
  original_model_algorithms_unchanged=True,
  unknown_input_paths_rejected=True,new_model_or_native_started=False)
def verify_default_cpu_controller(S,actual):
 launch=read_json(S,actual["launch"]);observed=read_json(S,actual["observed_cgroup"])
 argv=launch["argv"];properties=observed["systemd_properties"];ancestors=observed["ancestor_cgroups"]
 need(argv.count("--property=CPUWeight=100")==1 and not any(x.startswith("--property=CPUQuota")for x in argv),"actual explicit default weight and no new quota property")
 need(launch["unit_before"]==actual["unit_before"]and observed["unit"]==actual["unit"]==UNIT,"same fresh owned transient unit")
 need(properties["CPUQuotaPerSecUSec"]=="infinity"and properties["Nice"]=="0"and properties["MemoryMax"]=="2147483648"
  and properties["ControlGroup"]==observed["cgroup_path"]and observed["runtime_max_seconds"]==180,"actual unchanged original service resources")
 need(ancestors and ancestors[0]["path"]=="/sys/fs/cgroup"+observed["cgroup_path"]and "cpu.max"in ancestors[0]
  and ancestors[0]["cpu.max"].split()[0]=="max","actual strict leaf unlimited cpu.max")
 for row in ancestors:
  if "cpu.max"in row:need(row["cpu.max"].split()[0]=="max","every observed ancestor has unlimited CPU quota")
 return dict(schema="r54.c8fd.actual-explicit-default-cpu-controller.v1",unit=UNIT,launch=actual["launch"],
  observed_cgroup=actual["observed_cgroup"],explicit_CPUWeight_argv=100,actual_leaf_cpu_max=ancestors[0]["cpu.max"],
  original_resource=RESOURCE,all_observed_ancestor_quotas_unlimited=True,original_strict_readers_unchanged=True)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated strict runner")
 here=Path(__file__).absolute().parent;manifest=parse((here/"CONTROL_MANIFEST.json").read_bytes())
 need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==set(manifest["files"])|{"CONTROL_MANIFEST.json"},"exact complete execution controls")
 for n,p in manifest["files"].items():need(pin((here/n).read_bytes())==p,"whole execution control "+n)
 q=parse((here/"RUN_SOURCE_INPUTS.json").read_bytes());out=Path(q["actual_output"])
 need(not out.exists(),"new actual structural output");out.mkdir(parents=True)
 def put(n,v):
  b=v if type(v)is bytes else enc(v);p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==b,"whole actual record");return dict(path=str(p),**pin(b))
 R=dict(schema="r54.c8fd.actual-complete-source.v1",status="STARTING",started_ns=time.time_ns(),source_gate_executed=True,HIA_interpreter_executed=False,model_replayed=False,compiler_executed=False,native_executed=False,Torch_executed=False,prior_qualification_transferred=False)
 R.update(scope=SCOPE,full_original_semantic_core_reexecuted=False,full_SOURCE_admission=None,pending_historical_semantic_groups=list(PENDING))
 try:
  original_raw=(here/"ORIGINAL_SOURCE_SUPERVISOR.py").read_bytes()
  need(pin(original_raw)==dict(bytes=18375,sha256="ec53d3ccd206f43dd18ad5963678df580b43479f7147e31a7b203f5ee6acdb31"),"original bounded operator retained")
  raw=(here/"SOURCE_SUPERVISOR_CPU_WEIGHT.py").read_bytes()
  need(pin(raw)==dict(bytes=18402,sha256="82dd4d30f5b40d4cbe644377eeaa09743bfd2910a19c1ce176ab329ecb9f206b"),"whole explicit default CPU weight supervisor")
  S=types.ModuleType("_explicit_default_cpu_weight_source_operator");S.__file__=str(here/"SOURCE_SUPERVISOR_CPU_WEIGHT.py")
  exec(compile(raw,S.__file__,"exec"),S.__dict__)
  R["original_supervisor_whole_bytes"]=pin(original_raw);R["executed_supervisor_whole_bytes"]=pin(raw)
  AIIO=bind_ai_io(S.read,here,here/"IO_BINDINGS.json")
  need(out==AIIO.output_roots[1]and Path(q["proposal_output"])==AIIO.output_roots[0]
   and q["io_bindings"]==AIIO.settings_row,"whole explicit new output and IO request")
  _AI_SUPERVISOR_RESTORE.append((S,S.read));S.read=AIIO.read
  env=dict(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8",XDG_RUNTIME_DIR="/run/user/"+str(os.getuid()),DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/"+str(os.getuid())+"/bus")
  need(Path(env["XDG_RUNTIME_DIR"]+"/bus").exists(),"existing authorized user bus")
  P,current,O=bind_inputs(S,here,manifest,q,AIIO)
  receipt,actual=S.run_bounded(q["stage"],here,out,here,env,dict(repository_inputs={"SOURCE_CURRENT.py":manifest["files"]["SOURCE_CURRENT.py"]}))
  R["actual_receipt"]=receipt
  resource_review=verify_default_cpu_controller(S,actual);R["explicit_default_cpu_controller"]=resource_review
  need(actual["exit_code"]==0 and actual["output_complete"]and actual["observation_check"]is True and not actual["supervisor_timeout"]and actual["error"]is None,"complete observed structural exit0")
  p=Path(q["proposal_output"])/"REPORT.json";r=parse(S.read(p))
  need(r["schema"]=="r54.c8fd.complete-source.v1"and r["status"]==STATUS and r["source_gate_executed"]is True,"complete physical and semantic SOURCE report")
  initial=parse(S.read(r["initial_readback"]["path"],r["initial_readback"]))
  initial_populations={"semantic35":35,"query163":163,"root12":12,"component26":26,"donor_source82":82,"donor_client14":14,"donor_canonical_client14":14,"physical_source82":82,"physical_client14":14,"physical_canonical_client14":14,"candidate110":110}
  need(initial["status"]=="PASS_ALL566_ORIGINAL_INITIAL_READS"and initial["logical_reads"]==566 and initial["controller"]==manifest["files"]["SOURCE_CURRENT.py"]and [b["scope"]for b in initial["batches"]]==list(initial_populations),"all eleven complete initial populations and current controller")
  need(initial["original_reader"]==dict(bytes=620,sha256="744b93c21d68ba8da03cfb66b61ed84c0a51971415923ecba715410a0f369bb1")and initial["original_predicates_retained"]is True and initial["no_input_or_result_cache"]is True and initial["all_workers_joined"]is True,"unchanged original stable reader and complete joined reads")
  for batch in initial["batches"]:
   count=initial_populations[batch["scope"]]
   need(batch["status"]=="PASS_ALL_ORIGINAL_INITIAL_STABLE_READS"and batch["logical_reads"]==count and batch["max_workers"]==batch["maximum_pending"]==4 and len(batch["rows"])==count,"complete fixed batch with four bounded pending calls")
   for key in("all_workers_joined","original_reader_unchanged","no_input_or_result_cache","all_logical_roles_retained"):need(batch[key]is True,"original initial read obligation "+key)
   for i,row in enumerate(batch["rows"]):
    need(row["index"]==i and row["call"]["arity"]==2 and Path(row["call"]["path"]).is_absolute()and row["result"]=={k:row["call"]["expected"][k]for k in("bytes","sha256")},"all566 original call arguments and full returned byte identities")
   need(batch["total_read_bytes"]==sum(row["result"]["bytes"]for row in batch["rows"]),"complete initial batch byte sum")
  final_reads=parse(S.read(r["final_readback"]["path"],r["final_readback"]))
  need(final_reads["status"]=="PASS_ALL587_ORIGINAL_STABLE_READS"and final_reads["logical_reads"]==587 and final_reads["max_workers"]==4 and final_reads["maximum_pending"]==4 and len(final_reads["rows"])==587,"complete original587 readback and four bounded pending calls")
  for key in("all_workers_joined","original_reader_unchanged","no_input_or_result_cache","all_logical_roles_retained","original_complete_tail_returned","all_original_byte_comparisons_executed"):need(final_reads[key]is True,"all original final-read obligations "+key)
  need(final_reads["original_tail"]==dict(bytes=2662,sha256="2dc132dcaa820add2b962097047119646443e5e220797413531fc5c7c6e2f26e")and final_reads["scheduler"]==current["legacy_manifest"]["files"]["FINAL_READBACK_POOL.py"]and r["proofs"]["COMPLETE_FINAL_READBACK.json"]==r["final_readback"],"complete unchanged original tail and current scheduler proof")
  for i,row in enumerate(final_reads["rows"]):
   need(row["index"]==i and row["call"]["arity"]in(1,2)and Path(row["call"]["path"]).is_absolute(),"all original logical call order and arity")
   if row["call"]["arity"]==2:need(row["result"]=={k:row["call"]["expected"][k]for k in("bytes","sha256")},"every expected complete read identity")
  need(final_reads["total_read_bytes"]==sum(x["result"]["bytes"]for x in final_reads["rows"])==111588297 and r["final_readback_original_logical_reads"]==587 and r["all_original_final_comparisons_executed"]is True,"complete original read population and byte comparisons")
  for key in("HIA_interpreter_executed","model_replayed"):need(r[key]is True,"all five original groups and both Query layers actually executed")
  for key in("compiler_executed","linker_executed","native_executed","Torch_executed","prior_qualification_transferred"):need(r[key]is False,"no later or inherited qualification "+key)
  need(r["resource"]==RESOURCE and r["source_gate_qualification"]==r["qualification"]==QUAL
       and r["counts"]==COUNTS and r["scope"]==SCOPE and r["full_original_semantic_core_reexecuted"]is True
       and r["pending_historical_semantic_groups"]==[]and r["full_SOURCE_admission"]==QUAL,"entire current SOURCE qualification after every original population")
  for key in("cold_qualification","native_qualification","actual_cold","actual_native"):need(r[key]is None,"later actual qualification remains separate")
  ix=r["actual_local_source_index"];I=read_json(S,ix)
  need(I["schema"]=="r54.c8fd.actual-local-source-index.v1"and I["status"]==STATUS
       and I["actual_structure"]is True and I["actual_source"]is True and I["actual_cold"]is None and I["actual_native"]is None
       and I["full_SOURCE_admission"]==QUAL,"one newly qualified actual local SOURCE endpoint")
  for name in("historical_semantic_core","query_models","current_static_verification"):need(I[name]==r[name],"same complete actual SOURCE/index artifact")
  endpoint=current_endpoint(S,r,I,current)
  need(r["current_input_manifest"]==current["qrow"]and current["q"]["current_endpoint"]==EP,"same full current input manifest")
  role_review=verify_read_roles(S,r,I,current,O,initial,final_reads)
  core,core_actual,physical_proof,core_review=verify_core_collection(S,r,I,current)
  query,query_review=verify_query_collection(S,r,I,current,core_actual)
  memory_review=verify_lifetime_observations(S,r,core_actual)
  core_contract=read_json(S,r["full_semantic_contract"])
  need(core_contract["outer_resource"]==RESOURCE and [x["id"]for x in core_contract["historical_groups"]]==list(PENDING),"all original five groups and original shared resources")
  obligation_raw=S.read(r["semantic_obligations"]["path"],r["semantic_obligations"]);obligation=parse(obligation_raw)
  need(obligation_raw==S.read(LEGACY/"SEMANTIC_OBLIGATIONS.json",current["legacy_manifest"]["files"]["SEMANTIC_OBLIGATIONS.json"]),"entire fixed original scope declaration")
  relation=read_json(S,r["semantic_obligation_relations"])
  need(relation["obligations"]==pin(obligation_raw)and relation["full_original_semantic_core_reexecuted"]is False
       and relation["full_SOURCE_admission"]is None and relation["pending_historical_semantic_groups"]==list(PENDING),"old fixed obligation relation remains explicitly pre-model")
  legacy,old_index=verify_legacy_reference(S,r,current)
  construction_review=verify_current_construction(S,r,I,current,endpoint,old_index,physical_proof)
  extra_review=verify_extra_reads(S,r,current,endpoint,final_reads,P)
  corners_review=verify_current_corners(S,r,I,current,endpoint)
  ai_io_review=verify_ai_io(S,r,I,current,AIIO,endpoint)
  boundary=put("COMPLETE_CURRENT_BOUNDARY_REVIEW.json",dict(schema="r54.c8fd.outer-complete-boundary-review.v1",
   current_endpoint=EP,actual_local_source_index=ix,initial_and_final_reads=role_review,Core_collection=core_review,
   Query_collection=query_review,complete_current_construction=construction_review,additional_current_inputs=extra_review,complete_current_corners=corners_review,
   side_lifetime_memory_observations=memory_review,explicit_ai_io=ai_io_review,
   legacy_e09_reference=r["legacy_e09_reference"],legacy_scope_not_current=True,
   all_original_supervisor_limits_preserved=True,original_supervisor_whole_bytes=pin(original_raw),
   executed_supervisor_whole_bytes=pin(raw),explicit_default_cpu_controller=resource_review,
   outer_verifier_started_no_additional_model_or_native=True))
  for g,n in(("source82",82),("client14",14),("canonical_client14",14)):
   need(len(I[g])==n,"all110 output members")
   for row in I[g].values():S.read(row["path"],row)
  R.update(status="PASS_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS",
   report=S.entry(p),complete_current_boundary_review=boundary,source_index=EP["source_index"],original_index=EP["original_index"],
   member_path_map=EP["member_path_map"],actual_local_source_index=ix,full_source_inverse=r["full_source_inverse"],
   explicit_ai_io_binding=r["explicit_ai_io_binding"],
   legacy_e09_reference=r["legacy_e09_reference"],current_static_verification=r["current_static_verification"],
   current_static_inputs=r["current_static_inputs"],current_input_manifest=r["current_input_manifest"],final_extra_readback=r["final_extra_readback"],
   candidate_handoff=S.entry(Path(q["proposal_output"])/"HANDOFF.json"),counts=COUNTS,actual_source=QUAL,
   actual_model=dict(current_Core=r["historical_semantic_core"],current_Query=r["query_models"],all_original_populations_reexecuted=True),
   query_models=r["query_models"],query_group_actual=r["query_group_actual"],core_group_actual=r["core_group_actual"],
   actual_physical_gate_grant=r["actual_physical_gate_grant"],current_owner_function_rows=147,current_owner_helper_rows=14,
   HIA_interpreter_executed=True,model_replayed=True,full_original_semantic_core_reexecuted=True,full_SOURCE_admission=QUAL,
   pending_historical_semantic_groups=[],historical_semantic_core=r["historical_semantic_core"],full_semantic_contract=r["full_semantic_contract"])
 except BaseException as e:R.update(status="FAIL_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_ns"]=time.time_ns();rp=put("FINAL_REPORT.json",R)
  entries={p.relative_to(out).as_posix():dict(path=str(p),**pin(p.read_bytes()))for p in sorted(out.rglob("*"))if p.is_file()}
  ip=put("ALL_ARTIFACTS.json",dict(files=entries,count=len(entries),bytes=sum(e["bytes"]for e in entries.values())))
  handoff=dict(schema="r54.c8fd.actual-complete-source-handoff.v1",status=R["status"],report=rp,artifacts=ip,
   actual_receipt=R.get("actual_receipt"),scope=R["scope"],full_original_semantic_core_reexecuted=R["full_original_semantic_core_reexecuted"],
   full_SOURCE_admission=R["full_SOURCE_admission"],pending_historical_semantic_groups=R["pending_historical_semantic_groups"],actual_cold=None,actual_native=None)
  for key in("source_index","original_index","member_path_map","actual_local_source_index","full_source_inverse","legacy_e09_reference",
             "current_static_verification","current_static_inputs","current_input_manifest","final_extra_readback","complete_current_boundary_review",
             "actual_source","actual_model","historical_semantic_core","full_semantic_contract","query_models","query_group_actual","core_group_actual","explicit_ai_io_binding"):
   handoff[key]=R.get(key)
  hp=put("HANDOFF.json",handoff)
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS"else 1
_AI_SUPERVISOR_RESTORE=[]
def run_explicit_ai_source_runner():
 try:return main()
 finally:
  while _AI_SUPERVISOR_RESTORE:
   module,original=_AI_SUPERVISOR_RESTORE.pop();module.read=original
if __name__=="__main__":raise SystemExit(run_explicit_ai_source_runner())
