"""Derive an independent v11 formal pipeline from the complete frozen v10 producer."""
import ast,copy,hashlib,json
from pathlib import Path
ROOT=Path('/workspace/heptatorch-owner-word-copy-formal-v1')
WORK=Path('/tmp/heptatorch-owner-word-copy-formal-v1')
PRIOR=Path('/workspace/heptatorch-owner-bulk-formal-v3')
BASELINE=Path('/tmp/heptatorch-owner-bulk-formal-v3/baseline')
V11=Path('/tmp/heptatorch-root-owner-journal-word-copy-v11')
OWNER={'bytes':48153,'sha256':'a005f8b06b61c724f46a468469d77eee67e03c94968c28ef021f9396ecee2f8c'}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole create-only output '+str(p))
def replay(before,steps):
 value=before
 for s in steps:
  at=s['offset'];a=s['before_utf8'].encode();b=s['after_utf8'].encode()
  need(type(at)is int and at>=0 and pin(value)==s['before'] and value[at:at+len(a)]==a,'entire forward source edit')
  value=value[:at]+b+value[at+len(a):];need(pin(value)==s['after'],'entire forward source identity')
 result=value
 for s in reversed(steps):
  at=s['offset'];a=s['before_utf8'].encode();b=s['after_utf8'].encode()
  need(pin(value)==s['after'] and value[at:at+len(b)]==b,'entire reverse source edit')
  value=value[:at]+a+value[at+len(b):];need(pin(value)==s['before'],'entire reverse source identity')
 need(value==before,'complete source restoration');return result

OWNER_RELATION_CHECK='''def check_owner_relation(raw,original,candidate):
 relation=parse(raw)
 need(relation['schema']=='heptatorch.owner-query-journal.canonical-v11-complete-source-relation.v1'
      and relation['before']['whole_utf8'].encode()==original
      and relation['after']['whole_utf8'].encode()==candidate,'complete canonical-to-v11 relation endpoints')
 need(pin(original)=={k:relation['before'][k]for k in('bytes','sha256')}
      and pin(candidate)=={k:relation['after'][k]for k in('bytes','sha256')},'whole v11 source endpoint identities')
 steps=relation['steps'];need(len(steps)==4,'all two prior and two v11 source edits')
 value=original;prior_after=None
 for i,s in enumerate(steps):
  at=s['offset'];a=s['before_utf8'].encode();b=s['after_utf8'].encode()
  need(type(at)is int and at>=0 and pin(value)==s['before'] and value[at:at+len(a)]==a,'v11 whole source forward preimage')
  value=value[:at]+b+value[at+len(a):];need(pin(value)==s['after'],'v11 whole source forward result')
  if i==1:prior_after=value
 need(value==candidate,'whole v11 source equals the published candidate')
 for s in reversed(steps):
  at=s['offset'];a=s['before_utf8'].encode();b=s['after_utf8'].encode()
  need(pin(value)==s['after']and value[at:at+len(b)]==b,'v11 whole reverse preimage')
  value=value[:at]+a+value[at+len(b):];need(pin(value)==s['before'],'v11 whole reverse result')
 need(value==original,'whole v11 canonical restoration')
 prior=copy.deepcopy(relation)
 expected=prior.pop('prior_complete_relation');word_raw=prior.pop('published_word_copy_inverse_utf8').encode()
 word_pin=prior.pop('published_word_copy_inverse');prior['schema']='heptatorch.owner-query-journal.canonical-v10-complete-source-relation.v1'
 prior['steps']=steps[:2];prior['after']=dict(pin(prior_after),whole_utf8=prior_after.decode())
 need(pin(enc(prior))==expected=={'bytes':155235,'sha256':'ee2ac52e7675e0b67fc63dbf657cd151d99523d7ecc289b5c256fdcd8e078f41'},'complete unchanged original v10 source relation')
 need(pin(word_raw)==word_pin=={'bytes':2803,'sha256':'7a8c72ca7d9ff01976343771a7ed7ce62f5ead635e931f9cbeb86dcb720cc91a'},'exact published two-edit v11 inverse')
 word=parse(word_raw);need(word['before']==pin(prior_after)and word['after']==pin(candidate)and len(word['edits'])==2,'exact published v11 source domain')
 for a,b in zip(word['edits'],steps[2:]):
  need(dict(before=a['whole_before'],after=a['whole_after'],offset=a['offset'],before_utf8=a['before_utf8'],after_utf8=a['after_utf8'])==b,'both complete original v11 edits retained')
 return dict(steps=4,prior_source_relation=expected,published_word_copy_inverse=word_pin,canonical_restored=True)

'''

def main():
 need(not WORK.exists(),'fresh independent formal workspace');WORK.mkdir()
 original=ROOT/'original-preparation';ledger=json.loads((original/'DELIVERY_V10.json').read_bytes())
 source_ledger=json.loads((original/'DELIVERY_V11_SOURCE.json').read_bytes());srows={r['name']:r for r in source_ledger['files']}
 inputs=json.loads((PRIOR/'original/INPUTS.json').read_bytes());need(len(inputs)==18,'all18 original producer inputs')
 for row in inputs:
  b=(PRIOR/'original'/(row['name']+'.txt')).read_bytes()
  need(pin(b)=={k:row[k]for k in('bytes','sha256')}and gitsha(b)==row['git_sha'],'whole original producer input')
  write(ROOT/'original'/(row['name']+'.txt'),b)
 write(ROOT/'original/INPUTS.json',(PRIOR/'original/INPUTS.json').read_bytes())
 selected=['owners.before.hepta','owners.after.hepta','OWNER_COMPLETE_INVERSE.json','BUILD_COMPLETE_INVERSES.json','ROOT_MODEL_REPORT.json','actual-model/REPORT.json','MODEL_PROCESS.json','candidate/build.py','candidate/manifest.json']
 source_inputs=[]
 for name in selected:
  b=(V11/name).read_bytes();row=srows[name]
  need(pin(b)=={k:row[k]for k in('bytes','sha256')}and gitsha(b)==row['sha'],'complete published v11 input '+name)
  write(ROOT/'published-v11'/name,b);source_inputs.append(dict(name=name,**pin(b),git_sha=gitsha(b)))
 owner=(ROOT/'published-v11/owners.after.hepta').read_bytes();need(pin(owner)==OWNER,'whole exact v11 owner')
 prior_raw=(PRIOR/'checkpoint/06-COMPLETE_SOURCE_RELATION.json').read_bytes()
 need(pin(prior_raw)=={'bytes':155235,'sha256':'ee2ac52e7675e0b67fc63dbf657cd151d99523d7ecc289b5c256fdcd8e078f41'},'complete prior owner source relation')
 relation=json.loads(prior_raw);before=relation['before']['whole_utf8'].encode();prior_owner=replay(before,relation['steps'])
 need(prior_owner==relation['after']['whole_utf8'].encode()==(ROOT/'published-v11/owners.before.hepta').read_bytes(),'prior relation and published v11 before agree')
 word_raw=(ROOT/'published-v11/OWNER_COMPLETE_INVERSE.json').read_bytes();word=json.loads(word_raw)
 edits=[dict(before=e['whole_before'],after=e['whole_after'],offset=e['offset'],before_utf8=e['before_utf8'],after_utf8=e['after_utf8'])for e in word['edits']]
 need(replay(prior_owner,edits)==owner,'all exact published v11 source edits')
 relation['steps']+=edits;relation['after']=dict(OWNER,whole_utf8=owner.decode())
 relation['schema']='heptatorch.owner-query-journal.canonical-v11-complete-source-relation.v1'
 relation['prior_complete_relation']=pin(prior_raw);relation['published_word_copy_inverse']=pin(word_raw);relation['published_word_copy_inverse_utf8']=word_raw.decode()
 need(replay(before,relation['steps'])==owner,'complete canonical-to-v11 four-step source relation')
 write(ROOT/'checkpoint/05-owners.hepta',owner);write(ROOT/'checkpoint/06-COMPLETE_SOURCE_RELATION.json',enc(relation))
 write(ROOT/'original-preparation/PRIOR_COMPLETE_SOURCE_RELATION.json',prior_raw)
 expected_sources={row['name']:row for row in ledger['files']}
 prior_cumulative=(PRIOR/'COMPLETE_PREPARATION_INVERSES.json').read_bytes()
 need(pin(prior_cumulative)=={k:expected_sources['preparation/COMPLETE_PREPARATION_INVERSES.json'][k]for k in('bytes','sha256')},'complete original producer cumulative inverse')
 cumulative=json.loads(prior_cumulative);direct={}
 specs=[('factory','PREPARE_V10.py','PREPARE_FORMAL_QUERY_JOURNAL_WORD_COPY.py'),('finalizer','FINALIZE_V10.py','FINALIZE_FORMAL_QUERY_JOURNAL_WORD_COPY.py'),('checker','CHECK_V10.template.py','CHECK_FORMAL_WORD_COPY.template.py')]
 for name,inp,dest in specs:
  before_src=(original/inp).read_bytes();value=before_src;steps=[]
  def replace(a,b,count=None):
   nonlocal value
   a=a.encode()if isinstance(a,str)else a;b=b.encode()if isinstance(b,str)else b
   n=value.count(a);need(n==(n if count is None else count)and n>0,'exact producer source edit '+name+': '+repr(a[:80]))
   start=0
   for _ in range(n):
    at=value.index(a,start);old=value;value=old[:at]+b+old[at+len(a):]
    steps.append(dict(before=pin(old),after=pin(value),offset=at,before_utf8=a.decode(),after_utf8=b.decode()));start=at+len(b)
  replace('current110_query_journal_bulk_io','current110_query_journal_word_copy')
  if name!='finalizer':
   replace("{'bytes': 47552, 'sha256': 'fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb'}",repr(OWNER),1)
  if name=='factory':
   replace("ROOT=Path('/workspace/heptatorch-owner-bulk-formal-v3')",'ROOT=Path('+repr(str(ROOT))+')',1)
   replace("WORK=Path('/tmp/heptatorch-owner-bulk-formal-v3')",'WORK=Path('+repr(str(WORK))+')',1)
   replace("baseline=WORK/'baseline'",'baseline=Path('+repr(str(BASELINE))+')',1)
   replace('formal-v10','formal-v11')
   replace('query-journal-bulk-io','query-journal-word-copy')
   replace('OWNERS_V10_COMPLETE_RELATION.json','OWNERS_V11_COMPLETE_RELATION.json')
   replace('exact v10 bulk IO owner','exact v11 descriptor-word-copy owner',1)
   replace('sum(n in imports for n in calls)==58','sum(n in imports for n in calls)==56',1)
   replace('exact owners external58','exact owners external56',1)
   replace('26586','26584')
   replace('owners_external_calls_after=58','owners_external_calls_after=56',1)
   replace('isolated-owner-query-journal-v10-bulk-io-source110','isolated-owner-query-journal-v11-word-copy-source110',1)
   replace('Isolated Owner journal bulk IO full65 machine64 original3043','Isolated Owner journal descriptor word copy full65 machine64 original3043',1)
   replace('canonical-to-v10-bulk-io whole inverses','canonical-to-v11-word-copy whole inverses',1)
  elif name=='checker':
   replace('query-journal-bulk-io','query-journal-word-copy')
   replace('canonical20509 -> v10','canonical20509 -> v11',1)
   marker='def main():\n';replace(marker,OWNER_RELATION_CHECK+marker,1)
   anchor=" need(re.findall(rb'^export .*$',ob,re.M)==re.findall(rb'^export .*$',nb,re.M),'full original exports')\n"
   replace(anchor,anchor+" owner_relation=check_owner_relation(raw['tools/current_runtime/current110_query_journal_word_copy/OWNERS_V11_COMPLETE_RELATION.json'],ob,nb)\n",1)
   replace('canonical_owner_direct_inverse=True,all14limits=','canonical_owner_direct_inverse=True,complete_owner_relation=owner_relation,all14limits=',1)
  need(replay(before_src,steps)==value,'complete producer source inverse')
  if name!='checker':ast.parse(value)
  row=dict(before=dict(pin(before_src),whole_utf8=before_src.decode()),after=dict(pin(value),whole_utf8=value.decode()),steps=steps);direct[name]=row
  need(cumulative[name]['after']['whole_utf8'].encode()==before_src,'cumulative original producer endpoint')
  cumulative[name]['steps']+=steps;cumulative[name]['after']=row['after']
  need(replay(cumulative[name]['before']['whole_utf8'].encode(),cumulative[name]['steps'])==value,'complete cumulative producer inverse')
  write(ROOT/dest,value)
 write(ROOT/'V10_TO_V11_PREPARATION_INVERSES.json',enc(direct));write(ROOT/'COMPLETE_PREPARATION_INVERSES.json',enc(cumulative))
 profile=json.loads((ROOT/'original/profile.txt').read_bytes());rows=[]
 for n,p in profile['files'].items():
  b=(BASELINE/n).read_bytes();need(pin(b)==p,'complete shared canonical source '+n);rows.append(dict(path=n,**pin(b)))
 inspector=BASELINE/profile['stack_inspector']['path'];need(pin(inspector.read_bytes())=={k:profile['stack_inspector'][k]for k in('bytes','sha256')},'complete original stack inspector')
 frozen=json.loads((ROOT/'original/frozen.txt').read_bytes());restored=[]
 for n,row in frozen['original'].items():
  source=PRIOR/'frozen-repository'/row['path'];b=source.read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')},'complete existing original3043 input '+n);restored.append(dict(label=n,source=str(source),**row))
 report=dict(schema='heptatorch.word-copy-v11.formal-input-preparation.v1',status='PASS_COMPLETE_FIXED_INPUTS_AND_SOURCE_DERIVATION_ONLY',original_producer_inputs=inputs,published_v11_inputs=source_inputs,shared_baseline=str(BASELINE),source110=rows,inspector=dict(path=str(inspector),**pin(inspector.read_bytes())),exact_original23=restored,source_relation=pin(enc(relation)),producer_direct_steps={n:len(r['steps'])for n,r in direct.items()},producer_cumulative_steps={n:len(cumulative[n]['steps'])for n in direct},native_qualification=None,formal_CI_executed=False)
 write(ROOT/'PREPARATION_INPUTS.json',enc(report));print(json.dumps(dict(status=report['status'],source110=len(rows),original23=len(restored),producer_direct_steps=report['producer_direct_steps']),sort_keys=True))

if __name__=='__main__':main()
