#!/usr/bin/env python3
"""Create-only original role7 qualification and complete source-only admission."""
from pathlib import Path
import ast,hashlib,importlib.util,json,os,stat,sys,time,traceback,types
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";C=B/"continuation-inputs"
O=B/"rankn152-singleton1411-role7-qualification-source-v1"
PAYLOAD=C/"rankn152-singleton1411-role7-production-payload-v1.json"
PIN="6fe8e3e82086c07067b5b7630e80eeb0eaf282bcc0d23b8a26fbe7ed1ee13cab"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,pin=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and not p.is_symlink()and a.st_nlink==1,"regular single-link whole input")
 data=p.read_bytes();b=p.lstat();need((a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mode,b.st_mtime_ns,b.st_ctime_ns)and len(data)==a.st_size and(pin is None or sha(data)==pin),"complete stable pinned input")
 return data
def encoded(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def write(p,data,mode=0o644):
 with p.open("xb")as stream:stream.write(data)
 p.chmod(mode)
def load(p,pin,name):
 raw=read(p,pin);m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def deny(event,args):
 if event in("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty","resource.prlimit","resource.setrlimit"):raise AssertionError("source-only gate rejects execution and OS pressure")
 if event=="import"and args and(args[0]=="torch"or args[0].startswith("torch.")):raise AssertionError("source-only gate rejects Torch")
def source_interfaces(q,s,c,gate,rows,state,selected):
 # Execute the complete actual report-constructor ASTs and native-reader scope assertion,
 # using explicitly source-only small files; never assert these fixtures are native records.
 from types import SimpleNamespace
 fixture=O/"source-only-report-fixture";fixture.mkdir()
 for name in("native-processes.json","actual.jsonl","owner-manifest.json","source-input-manifest.json"):
  write(fixture/name,b"source-only\n")
 native_ast=ast.parse(read(q/"qualify.py").decode())
 reader_ast=ast.parse(read(q/"read_record.py").decode())
 def named_value(tree,name,guard):
  nodes=[n.value for n in ast.walk(tree)if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=="dict"and guard in ast.unparse(n.value)]
  need(len(nodes)==1,"whole uniquely named report constructor");return nodes[0]
 totals=selected.expected_counters(rows,gate);processes=[dict(frames=32)]
 a=SimpleNamespace(expected_contract_sha256=sha(read(q/"source-contract.json")),expected_producer_sha256=c["local_inputs"]["qualify.py"],output=fixture,expected_report_sha256="0"*64,expected_job_id="SOURCE_ONLY_NO_NATIVE_JOB")
 custody=dict(installed_before_members=12567,installed_after_members=12567,original_eleven_checks={str(n):True for n in range(11)})
 scope=dict(s=s,a=a,totals=totals,processes=processes,custody_result=custody,time=time,started=time.monotonic())
 report=eval(compile(ast.Expression(named_value(native_ast,"report","PASS_ORIGINAL_ROLE7_128MiB")),"whole-original-native-report-constructor","eval",dont_inherit=True,optimize=0),scope)
 assertions=[n for n in ast.walk(reader_ast)if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and len(n.value.args)==2 and isinstance(n.value.args[1],ast.Constant)and n.value.args[1].value=="entire successful actual scope"]
 need(len(assertions)==1,"whole unique original reader scope assertion")
 statement=compile(ast.Module(body=assertions,type_ignores=[]),"whole-original-reader-scope-assertion","exec",dont_inherit=True,optimize=0)
 exec(statement,dict(s=s,a=a,report=report))
 refusals=[]
 for key in("schema","status","source_sha256","native_sha256","build_sha256","functions","cases","original_plan_roles","selected_original_role","resource12_qualified","original_role7_qualified","old_roles0_to6_repeated","native_request_timeout_seconds","native_timeout_seconds","maximum_output_bytes","original_db47_failure_retained","Owner_capture_limit_bytes","wire_limit_unchanged","pressure_attempts_limit"):
  changed=dict(report);value=changed[key];changed[key]=not value if type(value)is bool else value+1 if type(value)is int else value+"changed"
  try:exec(statement,dict(s=s,a=a,report=changed))
  except(AssertionError,KeyError,TypeError,ValueError):refusals.append(key)
  else:raise AssertionError("accepted concrete report scope corruption "+key)
 owners=SimpleNamespace(rows={});manifest=dict(raw_bytes=0);result_rows=[dict(path="native-007",pid=1,frames=32)]
 scope=dict(s=s,a=a,totals=totals,report=report,refusals=4,owners=owners,manifest=manifest,result_rows=result_rows)
 pure=eval(compile(ast.Expression(named_value(reader_ast,"result","PASS_ORIGINAL_ROLE7_128MiB")),"whole-original-pure-report-constructor","eval",dont_inherit=True,optimize=0),scope)
 need(pure["cases"]==pure["processes"]==1 and pure["original_plan_roles"]==12 and pure["selected_original_role"]==7
  and pure["original_role7_only_replayed"]is True and pure["all_fixed12_resource_and_recovery_gates_replayed"]is False,"complete pure report constructor scope")
 return dict(source_only=True,native_or_Torch_executed=False,whole_native_report_constructor=report,whole_pure_report_constructor=pure,native_report_scope_refusals=refusals)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure source gate")
 sys.addaudithook(deny);O.mkdir();started=time.monotonic()
 try:
  payload=json.loads(read(PAYLOAD,PIN));q=Path(payload["directory"]);need(not q.exists(),"fresh independent production namespace")
  materials={}
  for item in payload["files"]:
   name=item["name"];need(name not in materials and Path(name).parts==(name,),"unique flat complete source name")
   raw=read(item["copy_from"],item["sha256"])if"copy_from"in item else item["text"].encode()
   need(len(raw)==item["bytes"]and sha(raw)==item["sha256"],"all complete payload bytes")
   if name.endswith(".py"):compile(raw,str(q/name),"exec",dont_inherit=True,optimize=0)
   mode=stat.S_IMODE(Path(item.get("copy_from")or item.get("mode_from")).stat().st_mode)if item.get("copy_from")or item.get("mode_from")else 0o644
   materials[name]=(raw,mode)
  q.mkdir()
  for name,(raw,mode)in materials.items():write(q/name,raw,mode)
  c=json.loads(read(q/"source-contract.json",payload["contract_sha256"]))
  need(set(materials)==set(c["local_inputs"])|{"source-contract.json"},"all and only complete qualification files")
  s=load(q/"support.py",c["local_inputs"]["support.py"],"rankn1411_role7_source_gate_support")
  inventory={}
  def bind(p,pin=None):
   raw=read(p,pin);row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(Path(p).stat().st_mode))
   need(str(p)not in inventory or inventory[str(p)]==row,"whole source identity stable");inventory[str(p)]=row;return raw
  actual_c,rows,proof=s.admit(payload["contract_sha256"],bind);need(actual_c==c,"entire new contract")
  state=s.helpers(bind);gate=s.load(q/"gate.py","role7_whole_frozen_gate",c["local_inputs"]["gate.py"],bind)
  controls=s.load(q/"source_controls.py","role7_all_original_source_controls",c["local_inputs"]["source_controls.py"],bind)
  pagination=s.load(q/"pagination_controls.py","role7_all_original_pagination_controls",c["local_inputs"]["pagination_controls.py"],bind)
  selected=s.load(q/"selected_scope.py","role7_new_selection_source_controls",c["local_inputs"]["selected_scope.py"],bind)
  result=dict(original12=controls.check(s,c,gate,rows,state),selected_role7=selected.check_source(s,gate,rows,state),actual_pagination26=pagination.check(s,c,bind))
  interfaces=source_interfaces(q,s,c,gate,rows,state,selected)
  for p,row in list(inventory.items()):need(len(bind(p,row["sha256"]))==row["bytes"],"every actual source/model/build/reference unchanged")
  write(O/"source-proof.json",encoded(proof));write(O/"source-controls.json",encoded(result));write(O/"complete-report-interfaces.json",encoded(interfaces));write(O/"input-inventory.json",encoded(inventory))
  report=dict(status="PASS_SINGLETON1411_ORIGINAL_ROLE7_COMPLETE_SOURCE_ONLY",source_sha256=payload["source_sha256"],native_sha256=payload["native_sha256"],source_contract_sha256=payload["contract_sha256"],
   functions=1411,units=27,complete_production_files=len(materials),whole_original18_files_and_framework_inverse=True,whole_old_role_gate_unchanged=True,
   original_plan_roles=12,selected_original_role=7,native_cases=1,reference_cases=16,maximum_output_bytes=134217728,
   original_read_seconds=120,native_seconds=1800,pure_seconds=1800,Owner_capture_bytes=536870912,wire_bytes=1048576,margin_bytes=65536,pressure_attempts128=True,
   native_or_Torch_executed=False,OS_limits_changed=False,old_roles0_to6_repeated=False,
   source_proof_sha256=sha(read(O/"source-proof.json")),source_controls_result_sha256=sha(read(O/"source-controls.json")),
   original_source_controls_module_sha256=c["local_inputs"]["source_controls.py"],selected_source_controls_module_sha256=c["local_inputs"]["selected_scope.py"],
   full_report_interfaces_sha256=sha(read(O/"complete-report-interfaces.json")),input_inventory_sha256=sha(read(O/"input-inventory.json")),complete_inputs=len(inventory),
   source_control_counts=dict(contract=len(result["original12"]["contract_refusals"]),original_report=len(result["original12"]["complete_report_interfaces"]["refusals"]),
    original_capacity=len(result["original12"]["fixed_capacity_controls"]["refusals"]),pagination=len(result["actual_pagination26"]["refusals"]),
    selected_role=len(result["selected_role7"]["refusals"]),new_report_scope=len(interfaces["native_report_scope_refusals"])),
   seconds=time.monotonic()-started)
  write(O/"report.json",encoded(report));print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  write(O/"failure.json",encoded(dict(status="FAIL",traceback=traceback.format_exc(),native_or_Torch_executed=False)));raise
if __name__=="__main__":main()
