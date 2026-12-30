import ast,base64,contextlib,copy,hashlib,io,json,os,pathlib,re,resource,signal,stat,sys,types,zlib
ROOT=pathlib.Path("/tmp/heptatorch_sgd_agent_client_factory_v1")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(name):return(ROOT/name).read_bytes()
def load_module(name,raw):
 ast.parse(raw);ns={"__name__":name,"__file__":name};exec(compile(raw,name,"exec"),ns);return ns
def spans(raw):
 text=raw.decode();return {n.name:ast.get_source_segment(text,n)for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
runner_raw=read("candidate_v2/RUN_CLIENT_FACTORY.py")
original_runner=read("baseline/RUN_GENUINE_COLLECTOR.py")
installer_raw=read("candidate_v2/INSTALL_CLIENT_FACTORY.py")
original_installer=read("baseline/ORIGINAL_INSTALL.py")
factory_raw=read("v2/CLIENT_BINDING_FACTORY.py")
binder_raw=read("candidate_v2/BIND_READY_REQUESTS.py")
bundle_raw=read("assembled/PREPARED_CONTROLS_BUNDLE.json")
bundle=json.loads(bundle_raw);members={r["path"]:r["whole_utf8"].encode()for r in bundle["files"]}
C=bundle["runner_controls"];N=bundle["numeric_controls"]
need(members[C+"/RUN_CLIENT_FACTORY.py"]==runner_raw and members[N+"/CLIENT_BINDING_FACTORY.py"]==factory_raw and members[C+"/BIND_READY_REQUESTS.py"]==binder_raw,"test exact package byte identities")
syntax=[]
for name,raw in (("runner",runner_raw),("installer",installer_raw),("factory",factory_raw),("binder",binder_raw)):
 ast.parse(raw);compile(raw,name,"exec");syntax.append(dict(name=name,**pin(raw)))
R=load_module("_local_factory_runner_review",runner_raw)
F=load_module("_local_frozen_numeric_factory_review",factory_raw)
D=load_module("_local_pure_metadata_binder_review",binder_raw)
helpers=R["same_helpers"](original_runner,runner_raw)
installer_helpers=("need","pin","unique","parse","ordinary","fsync_dir","put")
a,b=spans(original_installer),spans(installer_raw)
need(all(a[n]==b[n]for n in installer_helpers),"all seven original installer definitions byte-equal")
inverse_rows=[]
def check_inverse(name,raw,expected,original,edits):
 value=json.loads(raw);got=R["inverse"](value,expected)
 need(R["whole"](value["before"])==original and got["edits"]==edits,"whole exact inverse preimage "+name)
 inverse_rows.append(dict(name=name,whole_proof=pin(raw),result=got,forward_equal=True,reverse_equal=True))
check_inverse("runner",read("assembled/RUN_CLIENT_FACTORY_WHOLE_INVERSE.json"),runner_raw,original_runner,2)
check_inverse("numeric_factory_v1_v2",read("v2/FACTORY_ORIGINAL32_V2_WHOLE_INVERSE.json"),factory_raw,read("baseline/CLIENT_BINDING_FACTORY.py"),5)
check_inverse("numeric_request_v1_v2",read("v2/REQUEST_ORIGINAL32_V2_WHOLE_INVERSE.json"),read("v2/FACTORY_REQUEST.unbound.json"),read("baseline/FACTORY_REQUEST.unbound.json"),5)
check_inverse("numeric_interface_v1_v2",read("v2/INTERFACE_ORIGINAL32_V2_WHOLE_INVERSE.json"),read("v2/CLIENT_BINDING_INTERFACE.json"),read("baseline/CLIENT_BINDING_INTERFACE.json"),9)
check_inverse("numeric_factory_cumulative",read("v2/FACTORY_CUMULATIVE_EIGHT_WHOLE_INVERSE.json"),factory_raw,read("baseline/CLIENT_BINDING_FACTORY.initial.py"),8)
check_inverse("original_wrapper_thirteen",members[N+"/CLIENT_BINDING_TEMPLATE_WHOLE_INVERSE.json"],members[N+"/CLIENT_BINDING.template.py"],members[N+"/ORIGINAL_SOURCE_COLD_CLIENT_BINDING.py"],13)
check_inverse("additive_metadata_binder",members[C+"/BIND_READY_REQUESTS_WHOLE_INVERSE.json"],binder_raw,b"",1)
fa,fb=spans(read("baseline/CLIENT_BINDING_FACTORY.py")),spans(factory_raw)
need(fa==fb,"all final v2 factory algorithm definitions byte-equal")
active=False;events=[]
def audit(event,args):
 if not active:return
 if event=="open"or event.startswith(("subprocess.","os.exec","os.spawn","os.posix_spawn","os.fork","socket."))or event in("os.mkdir","os.rmdir","os.remove","os.rename","os.link","os.symlink","os.chmod","os.chown","os.utime","os.truncate"):
  events.append(dict(event=event,argument_types=[type(v).__name__ for v in args]));raise RuntimeError("local gate test forbids I/O")
sys.addaudithook(audit)
old_stdin=sys.stdin;old_setrlimit=resource.setrlimit;old_alarm=signal.alarm
resource_calls=[];alarm_calls=[]
def record_limits(which,values):resource_calls.append(dict(resource=int(which),values=list(values)))
def record_alarm(seconds):alarm_calls.append(seconds);return 0
resource.setrlimit=record_limits;signal.alarm=record_alarm
gates=[]
try:
 caller=json.loads(members[C+"/CALLER_REQUEST.unbound.json"])
 for name,value,phrase in(("unbound_caller",caller,"unbound request rejected"),("unselected_resource",{**caller,"ready":True},"explicit existing finite resource profile")):
  sys.stdin=io.TextIOWrapper(io.BytesIO(enc(value)));active=True
  try:
   R["main"]();raise AssertionError("unexpected ready caller")
  except ValueError as e:need(phrase in str(e),"exact pre-effect gate");error=str(e)
  finally:active=False
  need(not events and not resource_calls and not alarm_calls and not R["READS"]and R["READ_CALLS"]==0,"caller refused before reads, limits and outputs")
  gates.append(dict(name=name,status="EXPECTED_REFUSAL_BEFORE_ALL_EFFECTS",error=error,read_calls=0,resource_changes=0,file_or_process_events=0))
 for name,mod,value,phrase in(("numeric_factory",F,json.loads(members[N+"/FACTORY_REQUEST.unbound.json"]),"only genuine original32"),("pure_ready_binder",D,json.loads(members[C+"/BIND_READY_REQUESTS.unbound.json"]),"unbound metadata request")):
  callbacks=[]
  def deny_read(row):callbacks.append(row);raise AssertionError("forbidden pre-bind input read")
  active=True
  try:
   mod["derive"](deny_read,value);raise AssertionError("unexpected bound factory")
  except (AssertionError,ValueError)as e:need(phrase in str(e),"exact pure unbound gate");error=str(e)
  finally:active=False
  need(not callbacks and not events and not resource_calls and not alarm_calls,"pure unbound refusal before all reads")
  gates.append(dict(name=name,status="EXPECTED_REFUSAL_BEFORE_ALL_EFFECTS",error=error,read_calls=0,resource_changes=0,file_or_process_events=0))
 marker="roots=[ordinary(p)for p in FIXED["
 need(installer_raw.count(marker.encode())==1,"one pre-I/O installer boundary")
 prefix=installer_raw[:installer_raw.index(marker.encode())]
 sys.stdin=io.TextIOWrapper(io.BytesIO(bundle_raw));I={"__name__":"_local_install_validation_only","__file__":"INSTALL_CLIENT_FACTORY.py"}
 active=True
 try:exec(compile(prefix,"_local_install_validation_only","exec"),I)
 finally:active=False
 need(not events,"installer complete parsing/AST/inverse prefix made no I/O attempts")
 need(resource_calls==[dict(resource=int(resource.RLIMIT_CPU),values=[15,15]),dict(resource=int(resource.RLIMIT_AS),values=[268435456,268435456])]and alarm_calls==[30],"exact unchanged installation limit calls intercepted")
 need(len(I["files"])==19 and len(I["syntax"])==7,"complete installation preflight population")
finally:
 active=False;sys.stdin=old_stdin;resource.setrlimit=old_setrlimit;signal.alarm=old_alarm
target=json.loads(read("baseline/EXACT_TARGET.json"));prepare=read("baseline/PREPARE_ORIGINAL3043_C8FD.v1.py")
need(R["literal_json"](prepare,"FROZEN_CURRENT")==target,"exact original30725 frozen target identity")
report=dict(schema="r54.c8fd.client-factory-local-preparation-verification.v1",status="PASS_COMPLETE_SYNTAX_INVERSES_UNBOUND_GATES_AND_INSTALL_PREFIX_ONLY",
 python_version=sys.version,syntax=syntax,runner_original_helpers=helpers,installer_original_helpers=list(installer_helpers),numeric_factory_all_algorithm_definitions_byte_equal=True,
 whole_inverses=inverse_rows,unbound_gates=gates,installer_pre_io_validation=dict(bundle=pin(bundle_raw),files=len(I["files"]),python_AST_and_compile=I["syntax"],intercepted_resource_calls=resource_calls,intercepted_alarm_calls=alarm_calls,resource_changes_applied=False,H_files_accessed=False,filesystem_mutation_attempts=events,complete_prefix=pin(prefix)),
 current30725_frozen_target_equal=True,actual_factory_complete_data_execution=False,actual_original32_execution=False,actual_wrapper_execution=False,actual_H_installation=False,
 actual_SOURCE_machine_native_or_full3043_execution=False,requests_remain_unbound=True,full3043_qualification=None,full_PyTorch_qualification=None)
raw=enc(report);out=ROOT/"LOCAL_PREPARATION_VERIFICATION.json"
if out.exists():need(out.read_bytes()==raw,"exact existing local report")
else:
 with out.open("xb")as f:f.write(raw)
print(raw.decode(),end="")
