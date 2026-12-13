"""Explicit dense2 detach recipes backed by separately frozen actual Torch rows.

Old entry requests remain in their original census. Fresh mutation/lifetime
cases are counted separately. No Torch import or numerical oracle occurs here.
"""
import hashlib
import struct
import types
DTYPE={4:'torch.float64',5:'torch.float16',6:'torch.bfloat16'}
FIELDS=('shape','strides','numel','storage_offset','storage_bytes','version','dtype',
        'requires_grad','is_leaf','is_view','base_is_none','physical_hex','logical_hex','gradient_is_none')
def need(ok,message):
 if not ok:raise ValueError('explicit dense detach successor: '+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def packet(opcode,token,*args):
 words=(opcode,token,*args);need(len(words)<=8,'single complete command width')
 return b'HTORCH03'+struct.pack('<3Q',1,96,0)+struct.pack('<8Q',*(words+(0,)*(8-len(words))))
def observation(value):
 return dict(shape=value['shape'],strides=value['strides'],numel=value['numel'],
  storage_offset=value['storage_offset_bytes'],storage_bytes=value['storage_bytes'],
  version=value['version'],dtype=value['dtype'],requires_grad=int(value['requires_grad']),
  is_leaf=value['is_leaf'],is_view=value['is_view'],base_is_none=value['base_tensor_identity']is None,
  physical_hex=value['storage'].hex(),logical_hex=value['logical'].hex(),gradient_is_none=value['grad_is_none'])
def compare(driver,token,expected,label):
 need(type(expected)is dict and set(expected)==set(FIELDS),'all fourteen actual-reference observation fields')
 value=driver.n.tensor(token);actual=observation(value)
 for field in FIELDS:driver.check(label+'/'+field,actual[field],expected[field])
 driver.check(label+'/no-grad-function',value['grad_fn'],None)
 driver.check(label+'/no-retain-grad',value['retains_grad'],False)
 return value
def compare_unchanged(driver,token,before,label):
 after=driver.n.tensor(token);need(set(after)==set(before),'complete original public observation field set')
 for key in before:
  if key!='owner':driver.check(label+'/'+key,after[key],before[key])
 return after

class DenseDetach:
 def __init__(self,rows,reference_proof,owner_checks):
  need(type(rows)is list and rows and len({r['spec']['index']for r in rows})==len(rows),
       'explicit unique actual-reference denominator')
  self.rows={row['spec']['original_label']:row for row in rows};self.labels=list(self.rows)
  need(len(self.rows)==len(rows),'unique exact original labels')
  self.proof=reference_proof;self.owner_checks=owner_checks;self.accepted=[]
  for row in rows:
   s=row['spec'];need(s['dtype']in(4,5,6),'public wide floating dtype')
   width=owner_checks.WIDTH[s['dtype']]
   need(s['width']==width and s['shape']==[2] and s['strides']==[1] and s['offset']==0
        and s['requires_grad']is False and len(bytes.fromhex(s['physical_hex']))==2*width
        and row['status']=='SUCCESS' and row['warnings']==[],'exact noAD dense2 actual reference')
   need(row['before']['root']==row['before']['input']
        and row['before']['input']['physical_hex']==s['physical_hex']
        and row['before']['input']['dtype']==DTYPE[s['dtype']],
        'one original root with exact literal input bytes and dtype')
   for phase in ('detached','input_mutation','detached_mutation'):
    need(row[phase]['root']==row[phase]['input'],'reference root and input are the same object')
   for field in ('distinct_tensor','shared_storage','output_grad_fn_is_none','output_base_is_none'):
    need(row['detached'][field]is True,'actual detached identity: '+field)
   need(row['detached']['output_is_view']is False
        and row['after_source_release']['input_collected']is True
        and row['after_source_release']['root_collected']is True,
        'actual non-view output and actual collection of original Python Tensor')

 def prepare_entry(self,original_entry):
  need(not self.accepted,'fresh explicit detach dispatch log')
  previous=original_entry.__globals__['reject']
  def reject(driver,label,body,expected,**kwargs):
   if label not in self.rows:return previous(driver,label,body,expected,**kwargs)
   return self.original(driver,label,body,expected,**kwargs)
  namespace=dict(original_entry.__globals__);namespace['reject']=reject
  cloned=types.FunctionType(original_entry.__code__,namespace,original_entry.__name__,
   original_entry.__defaults__,original_entry.__closure__)
  cloned.__kwdefaults__=original_entry.__kwdefaults__
  need(cloned.__code__ is original_entry.__code__,'complete unchanged original entry code object')
  return cloned,self.accepted

 def detach(self,driver,label,body,row,source,result_role):
  need(body==packet(19,source)and result_role not in driver.live,
       'entire original opcode19 packet and fresh output role')
  prior=compare(driver,source,row['before']['input'],label+'/input')
  before,bref,braw=driver.n.capture(label+'/full-owner-before')
  status,records=driver.n.exchange(body,label)
  after,aref,araw=driver.n.capture(label+'/full-owner-after')
  driver.check(label+'/actual-status',status,0)
  driver.check(label+'/one-detach-result',[r['opcode']for r in records],[19])
  need(len(records)==1 and records[0]['payload']==b'','single empty-payload detach result')
  result=records[0]['value'];driver.live[result_role]=result
  physical=self.owner_checks.detached(driver.owner,before,braw,after,araw,source,result,row['spec']['dtype'])
  got=compare(driver,result,row['detached']['output'],label+'/output')
  source_after=compare_unchanged(driver,source,prior,label+'/source-all-fields-unchanged')
  for field in ('tensor_identity','native_public_token','native_node'):
   driver.check(label+'/distinct-'+field,got[field]!=prior[field],True)
  for field in ('storage_identity','native_version_identity'):
   driver.check(label+'/shared-'+field,got[field],prior[field])
  driver.check(label+'/live-owner-audit',driver.n.one(53)['value'],1)
  driver.rng_unchanged(label+'/detach')
  return result,dict(before=bref,after=aref,physical=physical,
      reference_index=row['spec']['index'],reference=self.proof,fourteen_fields=True,
      source_all_fields_unchanged=True,distinct_Tensor=True,shared_Storage_and_Version=True),source_after

 def drop(self,driver,role,dtype,label):
  token=driver.live[role]
  need(list(driver.live.values()).count(token)==1,'single public role for last-public-reference release')
  before,bref,braw=driver.n.capture(label+'/before')
  driver.drop(role)
  after,aref,araw=driver.n.capture(label+'/after')
  proof=self.owner_checks.released(driver.owner,before,braw,after,araw,token,dtype)
  driver.check(label+'/owner-audit',driver.n.one(53)['value'],1)
  return dict(before=bref,after=aref,physical=proof)

 def original(self,driver,label,body,expected,**kwargs):
  need(not kwargs and expected==7 and label in self.rows and len(self.accepted)<len(self.labels)
       and label==self.labels[len(self.accepted)],'exact original refusal position, order and status7')
  need(len(body)==96,'whole original one-command request')
  source=struct.unpack_from('<Q',body,40)[0];row=self.rows[label]
  role='explicit-dense-detach-entry-'+str(row['spec']['index'])
  result,detail,original=self.detach(driver,label,body,row,source,role)
  detail['temporary_result_release']=self.drop(driver,role,row['spec']['dtype'],label+'/drop-result')
  compare_unchanged(driver,source,original,label+'/source-after-release')
  driver.operations.append(dict(label=label,request_sha256=sha(body),actual_status=0,expected_status=0,
   predecessor_expected_status=7,record_count=1,original_request_bytes=len(body),
   original_request_hex=body.hex(),explicit_typed_detach_successor=detail))
  self.accepted.append(label)
  return 0

 def lifecycle(self,driver,row):
  s=row['spec'];dtype=s['dtype'];width=s['width'];label='dense-detach-lifecycle-'+str(s['index'])
  source_role=label+'/source';result_role=label+'/detached'
  need(source_role not in driver.live and result_role not in driver.live,'fresh separately counted lifecycle roles')
  old={name:driver.n.tensor(token)for name,token in driver.live.items()}
  source=driver.n.create(dtype,[2],bytes.fromhex(s['physical_hex']),False);driver.live[source_role]=source
  result,detail,_=self.detach(driver,label,packet(19,source),row,source,result_role)
  mutations=[]
  for phase,target in (('input_mutation',source),('detached_mutation',result)):
   expected=row[phase]['output'];raw=bytes.fromhex(expected['physical_hex'])
   need(len(raw)==2*width and raw[:width]==raw[width:],'actual reference fill has two identical complete words')
   before,bref,braw=driver.n.capture(label+'/'+phase+'/before')
   fill=driver.n.one(100,target,int.from_bytes(raw[:width],'little'),1)
   after,aref,araw=driver.n.capture(label+'/'+phase+'/after')
   driver.check(label+'/'+phase+'/fill-value',fill['value'],1)
   proof=self.owner_checks.filled(driver.owner,before,braw,after,araw,target,dtype,raw)
   observed_source=compare(driver,source,row[phase]['input'],label+'/'+phase+'/source')
   observed_result=compare(driver,result,row[phase]['output'],label+'/'+phase+'/output')
   for key in ('storage_identity','native_version_identity'):
    driver.check(label+'/'+phase+'/shared-'+key,observed_source[key],observed_result[key])
   driver.check(label+'/'+phase+'/owner-audit',driver.n.one(53)['value'],1)
   driver.rng_unchanged(label+'/'+phase)
   mutations.append(dict(phase=phase,before=bref,after=aref,physical=proof))
  detail['mutations']=mutations
  detail['source_release']=self.drop(driver,source_role,dtype,label+'/drop-source')
  survivor=compare(driver,result,row['after_source_release']['output'],label+'/output-survives-source-release')
  before,_,braw=driver.n.capture(label+'/stale-source-before')
  status,records=driver.n.exchange(packet(19,source),label+'/stale-source-must-reject')
  after,_,araw=driver.n.capture(label+'/stale-source-after')
  driver.check(label+'/stale-source-status',status,1)
  driver.check(label+'/stale-source-no-result',records,[])
  driver.check(label+'/stale-source-whole-owner',araw,braw)
  driver.check(label+'/stale-source-same-owner-pointer',after['pointer'],before['pointer'])
  compare_unchanged(driver,result,survivor,label+'/survivor-after-stale-rejection')
  detail['final_release']=self.drop(driver,result_role,dtype,label+'/drop-last-output')
  for name,value in old.items():compare_unchanged(driver,driver.live[name],value,label+'/all-original-roles/'+name)
  driver.rng_unchanged(label+'/all-released')
  return dict(spec=s,reference=self.proof,status='PASS',details=detail,
   numerical_expected_words_from_actual_reference=True,old_entry_census_changed=False,
   two_mutations=2,public_releases=2,stale_source_refusals=1)
