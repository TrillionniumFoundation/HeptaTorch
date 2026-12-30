"""Local static/control replay only; no H, native, reference generation or admission."""
import ast,copy,hashlib,io,json,sys
from pathlib import Path
D=Path(__file__).parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise AssertionError(m)
expected=json.loads((D/"CHECK_EXPECTED.json").read_bytes());contents={}
for name,row in expected["files"].items():
 b=(D/name).read_bytes();need(pin(b)==row,"frozen local control "+name);contents[name]=b
for name,b in contents.items():
 if name.endswith(".py"):ast.parse(b);compile(b,name,"exec")
install=contents["INSTALL.py"].decode();prefix=install[:install.index("resource.setrlimit(")]
ns={};exec(compile(prefix,"INSTALL.py:definitions","exec"),ns)
q=json.loads(contents["INSTALL_REQUEST.ready.json"]);ns["q"]=q
memory={}
for doc in q["documents"]:
 for row in doc["parts"]:
  b=json.loads((D/(Path(row["path"]).name+".json")).read_bytes())["whole_utf8"].encode()
  need(pin(b)=={k:row[k]for k in("bytes","sha256")},"exact existing Git part")
  memory[row["path"]]=b
read_trace=[]
def read_part(row):
 read_trace.append(copy.deepcopy(row));b=memory[row["path"]]
 need(pin(b)=={k:row[k]for k in("bytes","sha256")},"mock exact input part");return b
ns["read_complete"]=read_part
start=install.index("documents={};complete_documents={};files={};")
end=install.index("copy_bytes={}",start)
exact_validation=install[start:end]
exec(compile(exact_validation,"INSTALL.py:complete_payload_validation","exec"),ns)
files=ns["files"];need(len(files)==128 and len(ns["syntax"])==63,"all fixed source controls and syntax")
inverses=copy.deepcopy(ns["inverse_results"])
old=json.loads(contents["INSTALL_WHOLE_INVERSE.json"])["before"]["whole_utf8"]
def defs(text):
 tree=ast.parse(text);return {n.name:ast.get_source_segment(text,n)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
a,b=defs(old),defs(install);need(all(b[k]==v for k,v in a.items()),"all seven original installer helpers unchanged")
ns["whole_inverse"](json.loads(contents["INSTALL_WHOLE_INVERSE.json"]))
need(len(json.loads(contents["INSTALL_WHOLE_INVERSE.json"])["edits"])==3,"exact original installer three edits")
launch=json.loads(contents["INSTALL_LAUNCH.ready.json"])
need(launch["stdin"].encode()==contents["INSTALL_REQUEST.ready.json"]and launch["timeout_seconds"]==35 and launch["memory_max_bytes"]==268435456 and launch["nice"]==19,"original installation launch resources")
need("resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)"in install,"original installer CPU/alarm/AS unchanged")
fn={};exec(compile(contents["BIND_CURRENT_PHASE.py"],"BIND_CURRENT_PHASE.py","exec"),fn)
rn={"__name__":"local_prepared_route_test"};exec(compile(contents["RUN_BIND_PHASE.py"],"RUN_BIND_PHASE.py","exec"),rn)
refusals=[]
for phase in("native","capture","contract"):
 fq=dict(schema="r54.c8fd.puretype-bind-actual-inputs.v1",ready=False,phase=phase,report=None,terminal=None,summary=None)
 seen=[]
 try:fn["derive"](lambda row:seen.append(row),fq)
 except ValueError as e:need(not seen,"unbound factory before reads");refusals.append(dict(control="factory_unbound_"+phase,error=str(e),input_reads=0))
 else:raise AssertionError("unbound factory accepted")
 rq=dict(schema="r54.c8fd.puretype-phase-runner.v1",ready=False,phase=phase,factory_request=fq,resource=rn["FIXED"]["resource"])
 prior=sys.stdin;sys.stdin=io.TextIOWrapper(io.BytesIO(enc(rq)),encoding="utf-8")
 try:
  try:rn["main"]()
  except ValueError as e:need(not rn["SEEN"],"unbound runner before reads");refusals.append(dict(control="runner_unbound_"+phase,error=str(e),input_reads=0))
  else:raise AssertionError("unbound runner accepted")
 finally:sys.stdin=prior
for phase in("native","capture","contract"):
 fq=dict(schema="r54.c8fd.puretype-bind-actual-inputs.v1",ready=True,phase=phase,report=None,terminal=None,summary=None)
 seen=[]
 try:fn["derive"](lambda row:seen.append(row),fq)
 except ValueError as e:need(not seen,"missing actual report before reads");refusals.append(dict(control="missing_actual_report_"+phase,error=str(e),input_reads=0))
 else:raise AssertionError("missing actual accepted")
assets=ns["documents"]["assets"];sup=ns["documents"]["supplemental"]
payload_negatives=[]
for label in("changed_file_text","duplicate_file","sibling_file","edited_whole_inverse","missing_source_file","extra_source_file"):
 bad=copy.deepcopy(assets)
 if label=="changed_file_text":bad["files"][0]["whole_utf8"]+="\n"
 elif label=="duplicate_file":bad["files"].append(copy.deepcopy(bad["files"][0]))
 elif label=="sibling_file":bad["files"][0]["path"]+="-unexpected"
 elif label=="edited_whole_inverse":
  r=next(x for x in bad["files"]if x["path"].endswith("ADMISSION_COMPLETE_WHOLE_INVERSE.json"))
  z=json.loads(r["whole_utf8"]);z["edits"][0]["offset"]+=1;r["whole_utf8"]=enc(z).decode();r.update(pin(r["whole_utf8"].encode()))
 elif label=="missing_source_file":bad["files"].pop()
 else:
  r=copy.deepcopy(bad["files"][0]);r["path"]+="-extra";bad["files"].append(r)
 test=dict(ns);test["FIXED"]=copy.deepcopy(ns["FIXED"]);test["q"]=copy.deepcopy(q)
 raw=enc(bad);test["FIXED"]["document_pins"]["assets"]=pin(raw)
 test["q"]["documents"][0]["whole"]=pin(raw);test["q"]["documents"][0]["parts"]=[dict(path=q["input_root"]+"/test-complete-assets.json",**pin(raw))]
 def mutated_read(row,raw=raw):
  if row["path"].endswith("/test-complete-assets.json"):return raw
  return memory[row["path"]]
 test["read_complete"]=mutated_read
 try:exec(compile(exact_validation,"INSTALL.py:complete_payload_validation","exec"),test)
 except (ValueError,AssertionError)as e:payload_negatives.append(dict(control=label,error=str(e),output_files_created=0))
 else:raise AssertionError("bad complete payload accepted: "+label)
report=dict(schema="r54.c8fd.puretype.local-complete-route-check.v1",status="PASS_LOCAL_FROZEN_CONTROLS_AND_UNBOUND_GATES_ONLY",checked_controls=expected["files"],complete_Git_parts=len(memory),complete_documents={k:pin(v)for k,v in ns["complete_documents"].items()},installed_payload_count=len(files),python_AST_compile=len(ns["syntax"]),full_inverse_checks=inverses,original_installer_helper_names=sorted(a),original_installer_steps=3,unbound_and_missing_actual_refusals=refusals,payload_refusals=payload_negatives,protected_validation_block=pin(exact_validation.encode()),all_original_resources_preserved=True,H_processes_started=0,native_executed=False,original4608_executed=False,original8_contract_negatives_executed=False,full_contract_qualified=False,registry_changed=False)
(D/"LOCAL_COMPLETE_ROUTE_CHECKS.json").write_bytes(enc(report));print(json.dumps(dict(status=report["status"],files=len(files),python=len(ns["syntax"]),inverse_files=len(inverses),unbound_refusals=len(refusals),payload_refusals=len(payload_negatives)),sort_keys=True))
