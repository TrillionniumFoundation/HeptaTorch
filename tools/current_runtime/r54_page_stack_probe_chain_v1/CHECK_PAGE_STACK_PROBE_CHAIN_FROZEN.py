import ast,base64,copy,hashlib,json,os,pathlib,struct,subprocess,sys,types,zlib
from pathlib import Path

O=Path('/tmp/heptatorch-page-stack-probe-chain-prepared-v1')
T=Path('/tmp/heptatorch-page-stack-probe-chain-local-check-v1');T.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(c,m):
 if not c:raise ValueError(m)
def functions(raw):
 lines=raw.decode().splitlines(keepends=True)
 return{n.name:''.join(lines[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}

controller=(O/'INSTALL_PROBES.py').read_bytes();f=functions(controller)
q=json.loads((O/'INSTALL_REQUEST.json').read_bytes())
scope=dict(ast=ast,base64=base64,hashlib=hashlib,json=json,pathlib=pathlib,zlib=zlib,Path=Path,need=need,pin=pin,enc=enc,OUTPUT_ROOT=q['root'])
for name in('inverse_whole','payload'):exec(compile(f[name],'<exact-install-'+name+'>','exec'),scope)
verified=scope['payload'](q);files,manifest,syntax,inverses=verified
assert len(files)==56 and len(manifest['files'])==39 and len(syntax)>=20
assert files['payload/RUN_PROBE.py']==(O/'payload/RUN_PROBE.py').read_bytes()
decoded=zlib.decompress(base64.b64decode(q['package']['data_base64']));data=json.loads(decoded)
def repack(value):
 r=copy.deepcopy(q);raw=enc(value);c=zlib.compress(raw,9)
 r['package']=dict(compressed=pin(c),decoded=pin(raw),data_base64=base64.b64encode(c).decode());return r
def set_file(data,name,value):
 raw=value if isinstance(value,bytes)else enc(value);data['files'][name]=dict(**pin(raw),whole_utf8=raw.decode())
negatives=[]
def reject(name,value):
 try:scope['payload'](value)
 except Exception as e:negatives.append(dict(name=name,rejected=True,error_type=type(e).__name__,error=str(e)));return
 raise AssertionError('not rejected: '+name)

r=copy.deepcopy(q);r['root']+='/other';reject('other_output_root',r)
r=copy.deepcopy(q);r['unexpected']=1;reject('extra_request_field',r)
r=copy.deepcopy(q);r['controller_resources']['outer_seconds']=36;reject('changed_original_install_budget',r)
r=copy.deepcopy(q);r['package']['compressed']['sha256']='0'*64;reject('wrong_compressed_pin',r)
r=copy.deepcopy(q);r['package']['decoded']['bytes']+=1;reject('wrong_full_decoded_size',r)
for label,tail in [('trailing',b'x'),('concatenated',zlib.compress(b'{}'))]:
 r=copy.deepcopy(q);c=base64.b64decode(r['package']['data_base64'])+tail;r['package']['compressed']=pin(c);r['package']['data_base64']=base64.b64encode(c).decode();reject(label+'_compressed_stream',r)
for label,raw in [('trailing_JSON',decoded+b'\n'),('duplicate_key',decoded.replace(b'"schema":',b'"schema": "extra", "schema":',1))]:
 r=copy.deepcopy(q);c=zlib.compress(raw);r['package']=dict(compressed=pin(c),decoded=pin(raw),data_base64=base64.b64encode(c).decode());reject(label,r)
for name in('../escape','/absolute','a//empty','REPORT.json'):
 d=copy.deepcopy(data);d['files'][name]=dict(**pin(b'x'),whole_utf8='x');reject('forbidden_path_'+name,repack(d))
d=copy.deepcopy(data);d['files']['payload/COPY112_WORKER.py']['sha256']='0'*64;reject('wrong_complete_worker_pin',repack(d))
d=copy.deepcopy(data);d['manifest']['files'].pop('COPY112_WORKER.py');set_file(d,'CONTROLS.json',d['manifest']);reject('missing_manifest_member',repack(d))
d=copy.deepcopy(data);d['runner_inverse']['steps'][0]['offset']+=1;reject('wrong_whole_inverse_range',repack(d))
d=copy.deepcopy(data);d['runner_inverse']['after']['sha256']='0'*64;reject('wrong_whole_inverse_after_pin',repack(d))
for name,key,value in [('native_premature_ready','ready',True),('native_fake_reference','reference',{'path':'/fake','bytes':1,'sha256':'0'*64})]:
 d=copy.deepcopy(data);n='requests/copy112-current.unbound.json';v=json.loads(d['files'][n]['whole_utf8']);v[key]=value;set_file(d,n,v);reject(name,repack(d))
for name,key,value in [('wrong_worker_timeout','timeout_seconds',421),('wrong_worker_memory','memory_max_bytes',1<<30),('wrong_argv','args',['-c','pass']),('CPU_quota','cpu_quota_percent',50)]:
 d=copy.deepcopy(data);n='launches/fixed208-torch.ready.json';v=json.loads(d['files'][n]['whole_utf8']);v[key]=value;set_file(d,n,v);reject(name,repack(d))

# Compare every original/new helper body and all source-wide inverse steps.
body_checks={}
old=(O/'RUNNER.original.py').read_bytes();new=files['payload/RUN_PROBE.py']
old_functions,new_functions=functions(old),functions(new)
for name in('pin','enc','read','put','tree','finish_watch'):
 assert old_functions[name]==new_functions[name];body_checks[name]=pin(old_functions[name])
for name,raw in files.items():
 if name.endswith('WHOLE_INVERSE.json'):scope['inverse_whole'](json.loads(raw))
scope['inverse_whole'](json.loads((O/'RUNNER_WHOLE_INVERSE.json').read_bytes()))
scope['inverse_whole'](json.loads((O/'INSTALLER_WHOLE_INVERSE.json').read_bytes()))
original_fixed=functions(files['payload/FIXED208_WORKER.original.py']);current_fixed=functions(files['payload/FIXED208_WORKER.py'])
assert original_fixed==current_fixed
assert files['payload/FIXED208_COMPARE.py']==Path('numeric-recovery-v2/hardswish-original/compare.py').read_bytes()
assert len(json.loads(files['payload/FIXED208_PLAN.json'])['cases'])==208
assert len(json.loads(files['payload/COPY112_PLAN.json'])['cases'])==112

# Pure control tests use labelled synthetic observations, never reference evidence.
comparison_results=[]
def fixture(family,policy='current'):
 plan=json.loads(files['payload/'+family.upper()+'_PLAN.json']);rows=[];actual=[]
 for case in plan['cases']:
  r=dict(id=case['id'],status='PASS_OBSERVATION',outcome=dict(kind='observed',observation=dict(words=[0,1<<63,(1<<63)+1,(1<<64)-1],
   identity=True,error={'type':'RuntimeError','message':'fixed'},shape=[1],stride=[1])),warnings=[])
  rows.append(r);a=copy.deepcopy(r);a.update(ownership=dict(only_descriptor_pages_remain=True),replay=dict(all_wire_bytes_equal=True))
  if family=='copy112':
   owner=dict(sha256='a'*64,length=100,pointer=77)
   a['raw_version_refusals']=[dict(version=v,status=7,all_owner_bytes_and_pointer_unchanged=True,owner_before=owner,owner_after=copy.deepcopy(owner))for v in case['rejected_versions']]if policy=='current'else[]
   a['public_copy_wire']=dict(actual_copy_call_verified=True)
  actual.append(a)
 ref=dict(backend='torch',observed=len(rows),cases=rows,torch_cpu='AVX512',threads=1,
  immutable_installation=dict(status='PASS_FULL_IMMUTABLE_INSTALLATION_BEFORE_AFTER'))
 native=dict(backend='native',observed=len(rows),cases=actual,entry_policy=policy)
 return plan,ref,native
def compare(label,family,mutate=None,policy='current',expect=True):
 plan,ref,act=fixture(family,policy)
 if mutate:mutate(ref,act)
 d=T/label;d.mkdir();
 for n,v in(('plan',plan),('reference',ref),('actual',act)):(d/(n+'.json')).write_bytes(enc(v))
 argv=[sys.executable,'-I','-S','-B',str(O/'payload'/(family.upper()+'_COMPARE.py')),'--reference',str(d/'reference.json'),
  '--actual',str(d/'actual.json'),'--plan',str(d/'plan.json'),'--output',str(d/'comparison.json')]
 p=subprocess.run(argv,capture_output=True,timeout=30);passed=p.returncode==0
 assert passed is expect,(label,p.returncode,p.stderr.decode())
 comparison_results.append(dict(label=label,expected_pass=expect,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),
  comparison=pin((d/'comparison.json').read_bytes())if(d/'comparison.json').exists()else None))
compare('fixed208_equal','fixed208');compare('copy112_current_equal','copy112');compare('copy112_legacy_equal','copy112',policy='legacy')
for family in('fixed208','copy112'):
 compare(family+'_u64_no_rounding',family,lambda r,a:a['cases'][0]['outcome']['observation']['words'].__setitem__(2,(1<<63)+2),expect=False)
 compare(family+'_signed_zero_bit',family,lambda r,a:a['cases'][0]['outcome']['observation']['words'].__setitem__(1,0),expect=False)
 compare(family+'_error_message',family,lambda r,a:a['cases'][0]['outcome']['observation']['error'].__setitem__('message','changed'),expect=False)
 compare(family+'_full_Owner',family,lambda r,a:a['cases'][0]['ownership'].__setitem__('only_descriptor_pages_remain',False),expect=False)
 compare(family+'_wire_replay',family,lambda r,a:a['cases'][0]['replay'].__setitem__('all_wire_bytes_equal',False),expect=False)
compare('copy112_wrong_status7','copy112',lambda r,a:a['cases'][0]['raw_version_refusals'][0].__setitem__('status',9),expect=False)
compare('copy112_wrong_owner_pointer','copy112',lambda r,a:a['cases'][0]['raw_version_refusals'][0]['owner_after'].__setitem__('pointer',78),expect=False)
compare('copy112_wrong_CPU','copy112',lambda r,a:r.__setitem__('torch_cpu','AVX2'),expect=False)
compare('copy112_missing_wire','copy112',lambda r,a:a['cases'][0]['public_copy_wire'].__setitem__('actual_copy_call_verified',False),expect=False)

result=dict(schema='r54.copy-phase64.probe-local-controls.v1',status='PASS_LOCAL_CONTROL_TESTS_ONLY',
 complete_payload=pin(decoded),payload_files=len(manifest['files']),installed_files=len(files),python_AST=len(syntax),
 pure_payload_positive=1,pure_payload_negatives=negatives,whole_inverse_count=inverses,
 reused_original_helpers=body_checks,all_original_fixed208_function_bodies_equal=True,
 original208_comparator_whole_equal=True,synthetic_comparator_controls=comparison_results,
 actual_Torch_executed=False,actual_native_executed=False,H_executed=False,
 genuine_reference_qualification=None,numerical_qualification=None)
(O/'LOCAL_CONTROL_CHECK.json').write_bytes(enc(result));print(json.dumps(dict(report=pin(enc(result)),negative_controls=len(negatives),comparator_controls=len(comparison_results),qualification=None),sort_keys=True))
