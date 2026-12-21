"""Complete raw-word, geometry, alias, version and error comparison for frozen fill44."""
import argparse,hashlib,json,stat,time
from pathlib import Path
ATTRS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
TORCH={'bytes':320867,'sha256':'31fe57530d172e2704a2f4ee9242f9ac223766adc3638c29d09dc27a86e22ae3'}
PLAN={'bytes':46357,'sha256':'97052502c3493ae1894fe2cc6b30b5d4062730e6a0c54c03952023f77efbb527'}
FIELDS=('dtype','shape','strides','numel','requires_grad','is_leaf','storage_offset_bytes','storage_bytes','version','values_le_hex')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def identity(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink();b=p.read_bytes();assert all(getattr(s,k)==getattr(p.lstat(),k) for k in ATTRS)
 return {**pin(b),'physical':{k:getattr(s,k) for k in ATTRS}}
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x') as f:json.dump(x,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def compare(spec,torch,native):
 row={'id':spec['id'],'name':spec['name'],'checks':0,'failures':[],'compared_word_bytes':0}
 def check(label,actual,expected):
  row['checks']+=1
  if actual!=expected:row['failures'].append({'label':label,'actual':actual,'expected':expected})
 def snap(label,a,b):
  check(label+'.names',sorted(a['tensors']),sorted(b['tensors']))
  for name,expect in b['tensors'].items():
   actual=a['tensors'].get(name,{})
   for field in FIELDS:check(label+'.'+name+'.'+field,actual.get(field),expect[field])
   row['compared_word_bytes']+=len(bytes.fromhex(actual.get('values_le_hex','')))
  check(label+'.storage-relations',a['storage_relations'],b['storage_relations'])
  version=[{'left':x['left'],'right':x['right'],'same_version':x['same_storage']} for x in b['storage_relations']]
  check(label+'.version-relations',a['native_version_relations'],version)
 check('native-captured',native['status'],'CAPTURED');check('torch-captured',torch['status'],'CAPTURED')
 if native['status']!='CAPTURED':row['status']='FAIL';return row
 snap('before-release',native['before_release'],torch['before_release'])
 check('event-count',len(native['events']),len(torch['events']))
 for i,(a,b) in enumerate(zip(native['events'],torch['events'],strict=True)):
  label='event'+str(i);check(label+'.operation',a['operation'],b['operation'])
  if b['operation']=='drop_public_reference':check(label+'.name',a['name'],b['name'])
  else:
   check(label+'.target',a['target'],b['target']);check(label+'.input-value',a['value'],b['value']);snap(label+'.before',a['before'],b['before'])
   check(label+'.outcome',a['outcome'],b['outcome'])
   if b['outcome']=='RETURNED':check(label+'.same-object',a.get('return_is_target'),True)
   else:check(label+'.exception-type',a.get('exception',{}).get('type'),b['exception']['type'])
   for name,old in a['before']['tensors'].items():
    new=a['after']['tensors'][name]
    for field in ('native_handle','native_version_id','native_incarnation','storage_token','shape','strides','dtype','storage_offset_bytes','storage_bytes'):
     check(label+'.'+name+'.unchanged-'+field,new[field],old[field])
    check(label+'.'+name+'.version-increment',new['version']-old['version'],int(a['outcome']=='RETURNED'))
    if a['outcome']=='RAISED':check(label+'.'+name+'.rejected-words-unchanged',new['values_le_hex'],old['values_le_hex'])
  snap(label+'.after',a['after'],b['after'])
 snap('final',native['final'],torch['final'])
 check('cleanup',native['cleanup_errors'],[]);check('all-audits',all(x['result'] for x in native['audits']),True)
 check('native-exit',native['terminal']['exit_code'],0);check('native-clean-eof',native['terminal']['clean_eof'],True)
 row['status']='PASS' if not row['failures'] else 'FAIL';return row
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in ['torch','native','plan','output']:p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 paths=[a.torch,a.native,a.plan,Path(__file__).resolve()];before={str(p):identity(p) for p in paths}
 assert pin(a.torch.read_bytes())==TORCH and pin(a.plan.read_bytes())==PLAN
 reference=json.loads(a.torch.read_bytes());actual=json.loads(a.native.read_bytes());plan=json.loads(a.plan.read_bytes())
 assert reference['plan']==actual['plan']==PLAN and reference['captured']==44 and reference['all_inputs_unchanged'] and actual['all_inputs_unchanged']
 assert len(reference['observations'])==len(actual['observations'])==len(plan['cases'])==44
 rows=[]
 for spec,t,n in zip(plan['cases'],reference['observations'],actual['observations'],strict=True):
  assert spec['id']==t['id']==n['id'];row=compare(spec,t,n);rows.append(row);save(a.output/'cases'/(spec['id']+'.json'),row)
 after={str(p):identity(p) for p in paths};assert before==after;save(a.output/'inputs-before.json',before);save(a.output/'inputs-after.json',after)
 report={'status':'PASS' if all(x['status']=='PASS' for x in rows) else 'FAIL','cases':44,'passed':sum(x['status']=='PASS' for x in rows),'failed_ids':[x['id'] for x in rows if x['status']!='PASS'],'checks':sum(x['checks'] for x in rows),'compared_word_bytes':sum(x['compared_word_bytes'] for x in rows),'policy':'full raw IEEE words; exact geometry, alias relations, version, return identity, exception type; no tolerance','source':actual['source'],'image':actual['image'],'native_report':pin(a.native.read_bytes()),'torch_report':TORCH,'all_inputs_unchanged':True,'native_execution':False,'torch_execution':False,'source33_qualified':False,'default_changed':False,'elapsed_seconds':time.monotonic()-started}
 save(a.output/'report.json',report);save(a.output/'case-comparisons.json',rows);print(json.dumps(report,sort_keys=True));assert report['status']=='PASS'
if __name__=='__main__':main()
