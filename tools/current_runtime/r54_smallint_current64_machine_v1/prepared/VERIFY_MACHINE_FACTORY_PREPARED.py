"""Pure local checks. No genuine actual65 or machine pass is fabricated."""
import ast,copy,hashlib,json,pathlib,resource,signal,subprocess,sys,tempfile,time,types
ROOT=pathlib.Path(__file__).resolve().parent;P=ROOT/'prepared-final';I=ROOT/'inputs'
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(120)
started=time.monotonic();cpu=time.process_time()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def write(n,b):
 b=b if type(b)is bytes else enc(b)
 with (P/n).open('xb')as f:f.write(b)
 assert(P/n).read_bytes()==b
 return dict(path=str(P/n),**pin(b))
raw=(P/'MACHINE_BINDING_FACTORY.py').read_bytes();F=types.ModuleType('prepared_machine_factory');F.__file__=str(P/'MACHINE_BINDING_FACTORY.py');exec(compile(raw,F.__file__,'exec'),F.__dict__)
template=(P/'CURRENT_MACHINE_READBACK.unbound.py').read_bytes();original=(I/'ORIGINAL_MACHINE_READBACK.py').read_bytes();previous=(I/'CURRENT_MACHINE_READBACK.original.py').read_bytes()
adapt=F.parse((P/'MACHINE_ADAPTATION.unbound.json').read_bytes());direct=F.parse((P/'MACHINE_DIRECT_INVERSE.unbound.json').read_bytes())
F.replay_adaptation(original,template,adapt);assert len(adapt['replacements'])==37 and len(direct['edits'])==7
F.source_inverse(previous,template,direct['edits'],direct['schema'])
for b in(template,raw,(I/'CURRENT_READONLY_MACHINE_BINDING.original.py').read_bytes()):ast.parse(b);compile(b,'<pure-ast>','exec')
assert b'CURRENT_NATIVE = None\n'in template
inspector=(I/'ORIGINAL_INSPECTOR.py').read_bytes();assert pin(inspector)==dict(bytes=4962,sha256='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92')
old_q=F.parse((I/'MACHINE_REQUEST.original.json').read_bytes());cold=F.parse((I/'COLD_REQUEST.ready.json').read_bytes())
assert old_q['limits']==cold['limits']and len(cold['limits'])==14 and cold['limits']['image_bytes']==16777216
q=copy.deepcopy(old_q);q.update(ready=False,schema='r54.smallint-classify.h-original65-all64-diagnostic-machine-request.v1',source_index=cold['source_index'],native=None,expected_source_counts=cold['expected_source_counts'],readback_controller=dict(path=F.CONTROL+'/CURRENT_MACHINE_READBACK.py',**pin(template)))
q.pop('source_relation_compaction');qrow=dict(path=F.CONTROL+'/REQUEST.unbound.json',**pin(enc(q)))
old_ro=(I/'CURRENT_READONLY_MACHINE_BINDING.original.py').read_bytes()
ro,request,ri=F.make_readonly(old_ro,template,qrow,q,37)
assert len(ri['edits'])==5 and request['actual_report']is request['actual_proof']is request['native']is None
F.source_inverse(old_ro,ro,ri['edits'],ri['schema'])
R=types.ModuleType('prepared_readonly');exec(compile(ro,'<readonly-unbound>','exec'),R.__dict__)
reads=[]
def no_read(row):reads.append(row);raise RuntimeError('unexpected external read')
try:R.verify_machine_only(no_read,request)
except AssertionError as e:assert str(e)=='genuine current machine execution must first bind this template'
else:raise AssertionError('unbound readonly accepted')
assert reads==[]
blocks=[]
for s in R.SPANS:
 b=template[s['start']:s['end']];assert pin(b)==F.ident(s);blocks.append(b)
body=b'def replay_complete_machine():\n'+b''.join(blocks)+b'    return I, M, groups, proof, actual, source_summary, stack\n';ast.parse(body)
prefix=template[:R.PREFIX['bytes']];assert pin(prefix)==R.PREFIX
namespace={};exec(compile(prefix,'<prefix-only>','exec'),namespace)
assert namespace['CURRENT_NATIVE']is None and namespace['SMALLINT_COLD_REQUEST']==cold
assert b'namespace["R"]["units_decoded"]==64'in ro and b'per_function_path_bytes'in inspector
old_body=old_ro[old_ro.index(b'def verify_machine_only(read,request):\n'):]
new_body=ro[ro.index(b'def verify_machine_only(read,request):\n'):]
assert old_body.replace(b'len(adaptation["replacements"])==30',b'len(adaptation["replacements"])==37',1).replace(b'r54.c8fd.readonly-original65-machine-fact.v1',b'r54.smallint-classify.readonly-original65-machine-fact.v1',1)==new_body
controls=[]
def reject(name,fn,fragment):
 try:fn()
 except (AssertionError,KeyError,TypeError,ValueError)as e:
  assert fragment in str(e),(name,type(e).__name__,str(e));controls.append(dict(name=name,rejected=True,error_type=type(e).__name__,message=str(e)))
 else:raise AssertionError('accepted mutant '+name)
packet=F.parse((P/'FACTORY_REQUEST.unbound.json').read_bytes())
reject('unbound-factory',lambda:F.derive(no_read,packet),'genuine original65')
for value in(None,False,0,1,'true'):
 bad=copy.deepcopy(packet);bad['ready']=value
 reject('not-exact-true-'+repr(value),lambda:F.derive(no_read,bad),'genuine original65')
bad=copy.deepcopy(packet);bad['schema']='old-source';reject('wrong-factory-scope',lambda:F.derive(no_read,bad),'explicit smallint')
bad=copy.deepcopy(packet);bad['ready']=True;bad['actual_cold']={};bad['assets']['legacy_controller']['bytes']+=1
reject('wrong-fixed-source',lambda:F.derive(no_read,bad),'all fixed factory inputs')
bad=copy.deepcopy(packet);bad['ready']=True;bad['actual_cold']={};reject('missing-actual-records',lambda:F.derive(no_read,bad),'exact actual original65')
assert reads==[]
base=dict(path='/absolute/fixed',bytes=1,sha256='0'*64)
for name,key,value in[('relative','path','relative'),('parent-traversal','path','/a/../b'),('boolean-bytes','bytes',True),('float-bytes','bytes',1.0),('negative-bytes','bytes',-1),('bad-sha','sha256','0'*63),('uppercase-sha','sha256','A'*64)]:
 bad=dict(base);bad[key]=value;reject(name,lambda:F.exact_row(bad),'exact whole artifact row')
bad=dict(base);bad['extra']=1;reject('extra-row-field',lambda:F.exact_row(bad),'exact whole artifact row')
reject('wrong-fixed-path',lambda:F.exact_row(base,'/another/fixed'),'one fixed artifact path')
bad=copy.deepcopy(adapt);bad['after']['bytes']+=1;reject('wrong-entire-current-pin',lambda:F.replay_adaptation(original,template,bad),'complete machine adaptation endpoints')
bad=copy.deepcopy(adapt);bad['before']['bytes']+=1;reject('wrong-entire-original-pin',lambda:F.replay_adaptation(original,template,bad),'complete machine adaptation endpoints')
bad=copy.deepcopy(adapt);bad['replacements'].pop();reject('drop-full-edit',lambda:F.replay_adaptation(original,template,bad),'all machine bytes forward')
bad=copy.deepcopy(adapt);bad['preserved_blocks'][2]['identity']['bytes']+=1;reject('wrong-machine-computation-pin',lambda:F.replay_adaptation(original,template,bad),'unchanged complete original machine algorithm')
bad=copy.deepcopy(adapt);bad['preserved_blocks'].pop();reject('drop-original-machine-block',lambda:F.replay_adaptation(original,template,bad),'four complete original machine algorithms')
mi=F.metadata_inverse((I/'MACHINE_REQUEST.original.json').read_bytes(),enc(q),'pure.template.request.inverse.v1')
assert mi['complete_leaf_forward_and_reverse']is True
entrypoint_checks=[]
with tempfile.TemporaryDirectory(prefix='smallint-machine-unbound-')as temporary:
 for name,p in [('false',dict(q)),('true-native-null',dict(q,ready=True)),('old-native-spelling',dict(q,ready=True,native=old_q['native']))]:
  p['output']=temporary+'/'+name
  process=subprocess.run([sys.executable,'-I','-S','-B','-c',template.decode()],input=enc(p),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10,check=False)
  assert process.returncode==1 and not process.stdout and b'genuine smallint original65 must first bind this machine request'in process.stderr
  assert not pathlib.Path(p['output']).exists()
  entrypoint_checks.append(dict(name=name,exit_code=process.returncode,stdout=pin(process.stdout),stderr_utf8=process.stderr.decode(),output_created=False))
outrows=[write('CURRENT_READONLY_MACHINE_BINDING.unbound.py',ro),write('READONLY_REQUEST.unbound.json',request),write('READONLY_WHOLE_INVERSE.unbound.json',ri),write('REQUEST.unbound.json',q),write('REQUEST_WHOLE_INVERSE.unbound.json',mi)]
report=dict(schema='r54.smallint-classify.machine-factory-prepared.local-pure-check.v1',status='PASS_UNBOUND_FACTORY_AND_ORIGINAL_MACHINE_ALGORITHMS_ONLY',
 factory=pin(raw),controller=pin(template),original=pin(original),previous=pin(previous),whole_machine_steps=37,direct_source_steps=7,readonly_steps=5,
 four_original_computation_blocks=adapt['preserved_blocks'],all14_limits=cold['limits'],original_inspector=pin(inspector),
 all_original_machine_algorithms_retained=True,readonly_verifier_body_only_count_and_scope_changed=True,readonly_spans=R.SPANS,
 original64_population=64,complete_call_matrix_and_all_function_stack_paths_retained=True,negative_controls=controls,negative_count=len(controls),
 three_unbound_entrypoint_failures=entrypoint_checks,no_external_reads_during_unbound_rejection=True,outputs=outrows,
 elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
 resource=dict(cpu_seconds=60,alarm_seconds=120,memory_max_bytes=536870912),actual65=None,actual_machine=None,
 H_process_started=False,compiler_executed=False,linker_executed=False,native_executed=False,full_SOURCE_admission=None,numerical_qualification=None)
rp=write('LOCAL_PURE_CHECK.json',report);print(json.dumps(dict(status=report['status'],report=rp,negative_controls=len(controls),elapsed_seconds=report['elapsed_seconds']),sort_keys=True))
