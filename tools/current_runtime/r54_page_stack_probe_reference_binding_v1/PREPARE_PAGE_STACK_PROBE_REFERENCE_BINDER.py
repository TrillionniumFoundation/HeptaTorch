"""Freeze a still-unbound pure binder for two future actual probe captures."""
import ast,hashlib,json
from pathlib import Path
W=Path(__file__).resolve().parent
P=W/'page-stack-probe-parent-v1'
O=W/'page-stack-probe-reference-binding-prepared-v1'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
OUT=H+'/r54-page-stack-probe-reference-binding-actual-v1'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(ok,message):
 if not ok:raise AssertionError(message)
def change(raw,old,new,label,steps):
 if isinstance(old,str):old=old.encode()
 if isinstance(new,str):new=new.encode()
 need(raw.count(old)==1,'one exact edit: '+label);i=raw.index(old);after=raw[:i]+new+raw[i+len(old):]
 steps.append(dict(label=label,offset=i,before=pin(raw),after=pin(after),removed=old.decode(),inserted=new.decode()));return after
def inverse(before,after,label,steps=None):
 if steps is None:steps=[dict(label=label,offset=0,before=pin(before),after=pin(after),removed=before.decode(),inserted=after.decode())]
 value=before
 for e in steps:
  a,b=e['removed'].encode(),e['inserted'].encode();i=e['offset'];need(pin(value)==e['before']and value[i:i+len(a)]==a,'full forward input')
  value=value[:i]+b+value[i+len(a):];need(pin(value)==e['after'],'full forward output')
 need(value==after,'whole after')
 for e in reversed(steps):
  a,b=e['removed'].encode(),e['inserted'].encode();i=e['offset'];need(pin(value)==e['after']and value[i:i+len(b)]==b,'full reverse input')
  value=value[:i]+a+value[i+len(b):];need(pin(value)==e['before'],'full reverse output')
 need(value==before,'whole before restored')
 return dict(schema='r54.page-stack.probe-binder.whole-inverse.v1',label=label,before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),steps=steps)
def functions(raw):
 text=raw.decode();return{n.name:ast.get_source_segment(text,n).encode()for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
def put(name,raw):
 if not isinstance(raw,bytes):raw=enc(raw)
 path=O/name;path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(raw)
 need(path.read_bytes()==raw,'complete output readback: '+name)

need(not O.exists(),'fresh local preparation only');O.mkdir()
k=json.loads((P/'FIXED_BINDINGS.json').read_bytes());manifest_raw=(P/'CONTROLS.json').read_bytes();manifest=json.loads(manifest_raw)
native_roles=['copy112-legacy','copy112-current','copy112-matching','fixed208-legacy','fixed208-current']
requests={};launches={};request_rows={};launch_rows={}
for role in native_roles:
 r=(P/'requests'/(role+'.unbound.json')).read_bytes();l=(P/'launches'/(role+'.unbound.json')).read_bytes()
 requests[role]=json.loads(r);launches[role]=json.loads(l)
 request_rows[role]=dict(path=k['root']+'/requests/'+role+'.unbound.json',**pin(r))
 launch_rows[role]=dict(path=k['root']+'/launches/'+role+'.unbound.json',**pin(l))
 need(requests[role]['ready']is False and requests[role]['reference']is None and launches[role]['stdin']==r.decode(),'only unbound input templates')
runner_raw=(P/'payload/RUN_PROBE.py').read_bytes()
fixed=dict(controls=dict(path=k['root']+'/CONTROLS.json',**pin(manifest_raw)),bindings=k,manifest=manifest,
 runner=pin(runner_raw),native_roles=native_roles,native_requests=request_rows,native_launches=launch_rows,
 requests=requests,launches=launches,output=OUT)
body=(W/'PAGE_STACK_PROBE_REFERENCE_BINDING_BODY.py').read_bytes()
anchor=b'from pathlib import Path\n';need(body.count(anchor)==1,'one factory imports boundary')
factory=body.replace(anchor,anchor+('FIXED=json.loads('+repr(enc(fixed).decode())+')\n').encode(),1)
ast.parse(factory);compile(factory,'BIND_PROBE_REFERENCES.py','exec')
fq=dict(schema='r54.page-stack.probe-reference-binding.v1',controls=fixed['controls'],references={'copy112-torch':None,'fixed208-torch':None},output=OUT)
derived=[role+suffix for role in native_roles for suffix in('.REQUEST.ready.json','.LAUNCH.ready.json')]+['COMPLETE_REFERENCE_BINDING.json','READY_WHOLE_INVERSES.json','HANDOFF.json']
before=(W/'native-original/native_binding_runner.txt').read_bytes();runner=before;steps=[]
runner=change(runner,"FACTORY_PIN={'bytes': 31702, 'sha256': 'e401dd4f0f6d46ce9915397ab361c746892a9bd72e70f9d67e3ccf8a189dbd06'}",'FACTORY_PIN='+repr(pin(factory)),'exact complete new pure factory source',steps)
runner=change(runner,"OUTPUT_ROOT='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-native-binding-actual-v1'",'OUTPUT_ROOT='+repr(OUT),'fresh exact binding output',steps)
runner=change(runner,"DERIVED_OUTPUTS=set(['COMPLETE_ACTUAL_REFERENCE_RELATIONS.json', 'COMPLETE_INPUT_READBACK.json', 'HANDOFF.json', 'NATIVE_REQUEST.ready.json', 'NATIVE_REQUEST_WHOLE_INVERSE.json'])",'DERIVED_OUTPUTS=set('+repr(derived)+')','closed complete thirteen byte products',steps)
runner=change(runner,"q['schema']=='r54.smallint-classify.actual-reference-native-binding.runner.v1'","q['schema']=='r54.page-stack.probe-reference-binding.runner.v1'",'new explicit source schema',steps)
start=runner.index(b" result=namespace['derive'](read,q['request'])\n");end=runner.index(b" phase='publish';out.mkdir(mode=0o700)",start)
new=b''' products=namespace['derive'](read,q['request'])
 need(type(products)is dict and set(products)==DERIVED_OUTPUTS and len(products)==13,'all thirteen full current reference/ready products')
 need(all(type(value)is bytes for value in products.values())and sum(map(len,products.values()))<=8<<20,'original complete8MiB pure-product bound')
 proof=json.loads(products['COMPLETE_REFERENCE_BINDING.json'])
 need(proof['status']=='PASS_COMPLETE_ORIGINAL_REFERENCE_READBACK_ONLY'and proof['full_original_validate_reference_used']is True
  and proof['no_worker_or_comparator_or_native_invoked']is True and proof['qualification']is None,'full original reference validator only, no inherited native qualification')
 native_roles=['copy112-legacy','copy112-current','copy112-matching','fixed208-legacy','fixed208-current']
 for role in native_roles:
  rq=json.loads(products[role+'.REQUEST.ready.json']);launch=json.loads(products[role+'.LAUNCH.ready.json'])
  need(rq['ready']is True and rq['role']==role and launch['stdin']==products[role+'.REQUEST.ready.json'].decode(),'same exact bound role and complete inline request')
  need(launch['timeout_seconds']==420 and launch['memory_max_bytes']==4<<30 and launch['nice']==19,'unchanged explicit native host resources')
'''
runner=change(runner,runner[start:end],new,'invoke exact original reference predicates and publish five ready roles',steps)
runner=change(runner,"schema='r54.smallint-classify.actual-reference-native-binding.actual.v1',status='PASS_ACTUAL_REFERENCE_ENDPOINT_BINDING_ONLY'","schema='r54.page-stack.probe-reference-binding.actual.v1',status='PASS_COMPLETE_PROBE_REFERENCE_BINDING_ONLY'",'new actual proof scope',steps)
runner=change(runner,"             original_cases=731,original_calls=2193,added_cases=1068,added_calls=3204,\n             numerical_inner_seconds=600,numerical_supervisor_seconds=610,Torch_executed=False,native_executed=False,", "             original_fixed208_cases=208,new_copy112_cases=112,native_roles=native_roles,\n             original_worker_seconds=330,original_comparator_seconds=30,original_native_replay_seconds=10,Torch_executed=False,native_executed=False,",'complete population and original worker boundaries',steps)
runner=change(runner," print(json.dumps(dict(status=report['status'],report=report_row,handoff=written['HANDOFF.json'],ready=written['NATIVE_REQUEST.ready.json'],reference_qualification=None,native_qualification=None),sort_keys=True),flush=True)", " print(json.dumps(dict(status=report['status'],report=report_row,handoff=written['HANDOFF.json'],ready_launches={role:written[role+'.LAUNCH.ready.json']for role in native_roles},reference_qualification=None,native_qualification=None),sort_keys=True),flush=True)",'complete five explicit launch handoff',steps)
runner=change(runner,"status='FAIL_ACTUAL_REFERENCE_ENDPOINT_BINDING'","status='FAIL_COMPLETE_PROBE_REFERENCE_BINDING'",'distinct actual failure identity',steps)
need(functions(runner)==functions(before),'all nine original physical/IO/audit helpers unchanged')
ast.parse(runner);compile(runner,'RUN_BIND_PROBE_REFERENCES.py','exec')
q=dict(schema='r54.page-stack.probe-reference-binding.runner.v1',factory=dict(**pin(factory),whole_utf8=factory.decode()),request=fq)
launch=dict(host='ai395',executable='/home/qq/.local/share/uv/python/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12',
 args=['-I','-S','-B','-c',runner.decode()],cwd=H,env={},stdin=enc(q).decode(),timeout_seconds=65,memory_max_bytes=2<<30,nice=19,
 idempotency_key='r54-page-stack-probe-reference-binding-1')
need(len(enc(q))<=262144,'unchanged whole runner stdin bound')
prefix=runner_raw[:runner_raw.index(b'q=json.load(sys.stdin);manifest_raw=')]
producer_functions=functions(prefix)
for name in('read','finish_watch','exact_request','validate_reference','read_installation','worker_argv'):
 need(name in producer_functions,'entire retained production function: '+name)
proof=dict(schema='r54.page-stack.probe-reference-full-producer-reuse.v1',whole_runner=pin(runner_raw),
 complete_executed_prefix=dict(**pin(prefix),whole_utf8=prefix.decode()),complete_functions={n:dict(**pin(b),whole_utf8=b.decode())for n,b in producer_functions.items()},
 only_reference_validation_called=True,production_worker_invocation_excluded=True,physical_read_bodies_identical=True,
 full_input_final_read_preserved=True,whole_immutable_installation_reader_unmodified=True,qualification=None)
for name,raw in{'BIND_PROBE_REFERENCES.py':factory,'PROBE_REFERENCE_BINDING_BODY.py':body,'FIXED_INPUTS.json':enc(fixed),
 'REQUEST.unbound.json':enc(fq),'RUNNER_REQUEST.unbound.json':enc(q),'LAUNCH.unbound.json':enc(launch),
 'RUN_BIND_PROBE_REFERENCES.py':runner,'ORIGINAL_BINDING_RUNNER.py':before,'RUNNER_WHOLE_INVERSE.json':enc(inverse(before,runner,'full original pure binding runner and resource constraints',steps)),
 'FACTORY_NEW_SOURCE_INVERSE.json':enc(inverse(b'',factory,'complete explicit new read-only binding factory; no source replacement')),
 'COMPLETE_ORIGINAL_PROBE_RUNNER.py':runner_raw,'COMPLETE_PRODUCER_REUSE.json':enc(proof),'PREPARE_PAGE_STACK_PROBE_REFERENCE_BINDER.py':Path(__file__).read_bytes()}.items():put(name,raw)
report=dict(schema='r54.page-stack.probe-reference-binding.prepared.v1',status='UNBOUND_AWAITING_TWO_GENUINE_REFERENCE_RESULTS',
 source_inputs=39,future_references={r:dict(path=k['roles'][r]['output']+'/REPORT.json',bytes=None,sha256=None)for r in('copy112-torch','fixed208-torch')},
    five_native_roles=native_roles,complete_native_population_by_role={r:112 if r.startswith('copy112')else 208 for r in native_roles},
 bounded_pure_resources=dict(cpu_seconds=30,alarm_seconds=60,outer_seconds=65,memory_bytes=2<<30,nice=19),
 retained_original_helper_functions={n:pin(b)for n,b in functions(before).items()},runner_whole_inverse_steps=len(steps),
 original_input_limit=262144,original_output_limit=8<<20,all_five_native_requests_unbound=True,
    full_original_reference_predicates_required_before_ready=True,all_executed_prefix_global_identities_except_wrapped_read_preserved=True,
 no_Torch_or_native_or_worker_or_comparator_execution=True,actual_reference_qualification=None,actual_native_qualification=None)
put('PREPARATION.json',report)
print(json.dumps(dict(directory=str(O),factory=pin(factory),runner=pin(runner),request=pin(enc(q)),launch=pin(enc(launch)),steps=len(steps),actual=None),sort_keys=True))
