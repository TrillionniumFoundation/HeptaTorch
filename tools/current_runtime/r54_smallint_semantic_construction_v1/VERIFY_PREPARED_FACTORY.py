"""Check prepared source and complete inverses; no semantic construction."""
import ast,hashlib,json,types
from pathlib import Path
D=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
facts=[]
for name in('DERIVE_COMPLETE_FUNCTION_INVERSE.json','FACTORY_COMPLETE_PREFIX_APPEND_INVERSE.json'):
 d=json.loads((D/name).read_bytes());a=d['before']['whole_utf8'].encode();b=d['after']['whole_utf8'].encode();v=a
 for key,raw in(('before',a),('after',b)):assert pin(raw)=={k:d[key][k]for k in('bytes','sha256')}
 for e in d['steps']:
  i=e['offset'];x=e['removed_utf8'].encode();y=e['inserted_utf8'].encode()
  assert pin(v)==e['before']and v[i:i+len(x)]==x
  v=v[:i]+y+v[i+len(x):];assert pin(v)==e['after']
 assert v==b
 for e in reversed(d['steps']):
  i=e['offset'];x=e['removed_utf8'].encode();y=e['inserted_utf8'].encode()
  assert pin(v)==e['after']and v[i:i+len(y)]==y
  v=v[:i]+x+v[i+len(y):];assert pin(v)==e['before']
 assert v==a
 facts.append(dict(file=name,before=pin(a),after=pin(b),steps=len(d['steps']),complete_forward_inverse=True))
old=(D/'inputs/R54_C8FD_COMPLETE_SEMANTIC_UNION_FACTORY.v1.py').read_bytes();new=(D/'SMALLINT_COMPLETE_SEMANTIC_UNION_FACTORY.py').read_bytes()
assert pin(old)==facts[1]['before']and pin(new)==facts[1]['after']and new[:len(old)]==old
def bodies(raw):
 lines=raw.decode().splitlines(keepends=True)
 return {n.name:''.join(lines[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
a=bodies(old);b=bodies(new);assert all(b[k]==v for k,v in a.items())
assert pin(a['derive'])==facts[0]['before']and pin(b['derive_smallint_expected'])==facts[0]['after']
m=types.ModuleType('_prepared_smallint_factory');m.__file__='SMALLINT_COMPLETE_SEMANTIC_UNION_FACTORY.py';exec(compile(new,m.__file__,'exec'),m.__dict__)
physical=(D/'inputs/SMALLINT_PHYSICAL_SOURCE_BINDING.py').read_bytes();assert pin(physical)==m.SMALLINT_PHYSICAL_BINDER
qraw=(D/'RECOVERY_REQUEST.json').read_bytes();q=json.loads(qraw);launch=json.loads((D/'RECOVERY_LAUNCH.json').read_bytes());control=(D/'RECOVER_COMPLETE_ORIGINAL_INPUTS.py').read_bytes()
compile(control,'RECOVER_COMPLETE_ORIGINAL_INPUTS.py','exec')
assert launch['stdin'].encode()==qraw and q['controller']==dict(path=launch['args'][-1],**pin(control))
assert q['resource']==dict(cpu_seconds=15,wall_seconds=30,memory_bytes=536870912)and launch['timeout_seconds']==35 and launch['memory_max_bytes']==536870912
result=dict(schema='r54.smallint.prepared-semantic-source-replay.v1',status='PASS_PREPARED_SOURCE_AND_INVERSES_ONLY',inverses=facts,original_callables_classes=len(a),all_original_callable_bytes_equal=True,whole_original_prefix_equal=True,physical_binder=pin(physical),module_import_executed=True,original_and_current_derive_executed=False,original_and_current8_controls_executed=False,models_executed=False,H_process_executed=False,full_SOURCE_admission=None)
out=D/'PREPARED_SOURCE_CHECK.json'
with out.open('xb')as f:f.write(enc(result))
assert out.read_bytes()==enc(result)
print(json.dumps(dict(report=dict(path=str(out),**pin(enc(result))),original_callables_classes=len(a),status=result['status'])))
