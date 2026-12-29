"""Actual complete300 metadata-reader controls only; never execute a model."""
import ast,copy,hashlib,json,os,resource,signal,stat,sys,time,traceback,types
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(r):
 p=Path(r["path"]);need(p.is_absolute()and not any(v.is_symlink()for v in(p,*p.parents)),"ordinary full control")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single actual control")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);last=p.stat()
  need(all(getattr(a,k)==getattr(z,k)==getattr(last,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete control")
 finally:os.close(fd)
 need(pin(b)=={k:r[k]for k in("bytes","sha256")},"whole exact control")
 return b
def put(p,value):
 b=value if type(value)is bytes else enc(value);p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 r=dict(path=str(p),**pin(b));need(read(r)==b,"whole durable control output");return r
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"strict pure control flags")
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
 need(len(sys.argv)==3,"complete controls request")
 qpath=Path(sys.argv[1]);qraw=qpath.read_bytes();need(pin(qraw)["sha256"]==sys.argv[2],"full request identity")
 q=json.loads(qraw);need(q["schema"]=="r47.ai-source.original300-entity-relation-controls.v1","exact new negative-control request")
 out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False);start=time.monotonic();cpu=time.process_time();negative=[];positive=[]
 R=dict(schema="r47.ai-source.original300-entity-relation-controls-result.v1",status="RUNNING",SOURCE_executed=False,original_postcheck_program_executed=False,
  model_executed=False,HIA_interpreter_executed=False,native_executed=False,full_SOURCE_admission=None)
 try:
  raw={k:read(r)for k,r in q["files"].items()}
  for name in("relation","postcheck","binding","postcheck_inverse","binding_inverse"):
   need(name in raw,"complete required control")
  for name in("relation","postcheck","binding"):compile(ast.parse(raw[name],filename=q["files"][name]["path"]),q["files"][name]["path"],"exec")
  inverse_proofs=[]
  for name,target in(("postcheck_inverse","postcheck"),("binding_inverse","binding")):
   inv=json.loads(raw[name]);before=inv["before"]["whole_utf8"].encode();after=inv["after"]["whole_utf8"].encode()
   need(pin(before)=={k:inv["before"][k]for k in("bytes","sha256")}and pin(after)=={k:inv["after"][k]for k in("bytes","sha256")}and after==raw[target],"whole inverse identities")
   fw=before
   for e in inv["edits"]:
    a,b=e["before"].encode(),e["after"].encode();need(fw.count(a)==1,"unique full forward edit");fw=fw.replace(a,b,1)
   need(fw==after,"whole forward reconstruction")
   back=after
   for e in reversed(inv["edits"]):
    a,b=e["before"].encode(),e["after"].encode();need(back.count(b)==1,"unique full inverse edit");back=back.replace(b,a,1)
   need(back==before,"entire exact source inverse");compile(ast.parse(before),"<original>", "exec")
   inverse_proofs.append(dict(name=name,before=pin(before),after=pin(after),edits=len(inv["edits"]),whole_forward_equal=True,whole_inverse_equal=True))
  original=json.loads(raw["postcheck_inverse"])["before"]["whole_utf8"].encode()
  need(pin(original)==dict(bytes=11308,sha256="013f4378cda9fb2a6b0f763e3b344908fb5a7d79c74a4b756f2c165d102705f5"),"entire original11308")
  original_ast=ast.parse(original);current_ast=ast.parse(raw["postcheck"])
  funcs={n.name:ast.get_source_segment(original.decode(),n)for n in original_ast.body if isinstance(n,ast.FunctionDef)}
  current_funcs={n.name:ast.get_source_segment(raw["postcheck"].decode(),n)for n in current_ast.body if isinstance(n,ast.FunctionDef)}
  need(funcs==current_funcs and set(funcs)=={"need","pin","ident","enc","read","put","unpack"},"all seven original complete functions remain byte-identical")
  M=types.ModuleType("_entity_controls_current_relation");M.__file__=q["files"]["relation"]["path"];exec(compile(raw["relation"],M.__file__,"exec"),M.__dict__)
  base=M.Relocation(q["configuration"]);base.verify_program(raw["postcheck"],original)
  def reader_namespace():
   ns=dict(os=os,stat=stat,Path=Path,hashlib=hashlib,seen={})
   for name in("need","pin","ident","read"):exec(compile(funcs[name],"<complete original "+name+">","exec"),ns)
   return ns
  ns=reader_namespace();wrapped=base.bind_reader(ns["read"],ns["seen"],raw["postcheck"])
  for p,r in base.rows.items():wrapped(p,r["logical"])
  for p,e in base.original_control_entities.items():base.require_original_entity(p,e,ns["seen"][p])
  for p,e in list(ns["seen"].items()):wrapped(p,e)
  proof=copy.deepcopy(base.finish(ns["seen"]));proof_raw=enc(proof)
  current=copy.deepcopy(base.previous);current["all_inputs"]=copy.deepcopy(ns["seen"])
  current["started_ns"]=time.time_ns();current["finished_ns"]=time.time_ns();current_raw=enc(current)
  relation=base.compare_report(current_raw,base.previous_raw,proof_raw)
  positive.append(dict(name="all300_actual_original_reader_initial_and_final_and276_predicates",actual_full_reads=len(proof["calls"]),files=300,predicates=276,all_passed=True))
  parent=M.Relocation(q["configuration"]);parent.verify_program(raw["postcheck"],original)
  need(parent.compare_report(current_raw,parent.previous_raw,proof_raw)==relation,"independent complete parent relation")
  positive.append(dict(name="independent_full_parent_result_relation",all_passed=True))
  p=next(iter(base.rows));r=base.rows[p]
  expected=dict(r["logical"],path="/unrelated/original/authority/path")
  need(pin(wrapped(p,expected))==M.ident(r["logical"]),"expected path authority stays independent of actual read locator")
  positive.append(dict(name="original_expected_row_path_authority",all_passed=True))
  def reject(name,fn,fragment):
   try:fn()
   except AssertionError as error:
    need(fragment in str(error),"intended rejection for "+name+": "+str(error))
    negative.append(dict(name=name,rejected=True,type=type(error).__name__,message=str(error)));return
   raise AssertionError("mutation was accepted: "+name)
  def bad_report(name,mutate,fragment):
   value=copy.deepcopy(current);mutate(value)
   reject(name,lambda:parent.compare_report(enc(value),parent.previous_raw,proof_raw),fragment)
  def bad_proof(name,mutate,fragment):
   value=copy.deepcopy(proof);mutate(value)
   reject(name,lambda:parent.compare_report(current_raw,parent.previous_raw,enc(value)),fragment)
  bad_report("unknown_complete_report_field",lambda v:v.__setitem__("unknown_field",True),"unknown complete report field")
  bad_report("missing_complete_report_field",lambda v:v.pop("getter7_full1302_and8"),"unknown complete report field")
  bad_report("changed_FP8_population",lambda v:v["FP8_original_counts"].__setitem__("original_cases",5),"non-location model results")
  bad_report("changed_original_getter_result",lambda v:v.__setitem__("getter7_full1302_and8",False),"non-location model results")
  bad_report("changed_actual_historical_exit",lambda v:v["execution"]["getter7"].__setitem__("exit_code",1),"non-location model results")
  bad_report("new_source_qualification",lambda v:v.__setitem__("source_gate_qualification",True),"non-location model results")
  bad_report("changed_input_sha",lambda v:v["all_inputs"][p].__setitem__("sha256","0"*64),"original predicate checked")
  bad_report("changed_input_byte_count",lambda v:v["all_inputs"][p].__setitem__("bytes",r["logical"]["bytes"]+1),"original predicate checked")
  bad_report("changed_actual_inode",lambda v:v["all_inputs"][p]["physical"].__setitem__("st_ino",r["actual_entity"]["st_ino"]+1),"original predicate checked")
  bad_report("changed_actual_mtime",lambda v:v["all_inputs"][p]["physical"].__setitem__("st_mtime_ns",r["actual_entity"]["st_mtime_ns"]+1),"original predicate checked")
  bad_report("unknown_physical_field",lambda v:v["all_inputs"][p]["physical"].__setitem__("invented_stat",0),"complete true integer entity fields")
  bad_report("missing_physical_field",lambda v:v["all_inputs"][p]["physical"].pop("st_ctime_ns"),"complete true integer entity fields")
  bad_report("renamed_logical_source",lambda v:v["all_inputs"].__setitem__(p+".unknown",v["all_inputs"].pop(p)),"exact original input domain")
  bad_report("old_source_stat_is_not_AI_stat",lambda v:v["all_inputs"][p].__setitem__("physical",copy.deepcopy(r["original_expected_entity"])),"original predicate checked")
  bad_report("boolean_time_is_not_integer",lambda v:v.__setitem__("started_ns",True),"two integer time")
  bad_report("reversed_result_times",lambda v:v.__setitem__("finished_ns",v["started_ns"]-1),"time ordering")
  bad_proof("unknown_complete_proof_field",lambda v:v.__setitem__("unknown_field",True),"unknown complete migration proof field")
  bad_proof("missing_complete_document_observation",lambda v:v["configuration_document_reads"].pop(),"complete source/copy/control facts")
  bad_proof("duplicated_entity_mapping",lambda v:v["entity_relations"].__setitem__(1,copy.deepcopy(v["entity_relations"][0])),"complete source/copy/control facts")
  bad_proof("changed_actual_read_location",lambda v:v["calls"][0]["actual"].__setitem__("path","/unknown/location"),"real destination entity")
  bad_proof("changed_actual_read_sha",lambda v:v["calls"][0]["result"].__setitem__("sha256","0"*64),"real destination entity")
  bad_proof("reordered276_original_predicates",lambda v:v["original_entity_predicate_order"].reverse(),"complete source/copy/control facts")
  bad_proof("missing_final_read",lambda v:v["calls"].pop(),"complete actual original read sequence")
  reject("changed_derived_controller",lambda:parent.verify_program(raw["postcheck"]+b"\n",original),"complete actual derived program")
  reject("unknown_original_input",lambda:wrapped("/unknown/unbound/original/file"),"unknown original postcheck input")
  reject("wrong_expected_content_pin",lambda:wrapped(p,dict(r["logical"],sha256="0"*64)),"expected original content identity")
  # Isolated owned fixtures exercise actual runtime entity changes. They are never
  # admitted as a complete SOURCE graph and never modify an original input.
  fixture_p=min((x for x in base.rows if base.rows[x]["logical"]["bytes"]>0),key=lambda x:base.rows[x]["logical"]["bytes"])
  fixture_raw=read(base.rows[fixture_p]["actual"])
  def runtime_fixture(name,hook=None,mutate_expected=None,contents=None):
   f=out/"runtime-fixtures"/(name+".bin");fr=put(f,fixture_raw if contents is None else contents);e=M.observed(f.stat())
   if mutate_expected is not None:mutate_expected(e)
   test=copy.copy(base);test.rows=copy.deepcopy(base.rows);test.rows[fixture_p]["actual"]=fr;test.rows[fixture_p]["actual_entity"]=e
   test.bound=False;test.calls=[];test.original_checks=[];test.program_verified=False
   ns=reader_namespace();delegate=ns["read"]
   if hook is not None:
    def wrapped_delegate(value,expected=None):
     result=delegate(value,expected);hook(Path(value),ns);return result
    delegate_to_use=wrapped_delegate
   else:delegate_to_use=delegate
   rr=test.bind_reader(delegate_to_use,ns["seen"],raw["postcheck"])
   return f,fr,rr
  f,fr,rr=runtime_fixture("same-path-new-entity")
  need(rr(fixture_p)==fixture_raw,"owned fixture initial actual identity")
  replacement=f.with_suffix(".replacement");put(replacement,fixture_raw);old_inode=f.stat().st_ino;os.replace(replacement,f)
  need(f.stat().st_ino!=old_inode and f.read_bytes()==fixture_raw,"real same-byte replacement has a new entity")
  reject("same_path_new_real_entity",lambda:rr(fixture_p),"before every delegated full read")
  def race(f,ns):
   s=f.stat();os.utime(f,ns=(s.st_atime_ns,s.st_mtime_ns+1))
  f,fr,rr=runtime_fixture("actual-read-race",race)
  reject("actual_metadata_race_during_delegate",lambda:rr(fixture_p),"same pinned actual entity after")
  def lie(f,ns):ns["seen"][str(f)]["physical"]=copy.deepcopy(base.rows[fixture_p]["original_expected_entity"])
  f,fr,rr=runtime_fixture("fake-source-stat",lie)
  reject("delegate_cannot_return_old_source_stat",lambda:rr(fixture_p),"real destination metadata")
  alias_value=M.parse(read(base.configuration["aliases"]))
  def bad_graph(name,mutate,fragment):
   cfg=copy.deepcopy(base.configuration);origin=copy.deepcopy(base.origin);copies=copy.deepcopy(base.copies);aliases=copy.deepcopy(alias_value)
   mutate(cfg,origin,copies,aliases);d=out/"graph-fixtures"/name
   cfg["origin_custody"]=put(d/"origin.json",origin);cfg["aliases"]=put(d/"aliases.json",aliases)
   copies["original_source_custody"]=cfg["origin_custody"];copies["current_aliases"]=cfg["aliases"]
   cfg["copy_custody"]=put(d/"copies.json",copies);decl=put(d/"configuration.json",cfg)
   reject(name,lambda:M.Relocation(decl),fragment)
  bad_graph("unknown_configuration_field",lambda c,o,d,a:c.__setitem__("unknown",True),"entire explicit migration configuration")
  bad_graph("unknown_source_custody_field",lambda c,o,d,a:o.__setitem__("unknown",True),"entire actual original source custody")
  bad_graph("unknown_source_row_field",lambda c,o,d,a:o["rows"][0].__setitem__("unknown",True),"unknown source observation fields")
  bad_graph("unverified_source_entity_flag",lambda c,o,d,a:o.__setitem__("all_source_entities_checked_before_and_after",False),"actual full source evidence")
  bad_graph("changed_original_source_entity",lambda c,o,d,a:o["rows"][0]["observed_source_entity"].__setitem__("st_ino",o["rows"][0]["observed_source_entity"]["st_ino"]+1),"actual source retains original physical identity")
  bad_graph("unknown_copy_row_field",lambda c,o,d,a:d["rows"][0].__setitem__("unknown",True),"unknown destination relation fields")
  bad_graph("duplicate_destination_mapping",lambda c,o,d,a:d["rows"].__setitem__(1,copy.deepcopy(d["rows"][0])),"entire source-to-destination relation")
  bad_graph("unknown_alias_field",lambda c,o,d,a:a["aliases"][0].__setitem__("unknown",True),"complete byte-identical alias evidence")
  bad_graph("duplicate_alias_logical_mapping",lambda c,o,d,a:a["aliases"].__setitem__(1,copy.deepcopy(a["aliases"][0])),"unique complete one-to-one alias relation")
  equal_pairs=None
  for i,x in enumerate(base.copies["rows"]):
   for j,y in enumerate(base.copies["rows"][:i]):
    if M.ident(x["logical"])==M.ident(y["logical"]):equal_pairs=(i,j);break
   if equal_pairs is not None:break
  need(equal_pairs is not None,"real equal-byte distinct source pair for entity negative")
  def duplicate_real_entity(c,o,d,a):
   i,j=equal_pairs;d["rows"][i]["actual_entity"]=copy.deepcopy(d["rows"][j]["actual_entity"])
  bad_graph("two_logical_inputs_same_real_destination_entity",duplicate_real_entity,"one real independent destination entity")
  zero_path=next(p for p,r in base.rows.items()if r["logical"]["bytes"]==0)
  bad_report("boolean_actual_stat_is_not_zero",lambda v:v["all_inputs"][zero_path]["physical"].__setitem__("st_size",False),"complete true integer entity fields")
  bad_graph("boolean_source_stat_in_copy_is_not_integer",lambda c,o,d,a:d["rows"][0]["observed_source_entity"].__setitem__("st_nlink",True),"complete true integer entity fields")
  bad_proof("boolean_actual_stat_in_call_is_not_integer",lambda v:v["calls"][0]["actual_entity"].__setitem__("st_nlink",True),"complete true integer entity fields")
  for field in M.ACTUAL_FIELDS:
   f,fr,rr=runtime_fixture("actual-field-"+field,mutate_expected=lambda e,k=field:e.__setitem__(k,e[k]+1))
   reject("changed_declared_actual_"+field,lambda rr=rr:rr(fixture_p),"before every delegated full read")
  saved_checks=base.original_checks;base.original_checks=saved_checks[:-1]
  try:reject("missing_actual_original276_predicate",lambda:base.finish(ns["seen"]),"all276 original entity predicates")
  finally:base.original_checks=saved_checks
  def remove_real_final(v):
   target=v["calls"][-1]["logical"]["path"];v["calls"].pop();v["actual_original_reader_calls"]-=1
   v["read_count_by_logical_path"][target]-=1
  bad_proof("missing_original300_final_read_with_consistent_counters",remove_real_final,"all300 original initial and final read calls")
  wrong=bytes([fixture_raw[0]^1])+fixture_raw[1:]
  f,fr,rr=runtime_fixture("actual-input-byte-difference",contents=wrong)
  reject("actual_input_bytes_differ_despite_declared_current_entity",lambda:rr(fixture_p,base.rows[fixture_p]["logical"]),"complete pinned input")
  need(len(positive)==3 and len(negative)==54 and all(x["rejected"]for x in negative),"entire fixed three-positive and54-negative scope")
  # These are explicitly metadata-control fixtures, never actual model results.
  fixture_report=put(out/"METADATA_ONLY_CURRENT_RESULT_FIXTURE.json",current_raw)
  fixture_proof=put(out/"METADATA_ONLY_ORIGINAL_READER_PROOF.json",proof_raw)
  full=put(out/"COMPLETE_CONTROL_RESULTS.json",dict(schema="r47.ai-source.complete-original300-entity-controls.v1",
   positive=positive,negative=negative,whole_inverses=inverse_proofs,original_function_source_pins={n:pin(s.encode())for n,s in funcs.items()},
   complete_result_relation=relation,fixture_report=fixture_report,fixture_proof=fixture_proof,
   fixture_is_model_result=False,actual_original_read_function_used=True,original_postcheck_program_executed=False,
   actual_metadata_reader_calls=600,actual_original_entity_predicates=276,all300_source_and_destination_relation_rows_checked=True,
   original_inputs_modified=False,full_SOURCE_admission=None))
  for name,r in q["files"].items():need(read(r)==raw[name],"every whole control remains unchanged")
  parent.check_documents();need(qpath.read_bytes()==qraw,"original controls request unchanged")
  R.update(status="PASS_ORIGINAL300_ENTITY_RELOCATION_CONTROLS_ONLY",complete_controls=full,positive_controls=3,negative_controls=54,
   actual_original_full_reader_calls=600,original_entity_predicates=276,complete_input_files=300,
   all_original_seven_function_sources_unchanged=True,all_inputs_unchanged=True,original_inputs_modified=False)
 except BaseException as error:
  R.update(status="FAIL_ORIGINAL300_ENTITY_RELOCATION_CONTROLS",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()),
   positive_controls_completed=positive,negative_controls_completed=negative)
 finally:
  R.update(resource=dict(cpu_seconds=15,alarm_seconds=30,address_space_bytes=536870912),
   elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  rr=put(out/"REPORT.json",R);print(json.dumps(dict(status=R["status"],report=rr),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ORIGINAL300_ENTITY_RELOCATION_CONTROLS_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
