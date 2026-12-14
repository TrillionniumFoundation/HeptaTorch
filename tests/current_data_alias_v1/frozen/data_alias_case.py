"""Explicit finite3 dense2 Tensor.data recipes backed by frozen actual Torch rows.

Old Half47/F6448 outcomes remain unchanged. Three independent fresh children
count two aliases, four fills and three releases each. No numerical oracle.
"""
import hashlib
import struct
import types
DTYPE={4:'torch.float64',5:'torch.float16',6:'torch.bfloat16'}
FIELDS=('shape','strides','numel','storage_offset','storage_bytes','version','dtype',
        'requires_grad','is_leaf','is_view','base_is_none','physical_hex','logical_hex','gradient_is_none')
def need(ok,message):
 if not ok:raise ValueError('explicit dense data alias: '+message)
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

class DenseDataAlias:
 def __init__(self,rows,reference_proof,owner_checks):
  need(type(rows)is list and len(rows)==3,'exact three independently observed reference inputs')
  self.rows=rows;self.proof=reference_proof;self.owner_checks=owner_checks
  need([r['spec']['index']for r in rows]==[0,1,2]and[r['spec']['dtype']for r in rows]==[5,6,4],
       'fixed original Half5/Half6/F64 order')
  self.phases={
   'before':('input',),'aliased':('input','output'),'input_mutation':('input','output'),
   'alias_mutation':('input','output'),'second_alias':('input','first_alias','second_alias'),
   'after_first_alias_release':('input','second_alias'),'source_second_mutation':('input','second_alias'),
   'after_source_release':('second_alias',),'survivor_mutation':('second_alias',)}
  version_values={'before':(0,),'aliased':(0,0),'input_mutation':(1,0),'alias_mutation':(1,1),
   'second_alias':(1,1,0),'after_first_alias_release':(1,0),'source_second_mutation':(2,0),
   'after_source_release':(0,),'survivor_mutation':(1,)}
  extra={'before':set(),'aliased':{'distinct_tensor','shared_storage','output_grad_fn_is_none','output_base_is_none','output_is_view'},
   'input_mutation':set(),'alias_mutation':set(),'second_alias':{'all_distinct','shared_storage','second_is_leaf',
   'second_requires_grad','second_base_is_none','second_grad_fn_is_none','second_is_view'},
   'after_first_alias_release':{'first_alias_collected'},'source_second_mutation':set(),
   'after_source_release':{'source_collected'},'survivor_mutation':set()}
  literals=['003c0080','803f0080','000000000000f03f0000000000000080']
  labels=['unsupported-half5-data-alias','unsupported-half6-data-alias','unsupported-F64-data-alias']
  for index,row in enumerate(rows):
   s=row['spec'];dtype=s['dtype'];width=owner_checks.WIDTH[dtype]
   need(set(row)==set(self.phases)|{'spec','status','warnings','after_final_release'}
        and row['status']=='SUCCESS'and row['warnings']==[],'whole original successful observation schema')
   need(s['original_label']==labels[index]and s['width']==width and s['shape']==[2]and s['strides']==[1]
        and s['offset']==0 and s['requires_grad']is False and s['physical_hex']==literals[index],
        'three original dense2 noAD inputs, exact labels and physical bytes')
   for phase,roles in self.phases.items():
    need(set(row[phase])==set(roles)|extra[phase],'complete reference phase fields '+phase)
    for role,version in zip(roles,version_values[phase]):
     value=row[phase][role]
     need(set(value)==set(FIELDS)and value['shape']==[2]and value['strides']==[1]and value['numel']==2
          and value['storage_offset']==0 and value['storage_bytes']==2*width and value['dtype']==DTYPE[dtype]
          and value['version']==version and value['requires_grad']==0 and value['is_leaf']is True
          and value['is_view']is False and value['base_is_none']is True and value['gradient_is_none']is True
          and len(bytes.fromhex(value['physical_hex']))==2*width
          and value['physical_hex']==value['logical_hex'],'all fourteen fixed reference fields '+phase+'/'+role)
    need(len({row[phase][role]['physical_hex']for role in roles})==1,'all aliases observe same actual Storage bytes')
   need(row['before']['input']['physical_hex']==s['physical_hex'],'exact input raw bytes')
   for flag in ('distinct_tensor','shared_storage','output_grad_fn_is_none','output_base_is_none'):
    need(row['aliased'][flag]is True,'real first data alias reference identity')
   need(row['aliased']['output_is_view']is False,'first alias is not a ViewInfo')
   for flag in ('all_distinct','shared_storage','second_is_leaf','second_base_is_none','second_grad_fn_is_none'):
    need(row['second_alias'][flag]is True,'real second data alias reference identity')
   need(row['second_alias']['second_requires_grad']is False and row['second_alias']['second_is_view']is False,
        'second alias is noAD and not a ViewInfo')
   need(row['after_first_alias_release']['first_alias_collected']is True
        and row['after_source_release']['source_collected']is True,
        'actual reference collections occur before survivor observations')
   final=row['after_final_release']
   need(set(final)=={'first_alias_collected','source_collected','second_alias_collected','release_order'}
        and all(final[k]is True for k in ('first_alias_collected','source_collected','second_alias_collected'))
        and final['release_order']==['first_alias','input','second_alias'],'complete actual reference release order')

 def snapshots(self,driver,row,phase,roles):
  need(tuple(roles)==self.phases[phase],'exact phase and complete live alias set')
  values={}
  for name,role in roles.items():
   value=compare(driver,driver.live[role],row[phase][name],phase+'/'+name)
   values[name]=dict(observation=observation(value),native_public_token=value['native_public_token'],
    native_node=value['native_node'],tensor_identity=value['tensor_identity'],
    storage_identity=value['storage_identity'],native_version_identity=value['native_version_identity'],
    owner=value['owner'])
  if len(values)>1:
   for field in ('native_public_token','native_node','tensor_identity','native_version_identity'):
    driver.check(phase+'/distinct-'+field,len({v[field]for v in values.values()}),len(values))
   driver.check(phase+'/one-shared-Storage',len({v['storage_identity']for v in values.values()}),1)
  driver.record(dict(kind='fourteen-field-reference-phase',phase=phase,reference_index=row['spec']['index'],values=values))
  return values

 def alias(self,driver,row,source_role,result_role,label):
  need(source_role in driver.live and result_role not in driver.live,'existing source and new alias role')
  source=driver.live[source_role];prior=driver.n.tensor(source);body=packet(55,source)
  before,bref,braw=driver.n.capture(label+'/before')
  status,records=driver.n.exchange(body,label)
  after,aref,araw=driver.n.capture(label+'/after')
  driver.check(label+'/status',status,0)
  driver.check(label+'/opcode',[r['opcode']for r in records],[55])
  need(len(records)==1 and records[0]['payload']==b'','one complete empty-payload data alias result')
  result=records[0]['value'];need(result not in driver.live.values(),'fresh distinct public Tensor')
  driver.live[result_role]=result
  physical=self.owner_checks.data_aliased(driver.owner,before,braw,after,araw,source,result,row['spec']['dtype'])
  compare_unchanged(driver,source,prior,label+'/source-complete-observation-unchanged')
  driver.check(label+'/owner-audit',driver.n.one(53)['value'],1)
  result_record=dict(kind='data-alias',label=label,reference_index=row['spec']['index'],request_hex=body.hex(),
   before=bref,after=aref,physical=physical,source=source,result=result)
  driver.record(result_record);return result_record

 def fill(self,driver,row,phase,target_role):
  target=driver.live[target_role];dtype=row['spec']['dtype'];width=row['spec']['width']
  role=self.phases[phase][0];raw=bytes.fromhex(row[phase][role]['physical_hex'])
  need(len(raw)==2*width and raw[:width]==raw[width:],'complete repeated word from frozen actual reference')
  before,bref,braw=driver.n.capture(phase+'/fill-before')
  result=driver.n.one(100,target,int.from_bytes(raw[:width],'little'),1)
  after,aref,araw=driver.n.capture(phase+'/fill-after')
  driver.check(phase+'/fill-return',result['value'],1)
  driver.check(phase+'/fill-payload',result['payload'],b'')
  physical=self.owner_checks.filled(driver.owner,before,braw,after,araw,target,dtype,raw)
  driver.check(phase+'/owner-audit',driver.n.one(53)['value'],1)
  record=dict(kind='fill',phase=phase,target=target,before=bref,after=aref,physical=physical)
  driver.record(record);return record

 def drop(self,driver,role,dtype,label):
  token=driver.live[role]
  need(list(driver.live.values()).count(token)==1,'single public role for last-public-reference release')
  before,bref,braw=driver.n.capture(label+'/before')
  driver.drop(role)
  after,aref,araw=driver.n.capture(label+'/after')
  proof=self.owner_checks.released(driver.owner,before,braw,after,araw,token,dtype)
  driver.check(label+'/owner-audit',driver.n.one(53)['value'],1)
  return dict(before=bref,after=aref,physical=proof)


 def lifecycle(self,driver,row):
  s=row['spec'];dtype=s['dtype'];need(not driver.live,'one fresh child per original fixed input')
  roles={'input':'source','output':'first','first_alias':'first','second_alias':'second'}
  source=driver.n.create(dtype,[2],bytes.fromhex(s['physical_hex']),False)
  driver.live['source']=source
  initial,iref,_=driver.n.capture('created-original-input')
  driver.check('created/one-Tensor',sum(r[1]for r in initial['tables']['1']),1)
  driver.check('created/one-Version',sum(r[1]for r in initial['tables']['3']),1)
  driver.check('created/no-Generator',sum(r[1]for r in initial['tables']['8']),0)
  snapshots=[]
  def observe(phase):
   values=self.snapshots(driver,row,phase,{name:roles[name]for name in self.phases[phase]})
   snapshots.extend((phase,name)for name in values)
  observe('before')
  aliases=[self.alias(driver,row,'source','first','first-data-alias')]
  observe('aliased')
  mutations=[self.fill(driver,row,'input_mutation','source')];observe('input_mutation')
  mutations.append(self.fill(driver,row,'alias_mutation','first'));observe('alias_mutation')
  aliases.append(self.alias(driver,row,'source','second','second-data-alias'));observe('second_alias')
  releases=[]
  for role,label,next_phase in (('first','release-first-alias','after_first_alias_release'),):
   item=self.drop(driver,role,dtype,label);releases.append(item)
   driver.record(dict(kind='release',role=role,details=item));observe(next_phase)
  mutations.append(self.fill(driver,row,'source_second_mutation','source'));observe('source_second_mutation')
  item=self.drop(driver,'source',dtype,'release-original-source');releases.append(item)
  driver.record(dict(kind='release',role='source',details=item));observe('after_source_release')
  mutations.append(self.fill(driver,row,'survivor_mutation','second'));observe('survivor_mutation')
  item=self.drop(driver,'second',dtype,'release-final-alias');releases.append(item)
  driver.record(dict(kind='release',role='second',details=item))
  final,fref,_=driver.n.capture('all-three-public-Tensors-released')
  driver.check('released/no-live-role',driver.live,{})
  driver.check('released/no-public-Tensor',sum(r[1]for r in final['tables']['1']),0)
  driver.check('released/no-Version',sum(r[1]for r in final['tables']['3']),0)
  driver.check('released/no-Generator',sum(r[1]for r in final['tables']['8']),0)
  driver.check('released/all-public-roots',all(driver.owner.w(n,304)==0 for n in final['nodes'].values()),True)
  driver.check('released/owner-audit',driver.n.one(53)['value'],1)
  need(len(aliases)==2 and len(mutations)==4 and len(releases)==3 and len(snapshots)==16,
       'exact per-case two aliases, four fills, three releases, sixteen fourteen-field snapshots')
  return dict(status='PASS',spec=s,reference=self.proof,aliases=aliases,mutations=mutations,releases=releases,
   first_owner=iref,final_owner=fref,snapshots=snapshots,reference_snapshot_count=16,reference_field_count=224,
   data_aliases=2,fills=4,public_releases=3,old_original47_48_reexecuted=False,
   no_Torch_execution=True,all_expected_words_from_frozen_actual_reference=True)
