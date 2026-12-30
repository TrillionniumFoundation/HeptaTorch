"""Pure projections from complete actual original30725 preparation. No launch, write, or numerical execution."""
import argparse,ast,copy,hashlib,json,os,stat,types
from pathlib import PurePosixPath

FIXED_PREPARE={"bytes":30725,"sha256":"30d6cdfd22469fe0f546c92c1e064b4e0029d017c93cc2c1c9748a66684bb885"}
FIXED_CONTROL_INPUTS={"bytes":6902,"sha256":"8b825ad642d1974ff9bad713921cd3afd1c03078e237ab3864e283d60d6ed2af"}
FIXED_ENDPOINT={"bytes":6857,"sha256":"f27469db2fd596b70727bc5c03d46c49454c609c80fd18c202e8776f399a2de2"}
ROLE_NAMES=("canonical","matching")
OUTPUT_NAMES=("REQUEST.json","COMPLETE_REQUEST_FORWARD_INVERSE.json","LAUNCH.json","COMPLETE_LAUNCH_FORWARD_INVERSE.json","PREFIX_LAUNCH.json","COMPLETE_PREFIX_LAUNCH_INVERSE.json","EXECUTION_DECLARATION.json")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:
  need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique,parse_constant=lambda v:(_ for _ in()).throw(ValueError(v)))
def normalized(path):
 p=PurePosixPath(path);need(p.is_absolute()and str(p)==path and ".."not in p.parts,"normalized absolute path")
 return p
def derive(read,request):
 need(request["schema"]=="r54.c8fd.original3043.execution-projection-input.v1"and request["ready"]is True,"actual complete preparation is still unbound")
 need(type(request["actual_preparation_report"])is dict,"actual whole preparation report required")
 need(request["original_population"]==3043 and request["original_batch_size"]==128 and request["original_batches"]==24 and request["original_last_batch"]==99 and request["original_native_children"]==48,"complete original3043 population")
 need(request["original_capture_timeout_seconds"]==30 and request["original_replay_timeout_seconds"]==10,"unchanged original native exchange deadlines")
 watched={};ordered=[];seen_bytes={}
 def rd(row):
  need(set(row)=={"path","bytes","sha256"},"exact pinned input row");normalized(row["path"])
  b=read(row);need(type(b)is bytes and pin(b)==ident(row),"complete pinned input: "+row["path"])
  if row["path"]in watched:need(watched[row["path"]]==row and seen_bytes[row["path"]]==b,"one immutable whole input per path")
  watched[row["path"]]=copy.deepcopy(row);seen_bytes[row["path"]]=b;ordered.append(copy.deepcopy(row));return b
 for field,fixed in(("prepare",FIXED_PREPARE),("control_inputs",FIXED_CONTROL_INPUTS),("endpoint",FIXED_ENDPOINT)):
  need(ident(request[field])==fixed,"fixed current "+field)
 source=rd(request["prepare"]);c=parse(rd(request["control_inputs"]));e=parse(rd(request["endpoint"]));R=parse(rd(request["actual_preparation_report"]))
 need(R["schema"]=="r47.current47.original3043-request-preparation.v1"and R["status"]=="PASS_CURRENT_COMPLETE_SOURCE_COLD_BOUND_ORIGINAL3043_PREPARATION_ONLY","complete actual PREPARE terminal status")
 need(R["ready"]is True and R["full_SOURCE_admission"]is True and R["numerical_executed"]is False,"recorded actual preparation only")
 need(R["selected_cases"]==3043 and R["batches_per_client"]==24 and R["native_children_per_client"]==48 and R["unchanged_original_definitions"]==13,"complete original preparation population")
 need(R["timeout_seconds"]==1200 and R["memory_max_bytes"]==4294967296 and R["original_release_before_strict_diff"]is True and R["original_observations_comparison_owner_and_population_unchanged"]is True,"original task resources and comparison")
 need(R["endpoint"]==request["endpoint"]and R["original_controller"]==c["controller"],"whole actual endpoint and worker")
 need(set(R["roles"])==set(ROLE_NAMES),"both independently prepared roles")
 need(rd(R["control_inputs"])==rd(request["control_inputs"]),"actual unchanged control snapshot")
 scope={"__name__":"_pure_original30725_projection","__file__":request["prepare"]["path"]}
 exec(compile(source,request["prepare"]["path"],"exec"),scope)
 need(scope["FROZEN_CURRENT"]==e["current_frozen_target"]==R["current_frozen_target"],"same exact current endpoint target")
 need(R["whole_original_tail"]==scope["TAIL"],"same original whole tail")
 need(e["ready"]is True and e["full_SOURCE_admission"]is True and e["historical_qualification_transferred"]is False,"current complete endpoint only")
 need(e["source_index"]==c["target_index"]and e["native"]==c["target_native"],"exact current source/native")
 fact=R["actual_binding"]
 need(fact["status"]==e["binding_status"]and fact["all65_record_bytes_checked"]is True and fact["all_stack_paths_recomputed"]is True,"recorded fresh complete binding")
 need(fact["complete_current_clients"]["all28_whole_files_checked"]is True and fact["complete_current_clients"]["separate_post_cold_overlay"]is False,"recorded all28 clients")
 need(fact["complete_source_and_cold"]["status"]=="PASS_RECORDED_CUMULATIVE_SOURCE_AND_ACTUAL65_ONLY","recorded SOURCE and original65 binding scope")
 bq=parse(rd(e["binding_request"]));sc=parse(rd(bq["source_cold_endpoint"]))
 need(sc["source_index"]==e["source_index"]and bq["native"]==e["native"],"exact factory endpoint relation")
 fixed_names=("controller","published_controller","published_request","actual544_request","canonical","matching","canonical_launch","matching_launch","canonical_prefix_launch","matching_prefix_launch","prefix_controller","prefix_runner","operator","operator_entry","operator_records")
 originals={}
 for name in fixed_names:
  expected=scope["IDS"].get(name)
  if expected is not None:need(ident(c[name])==dict(bytes=expected[0],sha256=expected[1]),"fixed original identity "+name)
  originals[name]=rd(c[name])
 need(scope["definitions"](originals["published_controller"])==scope["definitions"](originals["controller"])and len(scope["definitions"](originals["controller"]))==13,"all13 original definitions")
 anchor=scope["ANCHOR"];old=originals["published_controller"];cur=originals["controller"]
 need(old.count(anchor)==cur.count(anchor)==1,"unique original tail")
 need(old[old.index(anchor)+1:]==cur[cur.index(anchor)+1:]and pin(cur[cur.index(anchor)+1:])==scope["TAIL"],"whole original numerical/Owner loop")
 out=normalized(c["prepared_output"]);need(request["actual_preparation_report"]["path"]==str(out/"REPORT.json"),"actual terminal output path")
 generated={}
 def put(path,value):
  path=str(path);normalized(path);b=value if type(value)is bytes else enc(value)
  need(path not in generated,"one exact projected output");generated[path]=b;return dict(path=path,**pin(b))
 scope["put"]=put
 files={};roles={};inverse_summary={}
 profiles=request["profiles"]
 need(set(profiles)=={"prefix","operator_prepare","operator_execute"},"all three explicit outer profiles")
 for name,timeout in(("prefix",625),("operator_prepare",120),("operator_execute",1300)):
  p=profiles[name];need(p["timeout_seconds"]==timeout and p["memory_max_bytes"]==4294967296 and p["nice"]==0,"frozen root-review outer envelope "+name)
 need(profiles["prefix"]["original_child_timeout_seconds"]==600 and profiles["prefix"]["original_child_address_space_bytes"]==4294967296,"original prefix600/4GiB")
 need(profiles["operator_execute"]["original_task_timeout_seconds"]==1200 and profiles["operator_execute"]["original_task_memory_max_bytes"]==4294967296 and profiles["operator_execute"]["original_supervisor_wait_seconds"]==1245,"original native task and supervisor deadlines")
 need(profiles["prefix"]["env"]=={"PYTHONHASHSEED":"0"},"prefix outer environment")
 for name in("operator_prepare","operator_execute"):need(profiles[name]["env"]=={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8"},"original operator environment")
 for role in ROLE_NAMES:
  rr=R["roles"][role];q=copy.deepcopy(parse(originals[role]))
  for k in("binding","binding_request","source_index","cold_report","native"):q[k]=e[k]
  q["cold_authority"]=sc["cold_authority"];q["client_root"]=e["client_roots"][role];q["output"]=str(PurePosixPath(c["native_output"])/role)
  q["current_source_contract"]["binding_status"]=e["binding_status"];q["current_source_contract"]["cold_status"]=e["cold_status"]
  proof=scope["projection"](originals["published_request"],originals["actual544_request"],q,c["actual544_request"])
  pp=put(out/role/"COMPLETE_REQUEST_FORWARD_INVERSE.json",proof);q["current_request_projection"]=pp
  qb=enc(q);qp=put(out/role/"REQUEST.json",qb)
  launch=dict(host="ai395",executable=q["current_source_contract"]["python_execution_mapping"]["physical"]["path"],args=["-I","-S","-B",q["worker"]["path"]],stdin=qb.decode(),cwd="/home/qq/HeptaTorch-work",env={"PYTHONHASHSEED":"0"},timeout_seconds=1200,memory_max_bytes=4294967296,nice=0,cpu_quota_percent=None,idempotency_key="r54-c8fd-original3043-"+e["source_index"]["sha256"][:16]+"-"+role+"-v1")
  lp=put(out/role/"LAUNCH.json",launch)
  dp=scope["execution_declaration"](c,originals,role,q,qp,lp,launch,out)
  need(rr==dict(request=qp,inverse=pp,launch=lp,execution_declaration=dp),"all actual report role fields exact")
  for name in OUTPUT_NAMES:
   path=str(out/role/name);need(path in generated,"all7 generated original files")
   need(rd(dict(path=path,**pin(generated[path])))==generated[path],"whole actual role file equals original30725 projection")
  dr=generated[dp["path"]];d=parse(dr)
  commands={"prefix":"prefix_command","operator_prepare":"operator_prepare_command","operator_execute":"operator_execute_command"}
  role_files={}
  for stage,field in commands.items():
   command=d[field];need(type(command)is list and command[0]=="/usr/bin/python3"and command[1:4]==["-I","-S","-B"],"original whole declared command")
   profile=profiles[stage]
   args=dict(host=d["host"],executable=command[0],args=command[1:],cwd=launch["cwd"],env=profile["env"],timeout_seconds=profile["timeout_seconds"],memory_max_bytes=profile["memory_max_bytes"],nice=profile["nice"],idempotency_key="r54-c8fd-original3043-"+role+"-"+stage.replace("_","-")+"-"+dp["sha256"][:16]+"-v1")
   ar=enc(args);name=role+"/"+stage.upper()+"_EXECUTION_ARGS.json";files[name]=ar
   retained={k:copy.deepcopy(v)for k,v in d.items()if k!=field}
   reconstruct=copy.deepcopy(retained);reconstruct[field]=[args["executable"],*args["args"]]
   need(enc(reconstruct)==dr,"full declaration inverse from exact command projection")
   inv=dict(schema="r54.c8fd.original3043.declared-command-tool-projection-inverse.v1",source=dp,whole_before_utf8=dr.decode(),selected_command_field=field,retained_declaration_fields=retained,whole_execution_args_utf8=ar.decode(),execution_args=pin(ar),copied_host=d["host"],new_outer_supervision_profile=profile,added_tool_fields={k:v for k,v in args.items()if k not in("host","executable","args")},complete_forward_inverse=True,original_task_or_prefix_resources_changed=False,original_native_launch_cpu_quota_null_preserved=True,tool_cpu_quota_percent_omitted=True,H_process_started=False)
   ir=enc(inv);files[role+"/"+stage.upper()+"_COMPLETE_PROJECTION_INVERSE.json"]=ir
   role_files[stage]=dict(name=name,**pin(ar),whole_argv_preserved=True,original_declaration=dp,prerequisites=d["prerequisites"])
  roles[role]=role_files
  inverse_summary[role]=dict(all7_actual_original30725_products_equal=True,full_request_both_original_inverses=True,original_native_launch_inverse=True,original_prefix_launch_inverse=True,all_declaration_fields_verified=True,native_launch_metadata=lp)
 need(len(generated)==14,"complete two-role14 population")
 for row in list(watched.values()):rd(row)
 proof=dict(schema="r54.c8fd.original3043.complete-execution-projection-proof.v1",status="PASS_PURE_COMPLETE_ACTUAL_PREPARE_PROJECTIONS_ONLY",actual_preparation_report=request["actual_preparation_report"],actual_endpoint=request["endpoint"],original_prepare=request["prepare"],original_control_inputs=request["control_inputs"],original_control_main_executed=False,source_owned_projection_helpers_executed=True,actual_binding_reexecuted=False,numerical_executed=False,native_executed=False,H_process_started=False,original_task_resources_changed=False,new_outer_supervision_profiles=profiles,roles=roles,inverses=inverse_summary,original_population=3043,clients=2,original_batch_size=128,original_batches_per_client=24,original_last_batch=99,original_native_children_per_client=48,original_capture_timeout_seconds=30,original_replay_timeout_seconds=10,complete_watched_inputs=watched,ordered_input_reads=ordered,root_execution_order=["canonical.prefix","matching.prefix","canonical.operator_prepare","matching.operator_prepare","canonical.operator_execute","matching.operator_execute"],required_per_role_gate="full actual prefix REPORT and ACTUAL, then actual original operator preparation report, then root unique heavy window",full3043_qualification=None,full_PyTorch_qualification=None)
 return files,proof
