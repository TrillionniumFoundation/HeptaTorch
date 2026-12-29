"""Verify one existing exact current SOURCE stage and check its real complete IO graph."""
import ast,copy,hashlib,json,os,resource,signal,stat,sys,time,types
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(items):
 d={}
 for k,v in items:need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def ordinary(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary path");return p
def read(row):
 p=ordinary(row["path"])
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  raw=f.read();b=os.fstat(f.fileno())
 c=p.lstat()
 need(all(getattr(a,k)==getattr(b,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"whole exact input identity");return raw
def put(p,raw):
 p=ordinary(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 r=dict(path=str(p),**pin(raw));need(read(r)==raw,"whole create-only output readback");return r
def module(name,row):
 raw=read(row);ast.parse(raw,filename=row["path"]);m=types.ModuleType(name);m.__file__=row["path"];sys.modules[name]=m
 exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def inverse(record,current):
 raw=read(record["original"]);need(pin(raw)==record["before"],"entire original control")
 original=raw
 for e in record["edits"]:
  at=e["offset"];a=e["before"].encode();b=e["after"].encode()
  need(type(at)is int and at>=0 and raw[at:at+len(a)]==a and pin(raw)==e["input"],"complete sequential original edit")
  raw=raw[:at]+b+raw[at+len(a):];need(pin(raw)==e["output"],"whole sequential derived edit")
 need(raw==current and pin(raw)==record["after"],"complete derived control")
 for e in reversed(record["edits"]):
  at=e["offset"];a=e["before"].encode();b=e["after"].encode()
  need(raw[at:at+len(b)]==b,"entire inverse span");raw=raw[:at]+a+raw[at+len(b):]
 need(raw==original,"whole original control regenerated")
 return dict(original=record["original"],current=record["after"],edits=len(record["edits"]),complete_forward_inverse=True)
def main(q):
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated strict Python")
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(120)
 t=time.monotonic_ns();cpu=time.process_time_ns()
 stage=ordinary(q["stage"]);out=ordinary(q["output"])
 need(stage!=out and stage not in out.parents and out not in stage.parents and stage.is_dir()and not out.exists(),"existing fixed stage and new independent diagnostic output")
 need(q["schema"]=="r54.c8fd.complete-stage-preparation-request.v1"and len(q["files"])==23,"whole exact new stage")
 out.mkdir();created={};syntax=[];copied=[];parsed_json=[]
 for item in q["files"]:
  name=item["name"];p=Path(name);need(not p.is_absolute()and str(p)==name and ".."not in p.parts and name not in created,"unique ordinary stage member")
  need(set(item)in({"name","identity","whole_utf8"},{"name","identity","copy_from"}),"one explicit original copy or whole new file")
  raw=item["whole_utf8"].encode()if"whole_utf8"in item else read(item["copy_from"])
  need(pin(raw)==item["identity"],"all complete stage member bytes")
  if "copy_from"in item:copied.append(item["copy_from"])
  if name.endswith(".py"):ast.parse(raw,filename=str(stage/name));compile(raw,str(stage/name),"exec");syntax.append(name)
  if name.endswith(".json"):parse(raw);parsed_json.append(name)
  created[name]=dict(path=str(stage/name),**pin(raw));need(read(created[name])==raw,"whole unchanged existing stage member")
 need(len(syntax)==14,"all fourteen complete Python AST and compile checks")
 manifest_raw=q["manifest_whole_utf8"].encode();manifest=parse(manifest_raw)
 need(pin(manifest_raw)==q["manifest"]and manifest["files"]=={n:{k:r[k]for k in("bytes","sha256")}for n,r in created.items()},"complete pinned manifest and every member")
 need(manifest["resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)and manifest["full_SOURCE_admission"]is None,"original SOURCE resource and no premature qualification")
 manifest_row=dict(path=str(stage/"CONTROL_MANIFEST.json"),**pin(manifest_raw));need(read(manifest_row)==manifest_raw,"whole unchanged existing manifest")
 need({p.relative_to(stage).as_posix()for p in stage.rglob("*")if p.is_file()}==set(created)|{"CONTROL_MANIFEST.json"},"complete closed24 files")
 derivations={name:inverse(record,read(created[name]))for name,record in q["derivations"].items()}
 R=module("_r54_exact_source_outer_preflight",created["RUN_SOURCE_CURRENT.py"])
 S=module("_r54_explicit_default_cpu_weight_supervisor_preflight",created["SOURCE_SUPERVISOR_CPU_WEIGHT.py"])
 SRC=module("_r54_exact_source_definitions_preflight",created["SOURCE_CURRENT.py"])
 IO=module("_r54_exact_io_definitions_preflight",created["AI_SOURCE_IO.py"])
 strict=S.read
 ai=R.bind_ai_io(strict,stage,stage/"IO_BINDINGS.json")
 source_ai=SRC.bind_ai_io(SRC.read,stage,stage/"IO_BINDINGS.json")
 need(source_ai.settings==ai.settings and source_ai.stage_manifest==ai.stage_manifest and source_ai.current_declared==ai.current_declared,
  "actual SOURCE and outer invoke the same complete original-reader IO contract")
 settings=ai.settings;run_q=parse(read(created["RUN_SOURCE_INPUTS.json"]))
 need(run_q["proposal_output"]==settings["source_output"]and run_q["actual_output"]==settings["actual_output"]
  and run_q["io_bindings"]==ai.settings_row,"both exact new output and IO request bindings")
 need(all(not Path(settings[k]).exists()for k in("source_output","actual_output")),"no SOURCE or actual output produced by preparation")
 S.read=ai.read
 try:
  P,current,O=R.bind_inputs(S,stage,manifest,run_q,ai)
  H=current["modules"]["helper"];Prior,prior_q=H.prior_environment(current["static"],ai.read)
  ep=H.load_endpoint(current["static"],ai.read);prior=Prior.load_endpoint(prior_q,ai.read)
  ep["original_static_plan"]=Prior.static_input_plan(prior_q,prior)
  query_endpoint=current["modules"]["query"].endpoint(current["q"]["current_endpoint"],ep["after"],ai.read)
  full_plan=P.current_input_plan(current,ep)
  need(len(full_plan)==745 and sum(r["bytes"]for r in full_plan)==231265368,"whole current745 input plan including complete Query composition")
  need(pin(enc(full_plan))==dict(bytes=210502,sha256="81a2e4e3dcefaac96005a786e61590bcd4c0aaf3c9de2e7f792f5673eef29fa3"),"entire independent original745 plan identity")
  for r in full_plan:
   actual=ai.location(r["path"]);need(IO.ident(actual)==IO.ident(r),"every complete current input has an exact allowed path")
  need(len(current["core_rows"])==38 and len(current["query_rows"])==26
   and sum(r["bytes"]for r in current["query_rows"])==962855,"all complete current model and Query inputs")
  need(R.COUNTS==dict(functions=4470,blocks=44361,instructions=211340,external_calls=26478,unit_count=64)
   and R.EP==current["q"]["current_endpoint"]and R.RESOURCE==settings["resource"],"whole current outer constants")
  query=current["modules"]["query"];page=current["query"]["page_inputs"]
  owner_contract=query.K["owner_contract"]
  def exact_query_input(row):return ai.read(row["path"],row)
  reference_owner,owner_reconstruction=query.reconstruct_reference_owner(
   exact_query_input(owner_contract["reference_parent"]),
   *(exact_query_input(owner_contract["specs"][n])for n in("unroll","loop","directory")))
  builder_raw=ep["after"]["source82"]["tools/current_runtime/build.py"]
  need(pin(builder_raw)==query.K["builder"],"complete original18797 owner parser")
  owner_parser=query.module("_r54_preflight_actual_owner_parser",builder_raw,
   query_endpoint[3][("source82","tools/current_runtime/build.py")]["desktop"]["path"])
  owner_fact=query.owner_relation(owner_parser,ep["after"]["source82"][query.OP],reference_owner,
   exact_query_input(page["before"]),exact_query_input(page["after"]))
  owner_fact_raw=enc(owner_fact)
  need(pin(owner_fact_raw)==dict(bytes=1672171,sha256="d680cc8d82a999759ebbb97c326e1a277762d93e06d0d0e78debfce866a49765"),
   "whole same-function Owner relation equals complete independent source reconstruction")
  owner_fact_row=put(out/"COMPLETE_OWNER_RELATION.json",owner_fact_raw)
  owner_reconstruction_row=put(out/"OWNER_REFERENCE_RECONSTRUCTION.json",enc(owner_reconstruction))
  del owner_fact,owner_fact_raw,owner_parser,reference_owner
  model_relation=ai.verify_query_controller_derivation()
  query=current["modules"]["query"];old_path=query.Path;old_loader=query.module
  with ai.query_scope(query,current["raw_modules"]["query"],current["q"]["modules"]["query"]):pass
  need(query.Path is old_path and query.module is old_loader,"all Query global bindings restored without model execution")
  negatives=[]
  def reject(name,call,message):
   try:call()
   except AssertionError as e:
    need(message in str(e),"intended rejection predicate "+name)
    negatives.append(dict(name=name,rejected=True,type=type(e).__name__,message=str(e)));return
   raise AssertionError("accepted invalid exact IO "+name)
  selected=next(r for r in ai.current_declared if r["path"]in ai.current_files)
  reject("undeclared_current_sibling",lambda:ai.location(selected["path"]+".undeclared"),"unknown input path")
  reject("undeclared_absolute_input",lambda:ai.location(str(stage.parent/"UNDECLARED_R54_INPUT")),"unknown input path")
  reject("parent_path_traversal",lambda:ai.location(str(stage)+"/../UNDECLARED_R54_INPUT"),"normalized absolute path")
  reject("incorrect_expected_current_sha",lambda:ai.read(selected["path"],dict(selected,sha256="0"*64)),"expected bytes match alias")
  def altered_settings(change):
   value=copy.deepcopy(settings);change(value)
   value["current_inputs"].sort(key=lambda r:r["path"])
   value["current_input_count"]=len(value["current_inputs"])
   value["current_input_bytes"]=sum(r["bytes"]for r in value["current_inputs"])
   return IO.AliasIO(strict,value,ai.settings_row,strict(settings["read_aliases"]["path"],settings["read_aliases"]),
    strict(settings["directory_aliases"]["path"],settings["directory_aliases"]),manifest,manifest_row)
  reject("duplicate_current_row",lambda:altered_settings(lambda v:v["current_inputs"].append(dict(v["current_inputs"][0]))),
   "complete sorted current input allowlist")
  reject("current_output_permission_injection",lambda:altered_settings(lambda v:v["current_inputs"].append(dict(path=settings["source_output"]+"/uncreated",bytes=0,sha256=hashlib.sha256(b"").hexdigest()))),
   "current inputs never grant stage or output permissions")
  reject("current_stage_shadow",lambda:altered_settings(lambda v:v["current_inputs"].append(dict(path=str(stage/"SHADOW.py"),bytes=0,sha256=hashlib.sha256(b"").hexdigest()))),
   "current inputs never grant stage or output permissions")
  overlap=next(r for r in ai.current_declared if r["path"]in ai.files)
  def conflict(v):
   item=next(r for r in v["current_inputs"]if r["path"]==overlap["path"]);item["sha256"]="0"*64
  reject("historical_identity_conflict",lambda:altered_settings(conflict),"entire current/original logical identity agrees")
  need(len(negatives)==8,"all eight exact IO permission negatives")
  complete=ai.final_readback()
  need(complete["complete_file_count"]==1046 and complete["complete_input_bytes"]==249582537
   and complete["current_exact_input_count"]==187 and complete["current_exact_input_bytes"]==119877651
   and len(complete["closed_scopes"])==10 and len(ai.directories)==169,
   "all original and current files and real directory closures fully reread")
  need(all(not Path(settings[k]).exists()for k in("source_output","actual_output")),"pure preparation did not start a SOURCE output")
  complete_row=put(out/"COMPLETE_INPUT_READBACK.json",enc(complete))
  negative_row=put(out/"EXACT_IO_NEGATIVE_CONTROLS.json",enc(negatives))
  relation_row=put(out/"SSA_THREE_IDENTITY_EDITS.json",enc(model_relation))
  full_plan_row=put(out/"COMPLETE_CURRENT_INPUT_PLAN.json",enc(full_plan))
  for r in created.values():read(r)
  read(manifest_row)
  report=dict(schema="r54.c8fd.complete-stage-preparation.v1",status="PASS_COMPLETE_STAGE_AST_AND_EXACT_IO_ONLY",
   stage=str(stage),manifest=manifest_row,stage_files=created,stage_count=23,closed_stage_files=24,
   existing_stage_members_reused_byte_exact=True,stage_files_created_by_this_job=False,
   initial_materialization_job="1a2c3cfafc7-49c7-1a76a",initial_failure="preflight byte sum omitted current Parent36; no SOURCE or model execution",
   copied_original_files=copied,complete_python_AST=syntax,complete_JSON=parsed_json,whole_control_derivations=derivations,
   original_input_count=1046,original_input_bytes=249582537,original_directory_count=169,original_closed_scopes=10,
   current_exact_input_count=187,current_exact_input_bytes=119877651,additional_exact_path_count=len(ai.current_files),
   complete_current_input_plan=full_plan_row,complete_current_input_count=len(full_plan),
   current_core_input_count=38,current_query_input_count=26,current_query_input_bytes=962855,
   complete_input_readback=complete_row,exact_IO_negative_controls=negative_row,exact_IO_negative_control_count=8,
   current_SSA_derivation=relation_row,all_query_globals_restored=True,original_Query_23_read_roles_required=True,
   original_Query_23_reads_executed_in_preparation=False,outer_and_SOURCE_binding_functions_executed=True,
   whole_current_input_loading_executed=True,whole_endpoint_input_loading_executed=True,
   whole_Query_endpoint_input_loading_executed=True,whole_Query_composition_input_loaded=True,
   complete_owner_relation=owner_fact_row,complete_original_owner_reconstruction=owner_reconstruction_row,
   actual_same_SOURCE_owner_relation_executed=True,owner_original_declarations=256,
   owner_current_declarations=254,owner_definitions=116,owner_same_body_count=112,
   original_SOURCE_resource=settings["resource"],preparation_resource=dict(cpu_seconds=60,alarm_seconds=120,memory_max_bytes=536870912),
   SOURCE_executed=False,models_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,
   elapsed_ns=time.monotonic_ns()-t,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  rp=put(out/"REPORT.json",enc(report))
  print(json.dumps(dict(status=report["status"],report=rp,stage_files=23,exact_IO_negative_controls=8,SOURCE_executed=False),sort_keys=True),flush=True)
 finally:S.read=strict
if __name__=="__main__":main(parse(sys.stdin.buffer.read()))
