import ast,hashlib,json,sys
from pathlib import Path
p=Path('/tmp/HeptaTorch-I64-full35-shared-source-v1/repository/tests/training_fma3395_int64_shared_v1')
root=p.parents[2];basis=Path('/tmp/HeptaTorch-I64-full35-shared-source-v1/basis-current-compose.py').read_bytes()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
journal=json.loads((p/'source-composer-audit-scope-inverse.json').read_bytes());assert pin(basis)==journal['basis']
derived=basis
for e in journal['edits']:assert derived.count(e['before'].encode())==e['count'];derived=derived.replace(e['before'].encode(),e['after'].encode())
assert pin(derived)==journal['derived']
before={x.name:ast.get_source_segment(basis.decode(),x) for x in ast.parse(basis).body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))}
after={x.name:ast.get_source_segment(derived.decode(),x) for x in ast.parse(derived).body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))};assert before==after
source=(p/'admission.py').read_bytes();tree=ast.parse(source)
complete=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='_complete_I64_source_replay');register=next(x for x in complete.body if isinstance(x,ast.FunctionDef) and x.name=='register')
def need(v,m):
 if not v:raise ValueError(m)
active={'value':True,'registrations':0};scope=dict(sys=sys,active=active,need=need)
exec(compile(ast.Module(body=[register],type_ignores=[]),'whole-actual-register','exec'),scope)
module=dict(__name__='source_only_audit_control',__file__='/tmp/HeptaTorch-I64-full35-shared-source-v1/basis-current-compose.py',_REGISTER_SOURCE_AUDIT=scope['register'])
exec(compile(derived,'whole-current-source-composer','exec',dont_inherit=True,optimize=0),module)
assert active['registrations']==1
controls=[]
for event in ('subprocess.Popen','os.system','os.posix_spawn','os.posix_spawnp','socket.connect'):
 try:sys.audit(event)
 except RuntimeError as error:controls.append(dict(event=event,rejected=True,error=str(error)))
 else:raise AssertionError('source forbidden event accepted '+event)
assert module['AUDIT']==dict(process_attempts=4,network_attempts=1)
active['value']=False;prior=dict(module['AUDIT'])
for event in ('subprocess.Popen','os.system','os.posix_spawn','os.posix_spawnp','socket.connect'):sys.audit(event)
assert module['AUDIT']==prior
report=dict(status='PASS_WHOLE_SOURCE_AUDIT_LIFETIME_AND_ALL_FUNCTION_INVERSE',original_function_count=len(before),all_original_function_bodies_unchanged=True,source_active_forbidden_events=controls,post_source_event_calls_performed_no_process_or_network=True,audit_counters_unchanged_after_scope=True,source_original=pin(basis),source_derived=pin(derived),current_register_source=pin((ast.get_source_segment(source.decode(),register)+'\n').encode()),native_executed=False,Torch_executed=False)
(root/'source-audit-controls.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report))
