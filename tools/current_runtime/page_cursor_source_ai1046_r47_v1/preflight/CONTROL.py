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
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated definitions-only control")
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
 signal.alarm(30);os.nice(19)
 ap=argparse.ArgumentParser();ap.add_argument("--request",type=Path,required=True);ap.add_argument("--request-sha256",required=True);args=ap.parse_args()
 qraw=read(args.request);need(pin(qraw)["sha256"]==args.request_sha256,"exact full preflight request");q=parse(qraw)
 need(q["schema"]=="r47.ai-source.explicit-io-preflight-request.v2"and q["ready"]is True
  and q["resource"]==dict(cpu_seconds=15,alarm_seconds=30,memory_bytes=536870912)
  and q["allow_SOURCE_execution"]is False and q["allow_model_execution"]is False
  and q["allow_native_execution"]is False and q["allow_compilation"]is False,"only original small control budget and no execution qualification")
 need(str(args.request)==q["request_path"]and Path(__file__).absolute()==Path(q["controller"]["path"]),"actual fixed preflight controller")
 self_raw=read(q["controller"]["path"],q["controller"]);bundle_raw=read(q["bundle"]["path"],q["bundle"]);bundle=parse(bundle_raw)
 prior_raw=read(q["prior_stage_bundle"]["path"],q["prior_stage_bundle"]);prior=parse(prior_raw)
 need(prior["schema"]=="r47.ai-source.explicit-stage-and-whole-inverses.v2"and len(prior["files"])==9,"entire original actual nine-file stage and inverse evidence")
 stage=Path(bundle["stage"]);out=Path(q["output"]);need(not out.exists(),"new independent preflight result");out.mkdir(parents=True)
 started=time.monotonic();cpu=time.process_time();R=dict(schema="r47.ai-source.explicit-io-preflight-result.v1",status="STARTING",
  SOURCE_executed=False,model_executed=False,HIA_interpreter_executed=False,native_executed=False,compiler_executed=False,
  full_SOURCE_admission=None,resource=q["resource"],original_SOURCE_resource=bundle["original_resources"])
 try:
  need(bundle["schema"]=="r47.ai-source.explicit-stage15-and-whole-inverses.v3"and len(bundle["files"])==15
   and bundle["original_resources"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"entire frozen new stage and unchanged SOURCE budget")
  rows={x["name"]:x for x in bundle["files"]};need(len(rows)==15,"fifteen unique whole stage files")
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
  increment_old_source,new_source,increment_source_steps=complete_inverse(source_increment,5)
  increment_old_runner,new_runner,increment_runner_steps=complete_inverse(runner_increment,6)
  need(increment_old_source==prior_source and increment_old_runner==prior_runner,
   "new entire inverses begin with the actual previous whole source and runner")
  need(new_source==rows["SOURCE_CURRENT.py"]["whole_utf8"].encode()and new_runner==rows["RUN_SOURCE_CURRENT.py"]["whole_utf8"].encode(),"all new code equals exact whole inverse endpoints")
  before_defs,after_defs=definitions(old_source),definitions(new_source)
  need(all(name=="main"or after_defs.get(name)==value for name,value in before_defs.items()),"all original SOURCE helpers/classes are byte identical")
  need(pin(after_defs["read"])==bundle["original_source_reader620"],"entire original620 reader retained")
  rb,ra=definitions(old_runner),definitions(new_runner)
  need(all(name in("main","bind_inputs")or ra.get(name)==value for name,value in rb.items()),"all original complete outer population verifiers byte identical")
  hardening=parse(prior["io_complete_restoration_hardening_inverse"]["whole_utf8"])
  _,prior_helper,hard_steps=complete_inverse(hardening,2)
  helper_increment=parse(bundle["io_increment_inverse"]["whole_utf8"])
  increment_old_helper,hard_after,increment_helper_steps=complete_inverse(helper_increment,5)
  need(increment_old_helper==prior_helper and hard_after==rows["AI_SOURCE_IO.py"]["whole_utf8"].encode(),"complete strict restoration controls and whole model migration interface")
  stage_inverse=parse(bundle["original_stage_inverse"]["whole_utf8"])
  need(len(stage_inverse["changes"])==4,"whole CI/CLI/manifest/settings relation")
  old_stage={}
  for entry in stage_inverse["changes"]:
   a,z=entry["before"]["whole_utf8"].encode(),entry["after"]["whole_utf8"].encode()
   need(pin(a)==ident(entry["before"])and pin(z)==ident(entry["after"])
    and z==rows[entry["name"]]["whole_utf8"].encode(),"complete old/new stage document identity")
   old_stage[entry["name"]]=parse(a)
  ci=parse(rows["CURRENT_INPUTS.json"]["whole_utf8"]);old_ci=old_stage["CURRENT_INPUTS.json"]
  need(dict(old_ci,source=ci["source"])==ci and ci["source"]==dict(path=str(stage/"SOURCE_CURRENT.py"),**pin(new_source)),
   "only current source row changes in original complete input manifest")
  cli=parse(rows["RUN_SOURCE_INPUTS.json"]["whole_utf8"]);old_cli=old_stage["RUN_SOURCE_INPUTS.json"]
  need({k:v for k,v in cli["stage"].items()if k!="command"}=={k:v for k,v in old_cli["stage"].items()if k!="command"},
   "all original stage resource/unit fields retained")
  S=module("_actual_source_definitions_only",new_source,stage/"SOURCE_CURRENT.py")
  IO=S.bind_ai_io(S.read,stage,stage/"IO_BINDINGS.json")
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
  final=IO.final_readback();need(final==initial,"entire1046 inputs,10 real scopes and fifteen stage members remain unchanged")
  final_row=put(out/"COMPLETE_FINAL_IO_READBACK.json",final)
  proof=put(out/"COMPLETE_CONTROL_PROOF.json",dict(materialized_stage=materialized,
   original_source_definitions={k:pin(v)for k,v in before_defs.items()if k!="main"},
   original_outer_verifiers={k:pin(v)for k,v in rb.items()if k not in("main","bind_inputs")},
   original_source_steps=source_steps,original_runner_steps=runner_steps,strict_restoration_steps=hard_steps,
   incremental_source_steps=increment_source_steps,incremental_runner_steps=increment_runner_steps,incremental_helper_steps=increment_helper_steps,
   complete_original_model_controls=model_spec,original_postcheck7_helpers_and_original_binding_preserved=True,
   positive_controls=positives,negative_controls=negatives,initial_io_readback=initial_row,final_io_readback=final_row,
   entire_original_reader620=bundle["original_source_reader620"],all_inputs_stable=True,
   actual_model_main_call_count=0,SOURCE_executed=False,full_SOURCE_admission=None))
  need(not any(p.exists()for p in IO.output_roots),"actual SOURCE remains unexecuted and both fresh output roots untouched")
  need(read(q["controller"]["path"],q["controller"])==self_raw and read(q["bundle"]["path"],q["bundle"])==bundle_raw
   and read(args.request)==qraw and read(q["prior_stage_bundle"]["path"],q["prior_stage_bundle"])==prior_raw,"all complete control inputs unchanged")
  R.update(status="PASS_EXPLICIT_AI_SOURCE_IO_PREFLIGHT_ONLY",complete_control_proof=proof,
   original_source_edits=15,original_runner_edits=12,incremental_source_edits=5,incremental_runner_edits=6,incremental_helper_edits=5,positive_controls=5,negative_controls=24,
   all1046_inputs_complete=True,all10_scopes_real_rglob=True,all15_stage_members_complete=True,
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
