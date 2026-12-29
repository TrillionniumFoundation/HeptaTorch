"""Create only the explicit AI SOURCE stage and verify its complete IO contract.
This controller executes no SOURCE main, model main, HIA interpreter, compiler or native image.
"""
import argparse,ast,copy,hashlib,json,os,resource,signal,stat,sys,time,traceback,types
from pathlib import Path
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(values):
 out={}
 for k,v in values:need(k not in out,"unique JSON field");out[k]=v
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary file")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat()
  need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 finally:os.close(fd)
 if expected is not None:need(pin(b)==ident(expected),"complete byte identity "+str(p))
 return b
def put(path,value):
 raw=value if type(value)is bytes else enc(value);path=Path(path)
 need(path.is_absolute()and not any(p.is_symlink()for p in(path,*path.parents)),"ordinary independent control output")
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(read(path)==raw,"whole create-only output readback")
 return dict(path=str(path),**pin(raw))
def module(name,raw,path):
 ast.parse(raw);m=types.ModuleType(name);m.__file__=str(path)
 exec(compile(raw,str(path),"exec"),m.__dict__);return m
def definitions(raw):
 tree=ast.parse(raw);lines=raw.splitlines(keepends=True);out={}
 for n in tree.body:
  if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
   need(n.name not in out,"unique whole top-level definition")
   out[n.name]=b"".join(lines[n.lineno-1:n.end_lineno])
 return out
def complete_inverse(document,expected_edits):
 before=document["before"]["whole_utf8"].encode();after=document["after"]["whole_utf8"].encode()
 need(pin(before)==ident(document["before"])and pin(after)==ident(document["after"]),"complete inverse endpoint pins")
 need(len(document["edits"])==expected_edits,"complete frozen edit population")
 value=before;records=[]
 for change in document["edits"]:
  a,z=change["before"].encode(),change["after"].encode()
  need(a and a!=z and value.count(a)==1,"unique entire forward edit")
  if "input"in change:need(pin(value)==change["input"],"whole forward intermediate identity")
  old=value;value=value.replace(a,z,1)
  need(value.count(z)==1 and value.replace(z,a,1)==old,"whole edit forward/reverse")
  if "output"in change:need(pin(value)==change["output"],"whole output intermediate identity")
  records.append(dict(label=change.get("label","exact_change_"+str(len(records)+1)),before=pin(a),after=pin(z),input=pin(old),output=pin(value)))
 need(value==after,"whole forward endpoint")
 for change in reversed(document["edits"]):
  a,z=change["before"].encode(),change["after"].encode()
  need(value.count(z)==1,"unique reverse edit");value=value.replace(z,a,1)
 need(value==before,"whole reverse endpoint")
 return before,after,records
def verify_previous_stage23_chain(immediate,rows,bundle):
 need(immediate["schema"]=="r47.ai-source.explicit-stage23-and-whole-inverses.v5"and len(immediate["files"])==23,
  "whole actual previous twenty-three-file stage")
 old_rows={r["name"]:r for r in immediate["files"]}
 need(set(old_rows)==set(rows),"same complete stage23 membership")
 for name,r in old_rows.items():
  need(read(r["path"],r)==r["whole_utf8"].encode(),"whole previous failed-stage member remains unchanged")
 old_inputs={};relations={}
 for key,role,n,count in(
  ("source_increment_inverse","source","SOURCE_CURRENT.py",12),
  ("runner_increment_inverse","runner","RUN_SOURCE_CURRENT.py",28),
  ("io_increment_inverse","io","AI_SOURCE_IO.py",25)):
  row=immediate["inverse_documents"][key];raw=read(row["path"],row);old_inputs[key]=(row,raw)
  old=parse(raw);new=parse(bundle[key]["whole_utf8"]);a,z,_=complete_inverse(old,count)
  need(z==old_rows[n]["whole_utf8"].encode()and new["before"]==old["before"]
   and new["edits"][:count]==old["edits"]and len(new["edits"])>count,
   "entire previous source/runner/IO inverse prefix retained")
  value=dict(before=old["after"],after=new["after"],edits=new["edits"][count:])
  _,current,steps=complete_inverse(value,len(new["edits"])-count)
  need(current==rows[n]["whole_utf8"].encode(),"whole immediate previous-to-current code endpoint")
  relations[role]=steps
 key="unit_inverse";row=immediate["inverse_documents"][key];raw=read(row["path"],row);old_inputs[key]=(row,raw)
 prior=parse(raw);current=parse(bundle[key]["whole_utf8"]);unit_steps={}
 names={"assets":"CURRENT_ASSETS.json","core":"FULL_SEMANTIC_CORE_CURRENT.py","task":"CORE_GROUP_TASK_CURRENT.py",
  "query":"PAGE_CURSOR_QUERY_INTEGRATION.py","queryTask":"PAGE_CURSOR_QUERY_GROUP_TASK.py","packet":"PAGE_CURSOR_QUERY_INPUTS.json","support":"CURRENT_SOURCE_SUPPORT.py"}
 need(set(prior["relations"])==set(current["relations"])==set(names),"entire seven current unit relations")
 for role,name in names.items():
  a=prior["relations"][role];z=current["relations"][role];count=len(a["edits"])
  need(a["after"]["whole_utf8"]==old_rows[name]["whole_utf8"]and z["before"]==a["before"]
   and z["edits"][:count]==a["edits"]and len(z["edits"])>count,"entire previous unit relation prefix preserved")
  value=dict(before=a["after"],after=z["after"],edits=[dict(before=e["before_utf8"],after=e["after_utf8"],label=e["label"])for e in z["edits"][count:]])
  _,after,steps=complete_inverse(value,len(value["edits"]))
  need(after==rows[name]["whole_utf8"].encode(),"all immediate unit controls exactly reproduced")
  unit_steps[role]=steps
 unchanged=("MODEL_ENTITY_RELOCATION.py","MODEL_BINDING_CHECK_RELOCATED.py","ORIGINAL_BINDING_WHOLE_INVERSE.json","ORIGINAL_SOURCE_SUPERVISOR.py","LOCAL_STAGE_ENTRY.py")
 for name in unchanged:need(old_rows[name]["whole_utf8"]==rows[name]["whole_utf8"],"entire unaffected model/supervisor callable retained")
 old_stage=immediate["stage"];new_stage=bundle["stage"]
 a=old_rows["CHECK_MODELS_RELOCATED.py"]["whole_utf8"];z=rows["CHECK_MODELS_RELOCATED.py"]["whole_utf8"]
 before=old_stage+"/MODEL_ENTITY_RELOCATION.py";after=new_stage+"/MODEL_ENTITY_RELOCATION.py"
 need(a.count(before)==z.count(after)==1 and a.replace(before,after,1)==z and z.replace(after,before,1)==a,
  "only embedded explicit module locator changes in original300 controller")
 a=parse(old_rows["MODEL_ENTITY_BINDING.json"]["whole_utf8"]);z=parse(rows["MODEL_ENTITY_BINDING.json"]["whole_utf8"])
 a["current_program"]=pin(rows["CHECK_MODELS_RELOCATED.py"]["whole_utf8"].encode())
 need(a==z,"original300 declaration changes only derived complete code identity")
 return dict(whole_previous_stage_members=23,all_original_previous_members_unchanged=True,
  immediate_source_runner_io_steps=relations,immediate_unit_steps=unit_steps,
  original_model_and_supervisor_unchanged_files=list(unchanged),
  original300_change_only_explicit_module_locator=True,
  reread_inputs=old_inputs,previous_member_rows=list(old_rows.values()))

def original_supervisor_admission_controls(rows,cli,stage,probes):
 supervisor_raw=rows["ORIGINAL_SOURCE_SUPERVISOR.py"]["whole_utf8"].encode()
 supervisor_path=stage/"ORIGINAL_SOURCE_SUPERVISOR.py"
 need(read(supervisor_path,rows["ORIGINAL_SOURCE_SUPERVISOR.py"])==supervisor_raw,
  "complete original supervisor actual file")
 SV=module("_preflight_exact_original_supervisor_admission",supervisor_raw,supervisor_path)
 original_run=SV.run_bounded;original_manager=SV.manager_query;original_read=SV.read
 original_functions=definitions(supervisor_raw)
 need("run_bounded"in original_functions and "manager_query"in original_functions and "read"in original_functions,
  "entire original supervisor callables")
 source_row=dict(path=str(stage/"SOURCE_CURRENT.py"),**ident(rows["SOURCE_CURRENT.py"]))
 need(cli["stage"]["script"]=="SOURCE_CURRENT.py"and cli["stage"]["command"][4]==source_row["path"],
  "actual frozen SOURCE CLI used by original admission")
 positive=[];negative=[];all_calls=[]
 class AdmissionStop(BaseException):pass
 def one(label,change=None,expected=None,change_cfg=None):
  actual=parse(enc(cli["stage"]));cfg=dict(repository_inputs={"SOURCE_CURRENT.py":ident(source_row)})
  if change:change(actual)
  if change_cfg:change_cfg(cfg)
  destination=probes/("original-supervisor-admission-"+label)
  need(not destination.exists(),"fresh controlled admission output")
  manager_calls=[];run_calls=[];read_calls=[];read_returns=[]
  environment={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8"}
  previous_profile=sys.getprofile()
  def stop(unit,env):
   manager_calls.append(dict(unit=unit,environment_is_original_object=env is environment))
   raise AdmissionStop()
  def trace(frame,event,arg):
   if event=="call"and frame.f_code is original_run.__code__:run_calls.append(True)
   if frame.f_code is original_read.__code__:
    if event=="call":read_calls.append(dict(path=str(frame.f_locals["path"]),expected=copy.deepcopy(frame.f_locals["expected"])))
    elif event=="return"and type(arg)is bytes:read_returns.append(pin(arg))
  outcome=None
  try:
   SV.manager_query=stop;sys.setprofile(trace)
   try:
    original_run(actual,stage,destination,stage,environment,cfg)
   except AdmissionStop:
    need(expected is None,"invalid admission reached original manager-query boundary")
    outcome=dict(name=label,original_run_bounded_entered=True,controlled_stop_at_first_manager_query=True,
     original_strict_cli_read=source_row,manager_calls=manager_calls,original_reader_calls=read_calls,
     original_reader_returns=read_returns,no_manager_command_executed=True)
   except Exception as error:
    need(expected is not None and type(error)is ValueError and expected in str(error),
     "exact original supervisor rejection "+label+": "+type(error).__name__+": "+str(error))
    outcome=dict(name=label,rejected=True,type=type(error).__name__,message=str(error),
     original_run_bounded_entered=True,manager_calls=manager_calls,original_reader_calls=read_calls,
     original_reader_returns=read_returns)
   else:raise AssertionError("original admission unexpectedly returned")
  finally:
   sys.setprofile(previous_profile);SV.manager_query=original_manager
  need(SV.run_bounded is original_run and SV.read is original_read and SV.manager_query is original_manager
   and sys.getprofile()is previous_profile,"all original admission bindings and profiler restored")
  need(len(run_calls)==1,"exactly one complete original admission invocation")
  if expected is None:
   need(manager_calls==[dict(unit=cli["stage"]["unit"],environment_is_original_object=True)]
    and read_calls==[dict(path=source_row["path"],expected=ident(source_row))]
    and read_returns==[ident(source_row)],"original actual script complete strict read before manager boundary")
   expected_directory=destination/"receipts"/cli["stage"]["name"]
   need(expected_directory.is_dir()and not list(expected_directory.iterdir())
    and not any(p.is_file()for p in destination.rglob("*")),"only original pre-manager fixture directory created")
   positive.append(outcome)
  else:
   need(manager_calls==[]and not destination.exists(),"bad name/unit/budget/CLI rejected before any manager query or output directory")
   negative.append(outcome)
  all_calls.append(dict(name=label,original_function_calls=len(run_calls),actual_manager_commands=0,
   complete_source_read_calls=len(read_calls),bindings_restored=True))
 one("actual_frozen_name_unit_budget_and_cli")
 one("wrong_name_pair",lambda s:s.update(name=s["name"]+"-other"),"explicit new local unit")
 one("invalid_name_syntax",lambda s:s.update(name="Invalid_Name",unit="heptatorch-r47-c188-Invalid_Name-followupv2.service"),"explicit new local unit")
 one("wrong_fixed_suffix",lambda s:s.update(unit="heptatorch-r47-c188-"+s["name"]+"-followupv3.service"),"explicit new local unit")
 one("previous_failed_v3_pair",lambda s:s.update(name="page-cursor-current47-source-v1",
  unit="heptatorch-r47-c188-page-cursor-current47-source-v1-followupv3.service"),"explicit new local unit")
 one("timeout_lower",lambda s:s.update(timeout_seconds=179),"fixed new source resource declaration")
 one("timeout_higher",lambda s:s.update(timeout_seconds=181),"fixed new source resource declaration")
 one("memory_lower",lambda s:s.update(memory_max_bytes=2147483647),"fixed new source resource declaration")
 one("memory_higher",lambda s:s.update(memory_max_bytes=2147483649),"fixed new source resource declaration")
 one("wrong_python",lambda s:s["command"].__setitem__(0,"/usr/bin/python"),"exact CLI prefix")
 one("missing_isolated_flag",lambda s:s["command"].__setitem__(1,"-E"),"exact CLI prefix")
 one("missing_no_site_flag",lambda s:s["command"].__setitem__(2,"-s"),"exact CLI prefix")
 one("missing_no_bytecode_flag",lambda s:s["command"].__setitem__(3,"-O"),"exact CLI prefix")
 one("wrong_source_cli_locator",lambda s:s["command"].__setitem__(4,str(stage/"RUN_SOURCE_CURRENT.py")),"exact CLI prefix")
 one("parent_traversal_script",lambda s:s.update(script="../SOURCE_CURRENT.py"),"normalized relative path")
 one("wrong_complete_cli_pin",expected="complete fixed file",change_cfg=lambda c:c["repository_inputs"]["SOURCE_CURRENT.py"].update(sha256="0"*64))
 need(len(positive)==1 and len(negative)==15 and len(all_calls)==16,"entire original supervisor admission controls")
 need(read(supervisor_path,rows["ORIGINAL_SOURCE_SUPERVISOR.py"])==supervisor_raw,
  "whole original supervisor finally unchanged")
 return dict(schema="r47.original-supervisor-actual-admission-prefix-controls.v1",
  status="PASS_ORIGINAL_SUPERVISOR_ADMISSION_PREFIX_ONLY",original_supervisor=pin(supervisor_raw),
  entire_original_run_bounded=pin(original_functions["run_bounded"]),entire_original_strict_reader=pin(original_functions["read"]),
  positive_controls=positive,negative_controls=negative,all_original_invocations=all_calls,
  all_original_bindings_restored=True,original_supervisor_bytes_and_predicates_unchanged=True,
  original_SOURCE_limits=dict(timeout_seconds=180,memory_max_bytes=2147483648),
  first_manager_query_replaced_only_by_private_controlled_stop=True,actual_manager_commands=0,
  SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)

def verify_actual_page_inverse_regression(q,rb,ra):
 fixed=q["page_inverse_regression"]
 expected=dict(
  report=dict(path="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-source-page-inverse-diagnostic-v1/REPORT.json",bytes=2736,sha256="71e6e0ee7ccfce20bc7ba451d785618b419821075a45c687e12bf1718a000886"),
  proof=dict(path="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-source-page-inverse-diagnostic-v1/COMPLETE_PAGE_INVERSE_OBJECTS.json",bytes=379765,sha256="6ea653a234a8248f5f586bbc751fee3af3212719a62592199adbbdb0d244bd90"))
 need(fixed==expected,"entire actual original tuple/JSON regression evidence")
 inputs={k:(row,read(row["path"],row))for k,row in fixed.items()}
 r=parse(inputs["report"][1]);p=parse(inputs["proof"][1])
 need(r["status"]=="PASS_ACTUAL_PAGE_INVERSE_TUPLE_JSON_REGRESSION_ONLY"and r["complete_comparison"]==fixed["proof"]
  and r["all_inputs_unchanged"]is True and r["negative_controls"]==249 and r["full_SOURCE_admission"]is None,
  "complete actual original inverse regression result")
 need(r["SOURCE_executed"]is False and r["models_executed"]is False and r["native_executed"]is False
  and r["HIA_parser_executed"]is False and r["complete_original_helper_called"]is True,
  "actual pure inverse regression scope without inherited SOURCE")
 original=rb["verify_current_construction"];candidate=ra["verify_current_construction"]
 a=b'need(page_inverse==value["complete_current_page_cursor_inverse"],"complete original12 edits, three member inverses and107 unchanged members independently recalculated")'
 z=b'need(enc(page_inverse)==enc(value["complete_current_page_cursor_inverse"]),"complete original12 edits, three member inverses and107 unchanged members independently recalculated")'
 need(original.count(a)==candidate.count(z)==1 and original.replace(a,z,1)==candidate and candidate.replace(z,a,1)==original,
  "entire original verifier has exactly the whole canonical JSON comparison repair")
 need(p["original_verifier_function"]["whole_utf8"].encode()==original
  and p["candidate_verifier_function"]["whole_utf8"].encode()==candidate
  and pin(original)==ident(p["original_verifier_function"])and pin(candidate)==ident(p["candidate_verifier_function"]),
  "actual regression exercised these two complete verifier functions")
 left=p["recomputed_complete_object"];right=p["saved_complete_object"]
 need(enc(left)==enc(right)and len(left["all110"])==110 and len(left["changed"])==3 and left["unchanged"]==107
  and len(left["whole_twelve_step_function_inverse"]["edits"])==12 and left["whole_manifest_forward_inverse"]is True,
  "all complete JSON fields and original110/12/3/107 preserved")
 lt={v["path"]:v["type"]for v in p["recomputed_every_type"]};rt={v["path"]:v["type"]for v in p["saved_every_type"]}
 need(len(lt)==len(p["recomputed_every_type"])==len(rt)==len(p["saved_every_type"])==1205 and set(lt)==set(rt),
  "entire1205 typed paths")
 different=[path for path in sorted(lt)if lt[path]!=rt[path]]
 need(different==["/changed/0","/changed/1","/changed/2"]and all(lt[path]=="tuple"and rt[path]=="list"for path in different)
  and p["every_typed_difference"]==r["only_typed_differences"]and len(p["every_typed_difference"])==3,
  "only the three complete changed-member tuple/list representations differ")
 need(len(p["negative_controls"])==249 and len({x["name"]for x in p["negative_controls"]})==249
  and all(x["accepted"]is False for x in p["negative_controls"])
  and p["original_python_equality"]is False and p["complete_canonical_json_equality"]is True
  and p["original_failure"]==r["actual_original_failure_reproduced"]
  and p["original_failure"]["type"]=="AssertionError"
  and p["original_failure"]["message"]=="complete original12 edits, three member inverses and107 unchanged members independently recalculated",
  "entire actual failure and all249 full-comparison negatives")
 return dict(actual_evidence=fixed,complete_original_verifier=pin(original),complete_current_verifier=pin(candidate),
  exact_one_full_comparison_edit=True,complete_forward_and_reverse_equal=True,
  only_type_paths=different,all1205_paths_verified=True,all249_negative_records_verified=True,
  original110_12_3_107_preserved=True,full_SOURCE_admission=None),inputs

def original_runner_IO_request_controls(q,rows,IO,cli,stage):
 repair_raw=read(q["metadata_repair"]["path"],q["metadata_repair"]);repair=parse(repair_raw)
 need(repair["schema"]=="r47.ai-source.v5-exact-two-metadata-IO-identity-repair.v1"
      and repair["stage"]==str(stage)and len(repair["changes"])==2 and len(repair["unchanged_members"])==21,
      "entire explicit two-leaf repair and unchanged21 scope")
 inputs={"metadata_repair":(q["metadata_repair"],repair_raw)};changes={}
 for entry in repair["changes"]:
  a,z,steps=complete_inverse(entry,1);name=entry["name"]
  need(name in("RUN_SOURCE_INPUTS.json","CONTROL_MANIFEST.json")and name not in changes
       and z==rows[name]["whole_utf8"].encode()and entry["path"]==str(stage/name),"whole exact two metadata repair endpoints")
  archived=dict(path=repair["proposed_archive_root"]+"/actual/original-entities/"+name,**ident(entry["before"]))
  original=read(archived["path"],archived);need(original==a,"actual retained whole original metadata file")
  inputs["preserved_original_"+name]=(archived,original);changes[name]=dict(before=a,after=z,steps=steps)
 need(set(changes)=={"RUN_SOURCE_INPUTS.json","CONTROL_MANIFEST.json"},"all two complete metadata repairs")
 for row in repair["unchanged_members"]:
  need(row["name"]in rows and ident(row)==ident(rows[row["name"]]),"all21 complete unaffected stage identities")
 old_cli=parse(changes["RUN_SOURCE_INPUTS.json"]["before"])
 settings=dict(path=str(stage/"IO_BINDINGS.json"),**ident(rows["IO_BINDINGS.json"]))
 need(cli["io_bindings"]==settings==IO.settings_row and dict(old_cli,io_bindings=settings)==cli,
      "entire CLI only changes to the actual complete IO settings identity")
 before_mf=parse(changes["CONTROL_MANIFEST.json"]["before"]);after_mf=parse(changes["CONTROL_MANIFEST.json"]["after"])
 before_mf["files"]["RUN_SOURCE_INPUTS.json"]=ident(rows["RUN_SOURCE_INPUTS.json"])
 need(before_mf==after_mf,"entire manifest changes only the exact complete CLI identity")
 runner_raw=rows["RUN_SOURCE_CURRENT.py"]["whole_utf8"].encode()
 runner=module("_preflight_complete_original_v5_runner_guard",runner_raw,stage/"RUN_SOURCE_CURRENT.py")
 tree=ast.parse(runner_raw);mains=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="main"]
 need(len(mains)==1,"one complete original runner main")
 message="whole explicit new output and IO request"
 nodes=[n for n in ast.walk(mains[0])if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)
        and isinstance(n.value.func,ast.Name)and n.value.func.id=="need"and len(n.value.args)==2
        and isinstance(n.value.args[1],ast.Constant)and n.value.args[1].value==message]
 need(len(nodes)==1,"exact original IO admission guard in the full frozen runner")
 node=nodes[0];lines=runner_raw.splitlines(keepends=True);guard=b"".join(lines[node.lineno-1:node.end_lineno])
 expected=(repair["expected_original_runner_guard"]["exact_source"]+"\n").encode()
 need(guard==expected,"complete original guard bytes unchanged")
 guard_code=compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(node)],type_ignores=[])),runner.__file__,"exec")
 def invoke(value):
  namespace=dict(q=value,out=Path(value["actual_output"]),AIIO=IO,Path=runner.Path,need=runner.need)
  exec(guard_code,namespace)
 calls=[]
 def trace(frame,event,arg):
  if event=="call"and frame.f_code is runner.main.__code__:calls.append("main")
 positives=[];negatives=[];previous_profiler=sys.getprofile()
 try:
  sys.setprofile(trace)
  invoke(cli);positives.append(dict(name="whole_current_CLI_and_actual_IO_settings",request=pin(rows["RUN_SOURCE_INPUTS.json"]["whole_utf8"].encode()),settings=settings))
  cases=[("exact_original_broken_CLI",old_cli)]
  def mutated(name,change):
   value=parse(rows["RUN_SOURCE_INPUTS.json"]["whole_utf8"].encode());change(value);cases.append((name,value))
  mutated("IO_row_wrong_path",lambda v:v["io_bindings"].update(path=settings["path"]+".unknown"))
  mutated("IO_row_wrong_size",lambda v:v["io_bindings"].update(bytes=settings["bytes"]+1))
  mutated("IO_row_wrong_SHA256",lambda v:v["io_bindings"].update(sha256="0"*64))
  mutated("IO_row_extra_field",lambda v:v["io_bindings"].update(unexpected=True))
  mutated("IO_row_missing_SHA256",lambda v:v["io_bindings"].pop("sha256"))
  mutated("wrong_outer_output_root",lambda v:v.update(actual_output=v["actual_output"]+".unknown"))
  mutated("wrong_inner_output_root",lambda v:v.update(proposal_output=v["proposal_output"]+".unknown"))
  for name,value in cases:
   try:invoke(value)
   except AssertionError as error:
    need(str(error)==message,"one exact unchanged original rejection "+name)
    negatives.append(dict(name=name,type=type(error).__name__,message=str(error),request=pin(enc(value)),rejected=True))
   else:raise AssertionError("original complete IO guard accepted "+name)
 finally:sys.setprofile(previous_profiler)
 need(len(positives)==1 and len(negatives)==8 and not calls and sys.getprofile()is previous_profiler,
      "all original guard controls, no runner main and complete profiler restoration")
 return dict(schema="r47.ai-source.original-runner-whole-IO-admission-controls.v1",
  entire_runner=pin(runner_raw),entire_main=pin(definitions(runner_raw)["main"]),exact_guard_bytes=pin(guard),
  exact_original_guard_utf8=guard.decode(),AST_node_selected_from_original_main=True,original_predicate_reimplemented=False,
  positive_controls=positives,negative_controls=negatives,original_guard_invocations=9,
  all23_stage_identity_edges_checked=True,only_two64hex_metadata_leaves_changed=True,
  actual_original_two_entities_fully_read=True,all21_other_files_unchanged=True,
  runner_main_calls=0,SOURCE_calls=0,model_calls=0,full_SOURCE_admission=None),inputs

def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated definitions-only control")
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
 signal.alarm(30);os.nice(19)
 ap=argparse.ArgumentParser();ap.add_argument("--request",type=Path,required=True);ap.add_argument("--request-sha256",required=True);args=ap.parse_args()
 qraw=read(args.request);need(pin(qraw)["sha256"]==args.request_sha256,"exact full preflight request");q=parse(qraw)
 need(q["schema"]=="r47.ai-source.explicit-io-preflight-request.v5b"and q["ready"]is True
  and q["resource"]==dict(cpu_seconds=15,alarm_seconds=30,memory_bytes=536870912)
  and q["allow_SOURCE_execution"]is False and q["allow_model_execution"]is False
  and q["allow_native_execution"]is False and q["allow_compilation"]is False,"only original small control budget and no execution qualification")
 need(str(args.request)==q["request_path"]and Path(__file__).absolute()==Path(q["controller"]["path"]),"actual fixed preflight controller")
 self_raw=read(q["controller"]["path"],q["controller"]);bundle_raw=read(q["bundle"]["path"],q["bundle"]);bundle=parse(bundle_raw)
 prior_raw=read(q["prior_stage_bundle"]["path"],q["prior_stage_bundle"]);prior=parse(prior_raw)
 previous_raw=read(q["previous_stage_bundle"]["path"],q["previous_stage_bundle"]);previous=parse(previous_raw)
 immediate_raw=read(q["immediate_stage23_bundle"]["path"],q["immediate_stage23_bundle"]);immediate=parse(immediate_raw)
 need(previous["schema"]=="r47.ai-source.explicit-stage15-and-whole-inverses.v3"and len(previous["files"])==15,"entire immediate frozen stage15")
 inverse_inputs={}
 for name,row in bundle["inverse_documents"].items():
  data=read(row["path"],row);inverse_inputs[name]=(row,data);bundle[name]=dict(row,whole_utf8=data.decode())
 need(prior["schema"]=="r47.ai-source.explicit-stage-and-whole-inverses.v2"and len(prior["files"])==9,"entire original actual nine-file stage and inverse evidence")
 stage=Path(bundle["stage"]);out=Path(q["output"]);need(not out.exists(),"new independent preflight result");out.mkdir(parents=True)
 started=time.monotonic();cpu=time.process_time();R=dict(schema="r47.ai-source.explicit-io-preflight-result.v1",status="STARTING",
  SOURCE_executed=False,model_executed=False,HIA_interpreter_executed=False,native_executed=False,compiler_executed=False,
  full_SOURCE_admission=None,resource=q["resource"],original_SOURCE_resource=bundle["original_resources"])
 try:
  need(bundle["schema"]=="r47.ai-source.explicit-stage23-and-whole-inverses.v6"and len(bundle["files"])==23
   and bundle["original_resources"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"entire frozen new stage and unchanged SOURCE budget")
  rows={x["name"]:x for x in bundle["files"]};need(len(rows)==23,"twenty-three unique whole stage files")
  stage.mkdir(parents=True,exist_ok=True);materialized=[]
  for name,item in rows.items():
   path=stage/name;raw=item["whole_utf8"].encode()
   need(str(path)==item["path"]and pin(raw)==ident(item),"whole expected stage member")
   if path.exists():need(read(path,item)==raw,"only byte-identical immutable stage member may be reused");created=False
   else:put(path,raw);created=True
   if name.endswith(".py"):ast.parse(raw,str(path));compile(raw,str(path),"exec")
   materialized.append(dict(path=str(path),**pin(raw),created_here=created))
  manifest=parse(rows["CONTROL_MANIFEST.json"]["whole_utf8"])
  need(set(manifest["files"])==set(rows)-{"CONTROL_MANIFEST.json"}
   and {p.relative_to(stage).as_posix()for p in stage.rglob("*")if p.is_file()}==set(rows),"actual complete stage closure")
  for name,p in manifest["files"].items():need(p==ident(rows[name]),"all exact manifest identities")
  source_inverse=parse(prior["original_source_inverse"]["whole_utf8"])
  runner_inverse=parse(prior["original_runner_inverse"]["whole_utf8"])
  old_source,prior_source,source_steps=complete_inverse(source_inverse,15)
  old_runner,prior_runner,runner_steps=complete_inverse(runner_inverse,12)
  source_increment=parse(bundle["source_increment_inverse"]["whole_utf8"])
  runner_increment=parse(bundle["runner_increment_inverse"]["whole_utf8"])
  increment_old_source,new_source,increment_source_steps=complete_inverse(source_increment,15)
  increment_old_runner,new_runner,increment_runner_steps=complete_inverse(runner_increment,40)
  need(increment_old_source==prior_source and increment_old_runner==prior_runner,
   "new entire inverses begin with the actual previous whole source and runner")
  need(new_source==rows["SOURCE_CURRENT.py"]["whole_utf8"].encode()and new_runner==rows["RUN_SOURCE_CURRENT.py"]["whole_utf8"].encode(),"all new code equals exact whole inverse endpoints")
  before_defs,after_defs=definitions(old_source),definitions(new_source)
  need(all(name=="main"or after_defs.get(name)==value for name,value in before_defs.items()),"all original SOURCE helpers/classes are byte identical")
  need(pin(after_defs["read"])==bundle["original_source_reader620"],"entire original620 reader retained")
  rb,ra=definitions(old_runner),definitions(new_runner)
  need(all(name in("main","bind_inputs","verify_current_construction")or ra.get(name)==value for name,value in rb.items()),"all other original complete outer population verifiers byte identical")
  page_inverse_regression,page_inverse_regression_inputs=verify_actual_page_inverse_regression(q,rb,ra)
  hardening=parse(prior["io_complete_restoration_hardening_inverse"]["whole_utf8"])
  _,prior_helper,hard_steps=complete_inverse(hardening,2)
  helper_increment=parse(bundle["io_increment_inverse"]["whole_utf8"])
  increment_old_helper,hard_after,increment_helper_steps=complete_inverse(helper_increment,26)
  need(increment_old_helper==prior_helper and hard_after==rows["AI_SOURCE_IO.py"]["whole_utf8"].encode(),"complete strict restoration controls and whole model migration interface")
  previous_rows={v["name"]:v for v in previous["files"]}
  for name,item in previous_rows.items():need(read(item["path"],item)==item["whole_utf8"].encode(),"all fifteen previous stage files remain byte-identical")
  for name,new,number in(("source_increment_inverse",source_increment,5),("runner_increment_inverse",runner_increment,6),("io_increment_inverse",helper_increment,5)):
   prior_increment=parse(previous[name]["whole_utf8"]);complete_inverse(prior_increment,number)
   need(new["before"]==prior_increment["before"]and new["edits"][:number]==prior_increment["edits"],"all previous complete increments retained as exact prefix")
  stage_inverse=parse(bundle["original_stage_inverse"]["whole_utf8"])
  need(len(stage_inverse["changes"])==4,"whole CI/CLI/manifest/settings relation")
  old_stage={}
  for entry in stage_inverse["changes"]:
   a,z=entry["before"]["whole_utf8"].encode(),entry["after"]["whole_utf8"].encode()
   need(pin(a)==ident(entry["before"])and pin(z)==ident(entry["after"])
    and z==rows[entry["name"]]["whole_utf8"].encode(),"complete old/new stage document identity")
   need(a==previous_rows[entry["name"]]["whole_utf8"].encode(),"whole old metadata equals immediate actual stage15")
   old_stage[entry["name"]]=parse(a)
  ci=parse(rows["CURRENT_INPUTS.json"]["whole_utf8"]);old_ci=old_stage["CURRENT_INPUTS.json"]
  expected_ci=copy.deepcopy(old_ci)
  for name in("source","support","core_assets","query_inputs","query_asset_manifest"):expected_ci[name]=ci[name]
  for name in("core","core_task","query","query_task"):expected_ci["modules"][name]=ci["modules"][name]
  need(expected_ci==ci and ci["source"]==dict(path=str(stage/"SOURCE_CURRENT.py"),**pin(new_source)),
   "only complete explicit current execution controls change; canonical endpoint and shared static inputs retained")
  cli=parse(rows["RUN_SOURCE_INPUTS.json"]["whole_utf8"]);old_cli=old_stage["RUN_SOURCE_INPUTS.json"]
  need({k:v for k,v in cli["stage"].items()if k not in("command","unit","name")}=={k:v for k,v in old_cli["stage"].items()if k not in("command","unit","name")},
   "all original stage resource/script fields retained")
  need(old_cli["stage"]["name"]=="page-cursor-current47-source-v1"and cli["stage"]["name"]=="page-cursor-current47-source-v5",
   "only explicit fresh stage name changes with its original fixed-suffix unit")
  need(old_cli["stage"]["unit"]==stage_inverse["old_unit"]and cli["stage"]["unit"]==stage_inverse["new_unit"],"exact old/new declared unit")
  def rebase(value):
   if type(value)is str:
    return value.replace(stage_inverse["before_stage"],stage_inverse["after_stage"]).replace("/ai-source-proposal-v2","/ai-source-proposal-v5")
   return value
  need([rebase(v)for v in old_cli["stage"]["command"]]==cli["stage"]["command"],"only three declared current stage and one output command locators change")
  unit_inverse=parse(bundle["unit_inverse"]["whole_utf8"]);unit_steps={}
  unit_names={"assets":"CURRENT_ASSETS.json","core":"FULL_SEMANTIC_CORE_CURRENT.py","task":"CORE_GROUP_TASK_CURRENT.py","query":"PAGE_CURSOR_QUERY_INTEGRATION.py","queryTask":"PAGE_CURSOR_QUERY_GROUP_TASK.py","packet":"PAGE_CURSOR_QUERY_INPUTS.json","support":"CURRENT_SOURCE_SUPPORT.py"}
  counts={"assets":3,"core":6,"task":6,"query":3,"queryTask":3,"packet":9,"support":11}
  need(set(unit_inverse["relations"])==set(unit_names)and unit_inverse["old_unit"]==old_cli["stage"]["unit"]and unit_inverse["new_unit"]==cli["stage"]["unit"],"all seven unit declarations plus complete runner relation")
  for role,name in unit_names.items():
   relation=copy.deepcopy(unit_inverse["relations"][role]);relation["edits"]=[dict(before=e["before_utf8"],after=e["after_utf8"],label=e["label"])for e in relation["edits"]]
   a,z,steps=complete_inverse(relation,counts[role]);need(z==rows[name]["whole_utf8"].encode(),"whole new unit control endpoint")
   unit_steps[role]=steps
  need(unit_inverse["runner_complete_inverse"]==bundle["inverse_documents"]["runner_increment_inverse"],"whole eighth unit control linked exactly")
  previous_chain=verify_previous_stage23_chain(immediate,rows,bundle)
  previous_chain_inputs=previous_chain.pop("reread_inputs");previous_chain_members=previous_chain.pop("previous_member_rows")
  S=module("_actual_source_definitions_only",new_source,stage/"SOURCE_CURRENT.py")
  IO=S.bind_ai_io(S.read,stage,stage/"IO_BINDINGS.json")
  metadata_guard,metadata_guard_inputs=original_runner_IO_request_controls(q,rows,IO,cli,stage)
  unit_before_rows={"assets":old_ci["core_assets"],"core":old_ci["modules"]["core"],"task":old_ci["modules"]["core_task"],"query":old_ci["modules"]["query"],"queryTask":old_ci["modules"]["query_task"],"packet":old_ci["query_inputs"],"support":old_ci["support"]}
  for role,row in unit_before_rows.items():need(IO.read(row["path"],row)==unit_inverse["relations"][role]["before"]["whole_utf8"].encode(),"actual complete old unit control bytes")
  model_spec,model_raw,model_modules,model_original_binding,model_original_postcheck=IO._model_record_controls()
  original_model_definitions=definitions(model_original_postcheck);current_model_definitions=definitions(model_raw["postcheck"])
  need(len(original_model_definitions)==7 and all(current_model_definitions.get(k)==v for k,v in original_model_definitions.items()),
   "all seven complete original model-postcheck helper functions unchanged")
  model_relation=model_modules["relation"].Relocation(model_spec["configuration"])
  model_relation.verify_program(model_raw["postcheck"],model_original_postcheck)
  need(model_original_binding==IO.read(ci["legacy_controls"]+"/MODEL_BINDING_CHECK.py",pin(model_original_binding)),
   "complete original model binding program remains distinct from migrated actual controller")
  need(not any(p.exists()for p in IO.output_roots),"preflight never creates any actual SOURCE or outer result")
  initial=IO.final_readback();initial_row=put(out/"COMPLETE_INITIAL_IO_READBACK.json",initial)
  positives=[];negatives=[]
  def reject(name,call,contains):
   try:call()
   except Exception as error:
    need(contains in str(error),"expected precise rejection for "+name+": "+str(error))
    negatives.append(dict(name=name,type=type(error).__name__,message=str(error),rejected=True))
   else:raise AssertionError("negative control accepted: "+name)
  sample=min((v["logical"]for v in IO.files.values()),key=lambda x:(x["bytes"],x["path"]))
  expected=dict(sample,path="/independent/original/authority/path")
  original_strict=IO.strict;captured=[]
  def tracing(path,argument=None):
   captured.append((path,argument));return original_strict(path,argument)
  try:
   IO.strict=tracing;value=IO.read(sample["path"],expected)
  finally:IO.strict=original_strict
  need(pin(value)==ident(sample)and len(captured)==1
   and captured[0][0]==IO.files[sample["path"]]["actual"]["path"]and captured[0][1]is expected,
   "entire original authority argument unchanged while only physical call path is selected")
  positives.append(dict(name="different_expected_authority_path_preserved",expected=expected,actual_path=captured[0][0],result=pin(value)))
  need(IO.read(IO.files[sample["path"]]["actual"]["path"],sample)==value,"declared actual alias returns the same complete bytes")
  positives.append(dict(name="explicit_actual_alias_same_complete_bytes",result=pin(value)))
  reject("unknown_input",lambda:IO.read("/unbound/source/input",sample),"unknown input path")
  reject("relative_input",lambda:IO.read("relative/input"),"normalized absolute path")
  reject("parent_traversal",lambda:IO.read("/not/../bound/input"),"normalized absolute path")
  reject("wrong_expected_size",lambda:IO.read(sample["path"],dict(sample,bytes=sample["bytes"]+1)),"expected bytes match alias")
  reject("wrong_expected_sha",lambda:IO.read(sample["path"],dict(sample,sha256="0"*64)),"expected bytes match alias")
  def mutated(mutator):
   aliases=copy.deepcopy(IO.aliases);dirs=copy.deepcopy(IO.directory_document);settings=copy.deepcopy(IO.settings)
   mutator(aliases,dirs)
   araw=enc(aliases);settings["read_aliases"]=dict(settings["read_aliases"],**pin(araw));dirs["complete_file_aliases"]=settings["read_aliases"]
   draw=enc(dirs);settings["directory_aliases"]=dict(settings["directory_aliases"],**pin(draw))
   return type(IO)(original_strict,settings,IO.settings_row,araw,draw,IO.stage_manifest,IO.stage_manifest_row)
  reject("false_complete_alias",lambda:mutated(lambda a,d:a["aliases"][0].update(complete_bytes_equal=False)),"entire explicit byte-equal alias")
  reject("alias_pin_mismatch",lambda:mutated(lambda a,d:a["aliases"][0]["actual"].update(sha256="0"*64)),"original full logical identity")
  reject("non_hierarchical_actual",lambda:mutated(lambda a,d:a["aliases"][0]["actual"].update(path="/incorrect/actual/location")),"explicit actual hierarchy")
  reject("duplicate_alias",lambda:mutated(lambda a,d:a["aliases"].append(copy.deepcopy(a["aliases"][0]))),"one bijective physical alias")
  reject("missing_alias",lambda:mutated(lambda a,d:a["aliases"].pop()),"entire fixed input population")
  reject("boolean_length",lambda:mutated(lambda a,d:a["aliases"][0]["logical"].update(bytes=True)),"complete byte identity")
  reject("changed_directory_map",lambda:mutated(lambda a,d:d["directories"][0].update(actual="/incorrect/directory")),"one actual directory")
  reject("shortened_closed_scope",lambda:mutated(lambda a,d:d["closed_scopes"][0]["expected_relative_files"].pop()),"whole fixed real member set")
  probes=out/"ordinary-fixtures";probes.mkdir();second=out/"second-fixtures";second.mkdir()
  test=copy.copy(IO);test.output_roots=(probes,second);raw=b"unchanged complete controlled IO bytes\n";good=put(probes/"good.bin",raw)
  need(test.read(good["path"],good)==raw,"ordinary full strict fixture")
  positives.append(dict(name="actual_original_reader_fixture",row=good))
  symbol=probes/"symbol.bin";symbol.symlink_to(probes/"good.bin")
  reject("symbolic_file",lambda:test.read(symbol,good),"absolute ordinary file")
  directory_symbol=probes/"symbol-dir";directory_symbol.symlink_to(second,target_is_directory=True)
  reject("symbolic_parent",lambda:test.read(directory_symbol/"missing"),"absolute ordinary file")
  hard_source=put(probes/"hard-source.bin",raw);hard=probes/"hard-link.bin";os.link(hard_source["path"],hard)
  reject("hard_link",lambda:test.read(hard,hard_source),"regular single-link input")
  changing=put(second/"changing.bin",b"first immutable snapshot")
  need(test.read(changing["path"],changing)==b"first immutable snapshot","first controlled stable read")
  with Path(changing["path"]).open("wb")as f:f.write(b"changed actual snapshot");f.flush();os.fsync(f.fileno())
  reject("changed_file_after_first_read",lambda:test.read(changing["path"],changing),"complete byte identity")
  real_dir=second/"real-dir";real_dir.mkdir();put(real_dir/"expected",b"a");put(real_dir/"extra",b"b")
  dir_test=copy.copy(test);dir_test.directories={"/fixture/closed":real_dir}
  dir_test.directory_document={"closed_scopes":[dict(name="fixture",logical="/fixture/closed",actual=str(real_dir),expected_count=1,expected_relative_files=["expected"])]}
  reject("real_directory_extra",dir_test.scan_directories,"actual complete directory membership")
  stage_test=copy.copy(test);stage_test.stage_root=real_dir;stage_test.stage_files={str(real_dir/"expected"):dict(path=str(real_dir/"expected"),**pin(b"a"))}
  reject("real_stage_extra",stage_test.stage_readback,"entire new stage closure")
  query_row=IO.settings["original_query"];ssa_row=IO.settings["original_ssa"]
  query_raw=IO.read(query_row["path"],query_row);ssa_raw=IO.read(ssa_row["path"],ssa_row)
  Q=module("_original_query_definitions_only",query_raw,query_row["path"]);original_path,original_loader=Q.Path,Q.module
  def restored(scope):
   need(Q.Path is original_path and Q.module is original_loader,"original Query global bindings restored")
   if scope.model is not None:
    need((scope.model.Path,scope.model.read_exact,scope.model.main)==scope.saved_model,"original SSA global bindings restored")
   need(scope.request is None and scope.exit_code is None,"no model main was invoked by these controls")
  with test.query_scope(Q,query_raw,query_row)as scope:
   M=Q.module("_page_cursor_same_source_complete_ssa",ssa_raw,ssa_row["path"])
   need(M.read_exact(good["path"],good)==raw,"actual original SSA reader and original620 strict reader both return complete fixture")
  restored(scope);need(len(scope.calls)==1 and scope.calls[0]["whole_results_equal"]is True,"one original SSA fixture read")
  positives.append(dict(name="original_ssa_reader_called_without_model_main",read=scope.calls[0]))
  sentinel=RuntimeError("controlled context failure")
  try:
   with test.query_scope(Q,query_raw,query_row)as scope:raise sentinel
  except RuntimeError as error:need(error is sentinel,"original exception identity retained")
  restored(scope);positives.append(dict(name="controlled_exception_restores_original_globals",error=str(sentinel)))
  def bad_source():
   with test.query_scope(Q,query_raw,query_row)as scope:
    try:Q.module("_page_cursor_same_source_complete_ssa",ssa_raw+b"\n",ssa_row["path"])
    finally:need(scope.model is None,"changed SSA source never loaded as actual bound model")
  reject("changed_ssa_bytes_before_load",bad_source,"exact one unchanged whole SSA source")
  need(Q.Path is original_path and Q.module is original_loader,"wrong-source error restores Query")
  def bad_role():
   with test.query_scope(Q,query_raw,query_row):Q.module("different_role",ssa_raw,ssa_row["path"])
  reject("wrong_ssa_role_before_load",bad_role,"exact one unchanged whole SSA source")
  def twice():
   with test.query_scope(Q,query_raw,query_row)as scope:
    Q.module("_page_cursor_same_source_complete_ssa",ssa_raw,ssa_row["path"])
    Q.module("_page_cursor_same_source_complete_ssa",ssa_raw,ssa_row["path"])
  reject("second_ssa_module",twice,"exact one unchanged whole SSA source")
  need(Q.Path is original_path and Q.module is original_loader,"duplicate-module error restores Query")
  def deleted_query():
   with test.query_scope(Q,query_raw,query_row):del Q.module
  reject("deleted_query_binding_with_restore",deleted_query,"all explicit Query and SSA IO bindings")
  need(Q.Path is original_path and Q.module is original_loader,"deleted Query attribute actually restored")
  held=[]
  def deleted_ssa():
   with test.query_scope(Q,query_raw,query_row)as scope:
    M=Q.module("_page_cursor_same_source_complete_ssa",ssa_raw,ssa_row["path"]);held.append(scope);del M.read_exact
  reject("deleted_ssa_binding_with_restore",deleted_ssa,"all explicit Query and SSA IO bindings")
  restored(held[-1])
  names=["unknown_input","relative_input","parent_traversal","wrong_expected_size","wrong_expected_sha",
   "false_complete_alias","alias_pin_mismatch","non_hierarchical_actual","duplicate_alias","missing_alias","boolean_length",
   "changed_directory_map","shortened_closed_scope","symbolic_file","symbolic_parent","hard_link","changed_file_after_first_read",
   "real_directory_extra","real_stage_extra","changed_ssa_bytes_before_load","wrong_ssa_role_before_load","second_ssa_module",
   "deleted_query_binding_with_restore","deleted_ssa_binding_with_restore"]
  need([x["name"]for x in negatives]==names and len(negatives)==24 and len(positives)==5,"all complete actual IO controls")

  targeted_positives=[];targeted_negatives=[]
  def targeted_reject(name,call,contains):
   try:call()
   except Exception as error:
    need(contains in str(error),"precise targeted rejection "+name+": "+str(error))
    targeted_negatives.append(dict(name=name,type=type(error).__name__,message=str(error),rejected=True))
   else:raise AssertionError("targeted negative control accepted: "+name)
  helper_globals=IO.seven_directory_plan.__globals__
  seven_dir=helper_globals["SEVEN_DIRECTORY"];seven_files=helper_globals["SEVEN_FILES"]
  groups_row=helper_globals["QUERY_GROUPS_ROW"];groups_callable=helper_globals["QUERY_GROUPS_CALLABLE"]
  plan=IO.seven_directory_plan(seven_dir)
  need(plan["complete_scope_files"]==163 and len(plan["files"])==5
   and all(row["actual"]==IO.location(row["logical"]["path"])for row in plan["files"].values()),"all actual five files belong to original real163 directory")
  targeted_positives.append(dict(name="actual_real163_directory_and_all_five_complete_inputs",plan=plan))
  targeted_reject("seven_unknown_logical_directory",lambda:IO.seven_directory_plan("/unknown/seven-controls"),"one exact original seven-control")
  displaced=copy.copy(IO);displaced.directories=dict(IO.directories);displaced.directories[seven_dir]=second
  targeted_reject("seven_changed_actual_directory",lambda:displaced.seven_directory_plan(seven_dir),"entire original query163")
  malformed=copy.copy(IO);malformed.files=copy.deepcopy(IO.files)
  malformed.files[seven_files["GETW7_SPEC.json"]["path"]]["logical"]["sha256"]="0"*64
  targeted_reject("seven_changed_known_file_pin",lambda:malformed.seven_directory_plan(seven_dir),"exact original seven file alias")
  groups_raw=IO.read(groups_row["path"],groups_row)
  def load_groups(raw=groups_raw,role="_page_cursor_original_query_groups"):
   with test.query_scope(Q,query_raw,query_row)as scope:
    value=Q.module(role,raw,groups_row["path"])
   return scope,value
  targeted_reject("changed_original19167_source",lambda:load_groups(groups_raw+b"\n"),"one complete original19167")
  targeted_reject("wrong_original19167_module_role",lambda:load_groups(role="_incorrect_original_query_role"),"one complete original19167")
  def repeated_groups():
   with test.query_scope(Q,query_raw,query_row)as scope:
    Q.module("_page_cursor_original_query_groups",groups_raw,groups_row["path"])
    Q.module("_page_cursor_original_query_groups",groups_raw,groups_row["path"])
  targeted_reject("second_original19167_definition_load",repeated_groups,"one complete original19167")
  need(Q.Path is original_path and Q.module is original_loader,"whole Query globals restored after original19167 errors")
  group_holders=[]
  def erased_groups():
   with test.query_scope(Q,query_raw,query_row)as scope:
    group_holders.append(scope);value=Q.module("_page_cursor_original_query_groups",groups_raw,groups_row["path"])
    del value.replay_query_groups
  targeted_reject("deleted_original_group_binding_restored",erased_groups,"all explicit Query and SSA IO bindings")
  need(group_holders[-1].groups_module.replay_query_groups is group_holders[-1].saved_groups,"whole original3935 function restored after deletion")
  fixed_scope=next(x for x in IO.directory_document["closed_scopes"]if x["name"]=="query_core163")
  complete_fixed={name:IO.read(Path(seven_dir)/name)for name in fixed_scope["expected_relative_files"]}
  need(len(complete_fixed)==163,"all original163 actual complete control bytes")
  original_G=module("_preflight_whole_original_G",complete_fixed["GETW32_INTEGRATION.py"],str(Path(plan["actual_directory"])/"GETW32_INTEGRATION.py"))
  controlled=RuntimeError("stop in controlled Q.prepare before any HIA/model operation")
  C_fixture=object();U_fixture=object();M_fixture=object();C32_fixture=object()
  def prepare_trap(*args):
   need(args[:4]==(U_fixture,M_fixture,original_G,C32_fixture)and args[4]is complete_fixed,"original callable entered with unchanged fixture identities")
   raise controlled
  mods={"Q":types.SimpleNamespace(prepare=prepare_trap)}
  for name in("QT","Original","Loop","LT","DT","Physical"):mods[name]=object()
  context_fixture=dict(U=U_fixture,M=M_fixture,G=original_G,getw=C32_fixture);joint_fixture=dict(mods=mods)
  arguments=(C_fixture,context_fixture,joint_fixture,complete_fixed,Path(seven_dir),probes/"query-models"/"original",test.read,put,object(),object())
  saved_profile=sys.getprofile();calls=[];seven_calls=[]
  with test.query_scope(Q,query_raw,query_row)as controlled_scope:
   G=Q.module("_page_cursor_original_query_groups",groups_raw,groups_row["path"]);original_group=controlled_scope.saved_groups
   def trace_call(frame,event,arg):
    if event=="call"and frame.f_code is original_group.__code__:
     values=frame.f_locals
     for name,value in zip(("C","context","J","fixed","here","out","read","put","packed","mark"),arguments):
      if name=="here":need(str(values[name])==plan["actual_directory"],"only actual existing directory differs")
      else:need(values[name]is value,"all other full original callable arguments identical")
     calls.append(dict(actual_here=str(values["here"]),all_other_arguments_identical=True))
    if event=="call"and frame.f_code is original_G.replay7.__code__:seven_calls.append(True)
   try:
    sys.setprofile(trace_call)
    try:G.replay_query_groups(*arguments)
    except RuntimeError as error:need(error is controlled,"exact pre-model sentinel preserved")
    else:raise AssertionError("original function did not reach controlled prepare")
   finally:sys.setprofile(saved_profile)
   need(len(calls)==1 and seven_calls==[]and controlled_scope.groups_invocation["original_function_returned"]is False,"one actual original3935 entry and no seven model call")
   targeted_reject("repeated_original_group_invocation",lambda:G.replay_query_groups(*arguments),"one explicitly mapped original query invocation")
  need(sys.getprofile()is saved_profile and G.replay_query_groups is original_group
   and Q.Path is original_path and Q.module is original_loader,"all original bindings and profiling restored after original controlled failure")
  targeted_positives.append(dict(name="whole_original3935_invoked_once_with_only_here_mapped",calls=calls,seven_model_calls=0,
   original_exception_identity_preserved=True,all_original_bindings_restored=True,controlled_pre_model_fixture=True))
  targeted_reject("unfinished_original_model_report_rejected",controlled_scope.report,"whole original SSA main completed")
  def wrong_fixed(values):
   with test.query_scope(Q,query_raw,query_row)as scope:
    G=Q.module("_page_cursor_original_query_groups",groups_raw,groups_row["path"])
    args=list(arguments);args[3]=values;G.replay_query_groups(*args)
  shortened=dict(complete_fixed);shortened.pop(next(iter(shortened)))
  targeted_reject("missing_original163_fixed_member",lambda:wrong_fixed(shortened),"entire unchanged original query fixed population")
  altered=dict(complete_fixed);altered["GETW7_SPEC.json"]+=b"\n"
  targeted_reject("changed_original_five_fixed_bytes",lambda:wrong_fixed(altered),"original seven fixed bytes unchanged")

  original_seven_request=IO.read(seven_files["GETW7_INPUTS.original.json"]["path"],seven_files["GETW7_INPUTS.original.json"])
  seven_fixture_counter=0
  def seven_request_fixture(qchange=None,ichange=None,vchange=None,mchange=None,cchange=None):
   nonlocal seven_fixture_counter
   seven_fixture_counter+=1
   root=probes/("seven-declaration-fixture-%03d"%seven_fixture_counter);root.mkdir()
   adapter=copy.copy(IO);adapter.output_roots=(root,second);target=root/"query-models"/"original"
   model_root=target/"seven-body-model";basis=target/"seven-model-donor"
   value=parse(original_seven_request);value["root"]=str(model_root);value["basis"]=str(basis)
   value["index"]=dict(plan["files"]["GETW32_EF9B_INDEX.original.json"]["actual"])
   value["spec"]=dict(plan["files"]["GETW7_SPEC.json"]["actual"])
   value["owner_inverse"]["transport"]=dict(plan["files"]["GETW7_COMPLETE_OWNER_INVERSE.json.zlib.b64"]["actual"])
   if qchange:qchange(value)
   request_raw=enc(value)
   inverse=dict(before=pin(original_seven_request),after=pin(request_raw),whole_before_utf8=original_seven_request.decode(),
    whole_after_utf8=request_raw.decode(),changed_locator_fields=["root","basis","index/path","spec/path","owner_inverse/transport/path"],all_semantic_values_unchanged=True)
   if ichange:ichange(inverse)
   invocation=dict(module=groups_row,callable=groups_callable,directory=copy.deepcopy(plan),output=str(target),
    original_call_count=1,all_other_arguments_preserved_by_identity=True,original_function_returned=True)
   if vchange:vchange(invocation)
   put(target/"SEVEN_MODEL_INPUTS.json",request_raw);put(target/"SEVEN_MODEL_REQUEST_INVERSE.json",inverse)
   model=complete_fixed["GETW7_MODEL_REPLAY.py"]
   put(model_root/"MODEL.py",mchange(model)if mchange else model)
   put(model_root/"INPUTS.json",cchange(request_raw)if cchange else request_raw)
   return adapter,invocation
  fixture_adapter,fixture_invocation=seven_request_fixture()
  fixture_binding=fixture_adapter.seven_directory_binding(fixture_invocation)
  targeted_positives.append(dict(name="complete_five_locator_metadata_fixture",binding=fixture_binding,
   controlled_metadata_fixture=True,original_G_replay7_executed=False,original_model_executed=False,full_SOURCE_admission=None))
  def bad_seven(**changes):
   adapter,invocation=seven_request_fixture(**changes);return adapter.seven_directory_binding(invocation)
  targeted_reject("seven_extra_request_semantic_field",lambda:bad_seven(qchange=lambda v:v.update(unexpected_semantic_field=True)),"except original five permitted locators")
  targeted_reject("seven_wrong_request_file_locator",lambda:bad_seven(qchange=lambda v:v["spec"].update(path="/unbound/spec.json")),"except original five permitted locators")
  targeted_reject("seven_missing_original_inverse_field",lambda:bad_seven(ichange=lambda v:v["changed_locator_fields"].pop()),"whole original five-locator request inverse")
  targeted_reject("seven_changed_whole_inverse_text",lambda:bad_seven(ichange=lambda v:v.update(whole_before_utf8=v["whole_before_utf8"]+"\n")),"whole original five-locator request inverse")
  targeted_reject("seven_boolean_invocation_count",lambda:bad_seven(vchange=lambda v:v.update(original_call_count=True)),"one entire unchanged original four-group callable")
  targeted_reject("seven_extra_invocation_field",lambda:bad_seven(vchange=lambda v:v.update(unrecognized=True)),"complete original query caller-directory invocation")
  targeted_reject("seven_changed_complete_model_source",lambda:bad_seven(mchange=lambda raw:raw+b"\n"),"complete byte identity")
  targeted_reject("seven_changed_complete_model_input",lambda:bad_seven(cchange=lambda raw:raw+b"\n"),"whole unchanged actually declared seven model and input")
  import contextlib,io
  legacy_archive=ci["legacy_controls"]+"/model_records";archive=IO.directory(legacy_archive)
  lock=parse(IO.read(archive/"LOCK.json"));archive_manifest=parse(IO.read(archive/"MANIFEST.json",lock["manifest"]))
  expected_archive=set(archive_manifest["files"])|{"LOCK.json","MANIFEST.json"}
  need(len(expected_archive)==70 and {p.relative_to(archive).as_posix()for p in archive.rglob("*")if p.is_file()}==expected_archive,"whole original70 actual archive")
  archive_values={name:IO.read(archive/name,row)for name,row in archive_manifest["files"].items()}
  verifier=archive_values["VERIFY.py"];V=module("_preflight_original_archive_metadata_only",verifier,archive/"VERIFY.py")
  binding_raw=model_raw["binding"]
  a=b" archive_capture=io.StringIO()\n";z=b"\n\n ir=read("
  need(binding_raw.count(a)==1 and binding_raw.count(z)==1,"one exact complete stdout capture and verification span")
  begin=binding_raw.index(a);end=binding_raw.index(z,begin)
  capture_span=binding_raw[begin:end]+b"\n"
  capture_code=b"".join(line[1:]if line.startswith(b" ")else line for line in capture_span.splitlines(keepends=True))
  capture_out=probes/"archive-capture";capture_out.mkdir()
  capture_namespace=dict(io=io,contextlib=contextlib,json=json,V=V,need=need,pin=pin,parse=parse,put=put,
   out=capture_out,archive=archive,expected=expected_archive,raw=archive_values,verifier=verifier)
  escaped=io.StringIO();archive_calls=[];prior_profiler=sys.getprofile()
  def archive_trace(frame,event,arg):
   if event=="call"and frame.f_code is V.main.__code__:archive_calls.append(True)
  try:
   sys.setprofile(archive_trace)
   with contextlib.redirect_stdout(escaped):exec(compile(capture_code,"<complete frozen stdout capture span>","exec"),capture_namespace)
  finally:sys.setprofile(prior_profiler)
  need(escaped.getvalue()==""and len(archive_calls)==1,"exactly one original metadata verifier; no unframed output escaped")
  actual_archive_stdout=capture_namespace["archive_stdout_raw"];archive_value=capture_namespace["archive_verification"]
  archive_adapter=copy.copy(IO);archive_adapter.output_roots=(capture_out,second)
  checked_archive=archive_adapter.verify_original_archive_stdout(archive_value)
  need(checked_archive==archive_value and read(capture_out/"ORIGINAL_RECORD_ARCHIVE_VERIFIER.stdout.log")==actual_archive_stdout,
   "actual original metadata stdout preserved and independently verified")
  targeted_positives.append(dict(name="actual_original7567_metadata_stdout_capture",verification=checked_archive,
   complete_capture_span=pin(capture_span),original_metadata_main_calls=1,model_main_calls=0,all_actual_stdout_bytes_preserved=True,no_stdout_escaped=True))
  stdout_fixture_counter=0
  def stdout_fixture(raw,change=None):
   nonlocal stdout_fixture_counter
   stdout_fixture_counter+=1
   root=probes/("stdout-fixture-%03d"%stdout_fixture_counter);root.mkdir()
   value=parse(enc(archive_value));value["stdout"]=put(root/"ORIGINAL_RECORD_ARCHIVE_VERIFIER.stdout.log",raw)
   if change:change(value)
   adapter=copy.copy(IO);adapter.output_roots=(root,second)
   return adapter.verify_original_archive_stdout(value)
  targeted_reject("archive_stdout_added_line",lambda:stdout_fixture(actual_archive_stdout+b"{}\n"),"complete exact original archive stdout")
  targeted_reject("archive_stdout_missing_newline",lambda:stdout_fixture(actual_archive_stdout[:-1]),"complete exact original archive stdout")
  targeted_reject("archive_stdout_changed_original_count",lambda:stdout_fixture(actual_archive_stdout.replace(b'"files": 70',b'"files": 71')),"complete exact original archive stdout")
  targeted_reject("archive_stdout_boolean_call_count",lambda:stdout_fixture(actual_archive_stdout,lambda v:v.update(original_call_count=True)),"all exact archive stdout fields")
  targeted_reject("archive_stdout_extra_result_field",lambda:stdout_fixture(actual_archive_stdout,lambda v:v.update(extra_untrusted_field=True)),"all exact archive stdout fields")
  targeted_reject("archive_stdout_changed_verifier_pin",lambda:stdout_fixture(actual_archive_stdout,lambda v:v["verifier"].update(sha256="0"*64)),"all exact archive stdout fields")
  targeted_reject("archive_stdout_wrong_declared_exit",lambda:stdout_fixture(actual_archive_stdout,lambda v:v.update(original_exit_code=1)),"all exact archive stdout fields")
  targeted_reject("archive_stdout_bool_replaces_summary_integer",lambda:stdout_fixture(actual_archive_stdout,lambda v:v["complete_summary"].update(files=True)),"all exact archive stdout fields")

  def assigned(raw,name):
   found=[n.value for n in ast.parse(raw).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets)]
   need(len(found)==1,"one exact named unit constant")
   return ast.literal_eval(found[0])
  query_constant=[n.value for n in ast.parse(query_raw).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="K"for t in n.targets)]
  need(len(query_constant)==1 and isinstance(query_constant[0],ast.Call)and len(query_constant[0].args)==1,"whole frozen Query constant declaration")
  query_k=parse(ast.literal_eval(query_constant[0].args[0]).encode())
  unit_values={
   "core":assigned(rows["FULL_SEMANTIC_CORE_CURRENT.py"]["whole_utf8"],"CURRENT_UNIT"),
   "core_task":assigned(rows["CORE_GROUP_TASK_CURRENT.py"]["whole_utf8"],"UNIT"),
   "support":assigned(rows["CURRENT_SOURCE_SUPPORT.py"]["whole_utf8"],"UNIT"),
   "runner":assigned(new_runner,"UNIT"),
   "core_assets":parse(rows["CURRENT_ASSETS.json"]["whole_utf8"])["source_unit"],
   "query":query_k["unit"],
   "query_packet":parse(rows["PAGE_CURSOR_QUERY_INPUTS.json"]["whole_utf8"])["required_SOURCE_unit"]}
  need(len(unit_values)==7 and set(unit_values.values())=={stage_inverse["new_unit"]}
   and rows["PAGE_CURSOR_QUERY_GROUP_TASK.py"]["whole_utf8"].count(stage_inverse["new_unit"])==1
   and stage_inverse["old_unit"]not in rows["PAGE_CURSOR_QUERY_GROUP_TASK.py"]["whole_utf8"],"all eight complete controls bind exactly the new unit")
  unit_values["query_task"]=stage_inverse["new_unit"]
  targeted_positives.append(dict(name="all_eight_new_unit_controls_bound",units=unit_values,all_full_code_inverses_verified=True))
  old_query_row=old_ci["modules"]["query"];old_query_raw=IO.read(old_query_row["path"],old_query_row)
  old_Q=module("_preflight_prior_unit_Query",old_query_raw,old_query_row["path"])
  targeted_reject("old_unit_query_control_rejected",lambda:test.query_scope(old_Q,old_query_raw,old_query_row),"actual original Query module")
  need(len(targeted_positives)==5 and len(targeted_negatives)==28,"all complete targeted directory/stdout/identity controls")
  supervisor_admission=original_supervisor_admission_controls(rows,cli,stage,probes)
  final=IO.final_readback();need(final==initial,"entire1046 inputs,10 real scopes and twenty-three stage members remain unchanged")
  final_row=put(out/"COMPLETE_FINAL_IO_READBACK.json",final)
  proof=put(out/"COMPLETE_CONTROL_PROOF.json",dict(materialized_stage=materialized,
   original_source_definitions={k:pin(v)for k,v in before_defs.items()if k!="main"},
   original_outer_verifiers={k:pin(v)for k,v in rb.items()if k not in("main","bind_inputs")},
   complete_actual_page_inverse_regression=page_inverse_regression,
   complete_original_runner_IO_request_guard=metadata_guard,
   original_source_steps=source_steps,original_runner_steps=runner_steps,strict_restoration_steps=hard_steps,
   incremental_source_steps=increment_source_steps,incremental_runner_steps=increment_runner_steps,incremental_helper_steps=increment_helper_steps,
   complete_original_model_controls=model_spec,original_postcheck7_helpers_and_original_binding_preserved=True,
   positive_controls=positives,negative_controls=negatives,targeted_positive_controls=targeted_positives,targeted_negative_controls=targeted_negatives,
   all_eight_unit_control_inverse_steps=unit_steps,actual_query17_unit_binding=ci["query_asset_manifest"],original_archive_metadata_main_call_count=1,
   previous_stage23_complete_relation=previous_chain,original_supervisor_admission_prefix=supervisor_admission,
   initial_io_readback=initial_row,final_io_readback=final_row,
   entire_original_reader620=bundle["original_source_reader620"],all_inputs_stable=True,
   actual_model_main_call_count=0,SOURCE_executed=False,full_SOURCE_admission=None))
  need(not any(p.exists()for p in IO.output_roots),"actual SOURCE remains unexecuted and both fresh output roots untouched")
  need(read(q["controller"]["path"],q["controller"])==self_raw and read(q["bundle"]["path"],q["bundle"])==bundle_raw
   and read(args.request)==qraw and read(q["prior_stage_bundle"]["path"],q["prior_stage_bundle"])==prior_raw
   and read(q["previous_stage_bundle"]["path"],q["previous_stage_bundle"])==previous_raw
   and read(q["immediate_stage23_bundle"]["path"],q["immediate_stage23_bundle"])==immediate_raw
   and all(read(row["path"],row)==data for row,data in previous_chain_inputs.values())
   and all(read(r["path"],r)==r["whole_utf8"].encode()for r in previous_chain_members)
   and all(read(row["path"],row)==data for row,data in inverse_inputs.values())
   and all(read(row["path"],row)==data for row,data in page_inverse_regression_inputs.values())
   and all(read(row["path"],row)==data for row,data in metadata_guard_inputs.values()),"all complete control inputs unchanged")
  R.update(status="PASS_EXPLICIT_AI_SOURCE_IO_PREFLIGHT_ONLY",complete_control_proof=proof,
   original_source_edits=15,original_runner_edits=12,incremental_source_edits=15,incremental_runner_edits=40,incremental_helper_edits=26,positive_controls=5,negative_controls=24,
   targeted_positive_controls=5,targeted_negative_controls=28,all_eight_unit_controls_verified=True,
   original_archive_metadata_only_main_calls=1,unframed_archive_stdout_escaped=False,
   original_supervisor_admission_positive_controls=1,original_supervisor_admission_negative_controls=15,
   original_supervisor_admission_invocations=16,actual_manager_commands=0,original_supervisor_bytes_and_predicates_unchanged=True,
   all1046_inputs_complete=True,all10_scopes_real_rglob=True,all23_stage_members_complete=True,
   actual_complete_page_inverse_regression_bound=True,only_declared_whole_JSON_comparison_repair=True,
   original_runner_IO_guard_positive_controls=1,original_runner_IO_guard_negative_controls=8,
   original_runner_IO_guard_invocations=9,actual_runner_main_calls=0,complete_CLI_IO_dependency_checked=True,
   only_two64hex_metadata_identity_leaves_repaired=True,
   original_620_reader_unchanged=True,original_models_and_VM_source_bytes_unchanged=True,
   original_566_111_587_roles_retained=True,all_inputs_unchanged=True,
   stage=dict(path=str(stage),manifest=dict(path=str(stage/"CONTROL_MANIFEST.json"),**ident(rows["CONTROL_MANIFEST.json"]))),
   initial_io_readback=initial_row,final_io_readback=final_row)
 except BaseException as error:
  R.update(status="FAIL_EXPLICIT_AI_SOURCE_IO_PREFLIGHT",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
 finally:
  R.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  report=put(out/"REPORT.json",R);print(json.dumps(dict(status=R["status"],report=report),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_EXPLICIT_AI_SOURCE_IO_PREFLIGHT_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
