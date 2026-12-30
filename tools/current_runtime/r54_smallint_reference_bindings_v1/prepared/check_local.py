"""Whole-byte and actual-small-receipt checks; no full derive, H, Torch or native."""
import ast,copy,hashlib,json,pathlib,zlib
R=pathlib.Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
source=(R/'BIND_GENUINE_REFERENCE_ENVIRONMENT.py').read_bytes();N={'__name__':'local_pure_binding_check'}
exec(compile(source,'complete-pure-binding-factory','exec'),N)
K=N['K'];q=json.loads((R/'BINDING_REQUEST.ready.json').read_bytes());report=json.loads((R/'ENVIRONMENT_ACTUAL_REPORT.json').read_bytes())
results=[]
def yes(name,fn):
 value=fn();results.append(dict(name=name,expected='accept',result=value));return value
def no(name,fn):
 try:fn()
 except (ValueError,KeyError,AssertionError,TypeError,zlib.error) as e:results.append(dict(name=name,expected='reject',exception=type(e).__name__,message=str(e)))
 else:raise AssertionError('unexpected acceptance: '+name)
mapping={K['environment_fixed']['output']+'/CONTROLLER.py':(R/'ENVIRONMENT_CONTROLLER.py').read_bytes(),
         K['environment_fixed']['output']+'/REQUEST.raw.json':(R/'ENVIRONMENT_REQUEST.json').read_bytes()}
reads=[]
def small_read(row):
 raw=mapping[row['path']];assert pin(raw)=={k:row[k] for k in ('bytes','sha256')};reads.append(row);return raw
value=yes('full real frozen environment launch terminal stream relation',lambda:N['actual_receipts'](small_read,report,q['environment_report'],q['environment_receipts']))
assert value['job_id']=='1a2c6478f1a-49c7-20008' and value['qualification'] is None
unbound=json.loads((R/'BINDING_REQUEST.unbound.json').read_bytes())
no('unbound actual environment',lambda:N['derive'](lambda row:(_ for _ in ()).throw(AssertionError('must fail before reading')),unbound))
bad=copy.deepcopy(q);bad['environment_report']['sha256']='0'*64
no('different actual environment report',lambda:N['derive'](lambda row:(_ for _ in ()).throw(AssertionError('must fail before reading')),bad))
old_pins=copy.deepcopy(K['actual_receipt_pins'])
def mutation(role,mutate):
 values=copy.deepcopy(q['environment_receipts']);obj=json.loads(values[role]['whole_utf8']);mutate(obj);raw=enc(obj)
 values[role]=dict(pin(raw),whole_utf8=raw.decode());K['actual_receipt_pins'][role]=pin(raw)
 try:N['actual_receipts'](small_read,report,q['environment_report'],values)
 finally:K['actual_receipt_pins']=copy.deepcopy(old_pins)
for role,name,mut in [
 ('start','reused launch',lambda x:x.__setitem__('reused',True)),
 ('start','wrong controller argv',lambda x:x['job']['args'].__setitem__(4,x['job']['args'][4]+'\n')),
 ('start','changed environment',lambda x:x['job'].__setitem__('env_keys',['PYTHONPATH'])),
 ('start','old output key',lambda x:x['job'].__setitem__('idempotency_key','r54-smallint-classify-fresh-reference-environment-v2')),
 ('status','failed job',lambda x:x.__setitem__('exit_code',1)),
 ('status','timeout',lambda x:x.__setitem__('timed_out',True)),
 ('status','non-durable output',lambda x:x.__setitem__('output_durable',False)),
 ('status','unfinished output',lambda x:x.__setitem__('output_complete',False)),
 ('status','wrong actual job',lambda x:x.__setitem__('job_id','another-job')),
 ('streams','missing EOF',lambda x:x['stdout'].__setitem__('eof',False)),
 ('streams','truncated stdout',lambda x:x['stdout'].__setitem__('next_offset',1)),
 ('streams','different decoded text',lambda x:x['stdout'].__setitem__('text','other'))]:
 no('rebound actual-receipt semantic mutation: '+name,lambda r=role,m=mut:mutation(r,m))
fixture=enc(dict(integer=(1<<64)-1,text='完整',values=[0,True,None]));packed=zlib.compress(fixture,9)
descriptor=dict(encoding='zlib',complete_roundtrip=True,decoded=pin(fixture))
yes('complete zlib SHA EOF and exact u64 fixture',lambda:dict(decoded=N['compressed'](packed,descriptor)[1],fixture_only=True))
for name,data in [('trailing bytes',packed+b'x'),('truncated stream',packed[:-1]),('bad stream',packed[:-1]+bytes([packed[-1]^1]))]:
 no('compressed '+name,lambda b=data:N['compressed'](b,descriptor))
wrong=copy.deepcopy(descriptor);wrong['decoded']['sha256']='0'*64
no('compressed decoded full SHA',lambda:N['compressed'](packed,wrong))
installation=json.loads((R/'COMPARISON_INSTALLATION.json').read_bytes())
template=(R/'REFERENCE_REQUESTS.unbound.json').read_bytes();native=(R/'NATIVE_REQUEST.unbound.json').read_bytes()
small={K['original_reference_template']['path']:template,K['native_template']['path']:native}
def templates(row):
 raw=small[row['path']];assert pin(raw)=={k:row[k] for k in ('bytes','sha256')};return raw
products,rows,ready,emit=N['request_products'](templates,report,installation)
assert len(products)==5 and products['NATIVE_REQUEST.awaiting_references.json']==native
bound=json.loads(products['REFERENCE_REQUESTS.ready.json']);assert bound['actual_reference_qualification'] is None
assert [(x['cases'],x['calls']) for x in bound['roles']]==[(731,2193),(1068,3204)]
relation=json.loads(products['REQUEST_BINDING_WHOLE_INVERSE.json']);assert len(relation['changes'])==10
assert relation['before']['whole_utf8'].encode()==template
for role in ('ORIGINAL731','ADDITIONAL1068'):
 launch=json.loads(products[role+'_LAUNCH.json']);assert launch['timeout_seconds']==610 and launch['memory_max_bytes']==4<<30
 assert launch['args'][-2:]==['--timeout','600'] and launch['executable']==report['python']['path']
yes('pure role projection from actual small report only',lambda:dict(exact10_fields=True,original_population=[731,2193],added_population=[1068,3204],native_still_unbound=True,full_environment_revalidation_executed=False))
expected=R/'expected';expected.mkdir(exist_ok=False)
for name,raw in products.items():(expected/name).write_bytes(raw)
for key in ('calls','cases','original_inner_timeout_seconds','original_supervisor_timeout_seconds','original_output_cap_bytes','original_free_floor_bytes','original_MemAvailable_floor_bytes'):
 old=small[K['original_reference_template']['path']];obj=json.loads(old);obj['roles'][0][key]+=1;raw=enc(obj)
 small[K['original_reference_template']['path']]=raw;old_pin=copy.deepcopy(K['original_reference_template']);K['original_reference_template'].update(pin(raw))
 no('rebound request '+key,lambda:N['request_products'](templates,report,installation))
 small[old_pin['path']]=old;K['original_reference_template']=old_pin
actual=dict(status='PASS_LOCAL_ACTUAL_SMALL_RECEIPTS_AND_EXACT_TWO_ROLE_PROJECTION_ONLY',factory=pin(source),checker=pin(pathlib.Path(__file__).read_bytes()),
 positive=sum(x['expected']=='accept' for x in results),negative=sum(x['expected']=='reject' for x in results),results=results,
 actual_H_launch_job='1a2c6478f1a-49c7-20008',exact_two_role_whole_inverse=relation,
 expected_products={name:pin(raw) for name,raw in products.items()},complete_helper_derive_executed=False,
 complete63MB_environment_proof_checked=False,H_executed=False,Torch_executed=False,native_executed=False,
 reference_qualification=None,native_qualification=None)
(R/'LOCAL_CHECK_REPORT.json').write_bytes(enc(actual))
print(json.dumps({k:actual[k] for k in ('status','positive','negative','complete_helper_derive_executed')},sort_keys=True))
