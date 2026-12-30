"""Local source, guard and explicitly synthetic reference-boundary controls."""
import ast,copy,hashlib,json
from pathlib import Path
W=Path(__file__).resolve().parent
P=W/'page-stack-probe-reference-binding-prepared-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(ok,m):
 if not ok:raise AssertionError(m)
def functions(raw):
 text=raw.decode();return{n.name:ast.get_source_segment(text,n).encode()for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
def inverse(v):
 before=v['before']['whole_utf8'].encode();after=v['after']['whole_utf8'].encode();x=before
 for e in v['steps']:
  a,b=e['removed'].encode(),e['inserted'].encode();i=e['offset'];need(pin(x)==e['before']and x[i:i+len(a)]==a,'whole forward');x=x[:i]+b+x[i+len(a):];need(pin(x)==e['after'],'forward pin')
 need(x==after,'whole after')
 for e in reversed(v['steps']):
  a,b=e['removed'].encode(),e['inserted'].encode();i=e['offset'];need(pin(x)==e['after']and x[i:i+len(b)]==b,'whole reverse');x=x[:i]+a+x[i+len(b):];need(pin(x)==e['before'],'reverse pin')
 need(x==before,'whole before');return dict(before=pin(before),after=pin(after),steps=len(v['steps']))
def save(name,raw):
 if not isinstance(raw,bytes):raw=enc(raw)
 with(P/name).open('xb')as f:f.write(raw)
 need((P/name).read_bytes()==raw,'local full output')

factory=(P/'BIND_PROBE_REFERENCES.py').read_bytes();scope={'__name__':'local_factory_only'};exec(compile(factory,'local-factory','exec'),scope)
fixed=scope['FIXED'];request=json.loads((P/'REQUEST.unbound.json').read_bytes());read_calls=[]
try:scope['derive'](lambda row:read_calls.append(row),request)
except ValueError as e:unbound=dict(rejected=True,error=str(e),read_calls=read_calls)
else:raise AssertionError('unbound request accepted')
need(not read_calls,'unbound failure precedes all reads')
good=copy.deepcopy(request)
for role in good['references']:good['references'][role]=dict(path=fixed['bindings']['roles'][role]['output']+'/REPORT.json',bytes=1,sha256='1'*64)
need(scope['check_request'](good),'request shape control only')
request_negatives=[]
def reject_request(label,q):
 try:scope['check_request'](q)
 except ValueError as e:request_negatives.append(dict(label=label,input=q,error=str(e)));return
 raise AssertionError('request mutation accepted: '+label)
for label,key,value in(('schema','schema','wrong'),('output','output',fixed['output']+'-other'),('controls','controls',dict(fixed['controls'],sha256='0'*64))):
 q=copy.deepcopy(good);q[key]=value;reject_request(label,q)
q=copy.deepcopy(good);q['extra']=True;reject_request('extra_request_key',q)
q=copy.deepcopy(good);q['references'].pop('copy112-torch');reject_request('missing_reference_role',q)
q=copy.deepcopy(good);q['references']['extra']=None;reject_request('extra_reference_role',q)
for key,value in(('path','/different/REPORT.json'),('bytes',True),('bytes',0),('bytes',(16<<20)+1),('sha256','X'*64),('sha256','1'*63)):
 q=copy.deepcopy(good);q['references']['copy112-torch'][key]=value;reject_request('row_'+key+'_'+str(value)[:20],q)

runner=(P/'RUN_BIND_PROBE_REFERENCES.py').read_bytes();old=(P/'ORIGINAL_BINDING_RUNNER.py').read_bytes()
need(functions(runner)==functions(old),'all original IO/audit functions byte identical')
whole_inverses={n:inverse(json.loads((P/n).read_bytes()))for n in('RUNNER_WHOLE_INVERSE.json','FACTORY_NEW_SOURCE_INVERSE.json')}
launch=json.loads((P/'LAUNCH.unbound.json').read_bytes());rq=json.loads((P/'RUNNER_REQUEST.unbound.json').read_bytes())
need(launch['args']==['-I','-S','-B','-c',runner.decode()]and launch['stdin']==(P/'RUNNER_REQUEST.unbound.json').read_text(),'entire source and stdin in unbound launch')
need(launch['timeout_seconds']==65 and launch['memory_max_bytes']==2<<30 and launch['nice']==19 and launch['env']=={},'original pure outer profile')
need(rq['factory']==dict(**pin(factory),whole_utf8=factory.decode())and rq['request']==request,'whole fixed factory and unbound request')
for line in(b'resource.setrlimit(resource.RLIMIT_CPU,(30,30))',b'resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30))',b'signal.alarm(60)',b'raw_request=sys.stdin.buffer.read(262145)',b'sum(map(len,products.values()))<=8<<20'):
 need(line in runner,'entire original resource/input/output limit retained')

production=(P/'COMPLETE_ORIGINAL_PROBE_RUNNER.py').read_bytes();marker=b'q=json.load(sys.stdin);manifest_raw='
prefix=production[:production.index(marker)];doc=json.loads((P/'COMPLETE_PRODUCER_REUSE.json').read_bytes())
need(doc['complete_executed_prefix']['whole_utf8'].encode()==prefix,'whole exact original prefix')
for n,b in functions(prefix).items():need(doc['complete_functions'][n]['whole_utf8'].encode()==b,'entire original function '+n)
ns={'__name__':'synthetic_reference_boundary_only','__file__':fixed['bindings']['root']+'/payload/RUN_PROBE.py'}
exec(compile(prefix,ns['__file__'],'exec'),ns)
need(ns['K']==fixed['bindings'],'original fixed data')
prefix_ids=dict(ns)
reference_controls=[]
def fixture(family):
 refrole=family+'-torch';nativerole=family+'-current';role=fixed['bindings']['roles'][nativerole]
 base=Path(fixed['bindings']['roles'][refrole]['output']);payload=Path(fixed['bindings']['root'])/'payload';cold=fixed['bindings']['endpoints']['current']['cold']
 count=fixed['bindings']['populations'][family]
 actual=dict(backend='torch',torch_version='2.15.0+cpu',torch_git='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',torch_cpu='AVX512',threads=1,observed=count,
  cases=[dict(id='synthetic-'+str(i),status='PASS_OBSERVATION',outcome=dict(kind='observed'))for i in range(count)])
 proc=dict(argv=ns['worker_argv'](payload,fixed['bindings']['roles'][refrole],base,cold,cold['candidate']+'/client14'),env=ns['CHILD_ENV'],exit_code=0,stdout_EOF=True,stderr_EOF=True,timed_out=False)
 ph={name:'1'for name in ns['F']};inputs={str(base/'synthetic-input'):{**pin(b'input\n'),'physical':ph}}
 record=dict(status='PASS_GENUINE_REFERENCE_OBSERVATION',role=refrole,case_count=count,backend='torch',controls=fixed['controls'],original_worker_timeout_seconds=330)
 return dict(family=family,refrole=refrole,nativerole=nativerole,base=str(base),role=role,actual=actual,process=proc,record=record,inputs=inputs,stderr='',bad_physical=False,bad_output=False)
def exercise(label,family='copy112',edit=None,expected_pass=False):
 f=fixture(family)
 if edit:edit(f)
 base=Path(f['base']);data={}
 def item(name,b):
  path=str(base/name);data[path]=b;return dict(path=path,**pin(b))
 f['process']['stdout']=item('stdout.bin',b'synthetic only\n');f['process']['stderr']=item('stderr.bin',f['stderr'].encode())
 f['record']['process']=item('PROCESS.json',enc(f['process']))
 f['record']['actual']=item('actual/REPORT.json',enc(f['actual']))
 f['record']['inputs']=item('ALL_INPUTS.json',enc(f['inputs']))
 outrow=item('synthetic-output',b'output\n');inventory={outrow['path']:{k:outrow[k]for k in('bytes','sha256')}}
 f['record']['output_inventory']=item('COMPLETE_OUTPUT_INVENTORY.json',enc(inventory))
 item('synthetic-input',b'input\n')
 reference=item('REPORT.json',enc(f['record']))
 if f['bad_output']:data[outrow['path']]=b'corrupt\n'
 watch={};trace=[];cuts=[]
 def read(path,expected=None):
  path=str(path)
  if path not in data:raise FileNotFoundError(path)
  raw=data[path]
  if expected and pin(raw)!={k:expected[k]for k in('bytes','sha256')}:raise ValueError('synthetic exact whole pin mismatch')
  physical={name:'2'if f['bad_physical']and path.endswith('synthetic-input')else'1'for name in ns['F']}
  watch[path]=dict(**pin(raw),physical=physical);trace.append(path);return raw
 def installation_cut(payload,actual,report):cuts.append('installation lower boundary');return dict(synthetic_lower_boundary=True)
 ns['read']=read;ns['read_installation']=installation_cut;ns['watch']=watch
 q=copy.deepcopy(fixed['requests'][f['nativerole']]);q['ready']=True;q['reference']=reference;ns['q']=q
 try:
  result=ns['validate_reference'](Path(fixed['bindings']['root'])/'payload',reference,f['role']);passed=True;error=None
 except Exception as e:passed=False;error=dict(type=type(e).__name__,message=str(e))
 need(passed is expected_pass,'unexpected synthetic boundary result: '+label)
 reference_controls.append(dict(label=label,expected_pass=expected_pass,passed=passed,error=error,all_fixture_bytes={p:dict(**pin(b),whole_utf8=b.decode())for p,b in data.items()},trace=trace,lower_boundary_cuts=cuts,real_reference_qualification=None))
exercise('copy112_all_metadata_gates',expected_pass=True);exercise('fixed208_all_metadata_gates','fixed208',expected_pass=True)
for key,value in(('status','FAIL'),('role','fixed208-torch'),('case_count',111),('backend','native'),('original_worker_timeout_seconds',331)):
 exercise('record_'+key,edit=lambda f,k=key,v=value:f['record'].__setitem__(k,v))
exercise('record_controls',edit=lambda f:f['record'].__setitem__('controls',dict(fixed['controls'],sha256='0'*64)))
for key,value in(('exit_code',1),('stdout_EOF',False),('stderr_EOF',False),('timed_out',True),('env',{'PATH':'wrong'})):
 exercise('process_'+key,edit=lambda f,k=key,v=value:f['process'].__setitem__(k,v))
exercise('actual_argv',edit=lambda f:f['process']['argv'].__setitem__(0,'/wrong/python'))
exercise('actual_stderr',edit=lambda f:f.__setitem__('stderr','error'))
for key,value in(('backend','native'),('torch_version','2.14.0'),('torch_git','0'*40),('torch_cpu','AVX2'),('threads',2),('observed',111)):
 exercise('actual_'+key,edit=lambda f,k=key,v=value:f['actual'].__setitem__(k,v))
exercise('missing_case',edit=lambda f:f['actual']['cases'].pop())
exercise('reference_exception',edit=lambda f:f['actual']['cases'][0]['outcome'].__setitem__('kind','error'))
exercise('physical_identity_changed',edit=lambda f:f.__setitem__('bad_physical',True))
exercise('whole_output_changed',edit=lambda f:f.__setitem__('bad_output',True))
need(all(ns[n]is v for n,v in prefix_ids.items()if n not in('read','read_installation','watch')),'all non-cut prefix globals preserve identity')

guard_ns={'out':Path('/tmp/synthetic-pure-binder-output'),'phase':'derive','os':__import__('os'),'pathlib':__import__('pathlib'),'need':scope['need']}
for n in('allowed_path','audit'):exec(compile(functions(old)[n],'original-pure-guard','exec'),guard_ns)
guard=[]
for event,args in(('subprocess.Popen',()),('os.fork',()),('os.system',()),('socket.connect',()),('import',('torch',)),('open',('/tmp/forbidden','wb',0))):
 try:guard_ns['audit'](event,args)
 except ValueError as e:guard.append(dict(event=event,rejected=True,error=str(e)));continue
 raise AssertionError('pure guard accepted '+event)
detail=dict(schema='r54.page-stack.probe-reference-binding.synthetic-controls.v1',request_gate_controls=request_negatives,
 original_reference_boundary_controls=reference_controls,original_pure_guard_controls=guard,
 fixture_scope='synthetic parser/branch controls only; installation boundary deliberately cut; no actual reference, Torch, H or native execution')
save('COMPLETE_SYNTHETIC_CONTROLS.json',detail)
summary=dict(schema='r54.page-stack.probe-reference-binding.local-review.v1',status='PASS_LOCAL_CONTROL_TESTS_ONLY',unbound_rejected_before_read=unbound,
 request_gate_positive=1,request_gate_negatives=len(request_negatives),original_reference_metadata_positive=2,
 original_reference_metadata_negatives=len(reference_controls)-2,original_pure_guard_rejections=len(guard),complete_controls=pin(enc(detail)),
 complete_original_production_prefix=pin(prefix),full_production_function_count=len(functions(prefix)),all_nine_pure_helpers_identical=True,
 complete_whole_inverses=whole_inverses,only_declared_cut_globals_changed_in_synthetic_tests=True,
 original30CPU_60alarm_65outer_2GiB=True,original_8MiB_output_and_262144_input_bounds=True,
 full_actual_derive_executed=False,H_executed=False,Torch_executed=False,native_executed=False,qualification=None)
save('LOCAL_CONTROL_REPORT.json',summary);save('CHECK_PAGE_STACK_PROBE_REFERENCE_BINDER.py',Path(__file__).read_bytes())
print(json.dumps(dict(report=pin(enc(summary)),complete_controls=pin(enc(detail)),metadata_controls=len(reference_controls),request_negatives=len(request_negatives),actual=None),sort_keys=True))
