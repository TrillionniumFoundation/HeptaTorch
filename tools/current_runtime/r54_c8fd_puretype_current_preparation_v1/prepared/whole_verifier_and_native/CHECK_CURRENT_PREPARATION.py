"""Local source/AST and unbound-entry checks only; no H processes or native."""
from pathlib import Path
import ast,copy,hashlib,io,json,sys,tarfile
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
code=(ROOT/"ADMISSION_CURRENT.py").read_bytes()
verifier=(ROOT/"VERIFIER_CURRENT.unbound.py").read_bytes()
stage=(ROOT/"NATIVE_STAGE_CURRENT.py").read_bytes()
for raw in(code,verifier,stage):ast.parse(raw);compile(raw,"complete_candidate","exec")
with tarfile.open(ROOT/"SOURCE.tar.xz","r:xz")as t:
 runtime=t.extractfile("source82/tools/current_runtime/source/runtime.hepta").read()
source_raw=(ROOT/"CURRENT_SOURCE_BINDING.json").read_bytes()
ns={"__name__":"_current_readonly_admission","__file__":"ADMISSION_CURRENT.py"}
exec(compile(code,"ADMISSION_CURRENT.py","exec"),ns)
q=ns["PROFILE"]
def execute(evidence,qvalue=None,runtime_value=None):
 raw=enc(evidence);profile=copy.deepcopy(q if qvalue is None else qvalue)
 profile["type_source_relation"]={**profile["type_source_relation"],**pin(raw)}
 calls=[]
 def read(path,w):
  assert path==profile["type_source_relation"]["path"]and pin(raw)=={k:w[k]for k in("bytes","sha256")}
  calls.append(path);return raw
 result=ns["current_type_body_relation"](profile,read,runtime if runtime_value is None else runtime_value)
 assert len(calls)==1
 return result
evidence=json.loads(source_raw);assert enc(evidence)==source_raw
positive=execute(evidence)
assert len(positive["complete_scalar_closure"])==11 and len(positive["selected"])==30
mutants=[]
def reject(name,change,profile=None,raw=None):
 value=copy.deepcopy(evidence);change(value)
 try:execute(value,profile,raw)
 except (ValueError,AssertionError,KeyError)as e:mutants.append(dict(name=name,error_type=type(e).__name__,error=str(e)))
 else:raise AssertionError("mutant accepted "+name)
reject("wrong_function_count",lambda e:e.update(complete_function_census=4463))
reject("missing_selected_body",lambda e:e["complete_selected_functions"].pop())
reject("selected_order_change",lambda e:e["complete_selected_functions"].reverse())
reject("ordered_callee_change",lambda e:e["complete_selected_functions"][0]["calls"].append("bogus_callee"))
reject("claimed_whole_equal_change",lambda e:e["complete_selected_functions"][0].update(whole_equal=False))
reject("missing_recursive_member",lambda e:e["recursive_scalar_closure"].pop())
reject("stale_native_qualification",lambda e:e.update(full_contract_qualified=True))
def old_suffix(e):
 row=next(r for r in e["complete_selected_functions"]if r["function"]=="command_argument")
 b=row["original_r53"]["utf8"].replace("absent_zero:u64","absent_rebound:u64",1).encode()
 row["original_r53"]={**pin(b),"utf8":b.decode()}
reject("complete_command_suffix_mismatch",old_suffix)
assert len(mutants)==8
v={"__name__":"_current_verifier","__file__":"VERIFIER_CURRENT.unbound.py"}
exec(compile(verifier,"VERIFIER_CURRENT.unbound.py","exec"),v)
try:v["check_snapshot"](None)
except ValueError as e:
 assert "must be frozen" in str(e)
 unbound_verifier=str(e)
else:raise AssertionError("unbound verifier accepted")
events=[];active=False
def audit(event,args):
 if active and(event=="open"or event.startswith(("subprocess.","os.exec","os.spawn","os.posix_spawn","os.fork","socket."))or event in("os.mkdir","os.remove","os.rename","os.link","os.symlink","os.chmod")):
  events.append(event);raise RuntimeError("forbidden effect")
sys.addaudithook(audit)
oldstdin=sys.stdin
try:
 sys.stdin=io.StringIO((ROOT/"NATIVE_REQUEST.unbound.json").read_text())
 active=True
 try:exec(compile(stage,"NATIVE_STAGE_CURRENT.py","exec"),{"__name__":"_unbound_stage","__file__":"NATIVE_STAGE_CURRENT.py"})
 except ValueError as e:
  assert "unbound R54" in str(e)
  unbound_stage=str(e)
 else:raise AssertionError("unbound native stage accepted")
finally:active=False;sys.stdin=oldstdin
assert events==[]
report=dict(schema="r54.c8fd.puretype.local-static-readonly-validation.v1",
 status="PASS_SOURCE_BODY_BINDING_SYNTAX_AND_UNBOUND_GATES_ONLY",
 source=pin(runtime),source_relation=pin(source_raw),
 candidates=[pin(code),pin(verifier),pin(stage)],
 complete_current_type_body_result=positive,additional_source_only_negatives=mutants,
 unbound_verifier=unbound_verifier,unbound_native_stage=unbound_stage,
 prohibited_effects=events,H_process_started=False,native_executed=False,
 original4608_executed=False,original8_contract_negatives_executed=False,
 original64_gates_executed=False,full_contract_qualified=False)
out=enc(report)
with(ROOT/"LOCAL_CURRENT_SOURCE_CHECKS.json").open("xb")as f:f.write(out)
print(json.dumps(dict(status=report["status"],report=pin(out),scalar_closure=11,selected=30,new_source_negatives=8,unbound_gates=2)))
