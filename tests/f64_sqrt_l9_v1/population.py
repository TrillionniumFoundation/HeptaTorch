"""Original complete five sqrt corpora plus explicit public Tensor geometries; no oracle arithmetic."""
import hashlib,json,math,runpy
from pathlib import Path
ORIGINAL='bb639f7ef669d34787986ed62e870cc61071adcba1ae4e44e325673e2f75bb03'
SCHEMA='heptatorch.f64-sqrt-runtime2475.population.v1'
def json_bytes(v):return (json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def make():
 p=Path(__file__).with_name('original-f64-oracle.py');assert hashlib.sha256(p.read_bytes()).hexdigest()==ORIGINAL
 scope=runpy.run_path(str(p),run_name='frozen_sqrt_input_corpus_only');cases=[];groups={};special=None
 def add(name,words,shape,strides=None,offset=0,origin=None):
  assert len(shape)<=4 and math.prod(shape)==len(words)
  if strides is None:
   storage=list(words)
  else:
   positions=[]
   for i in range(len(words)):
    rem=i;at=offset
    for axis in range(len(shape)-1,-1,-1):at+=(rem%shape[axis])*strides[axis];rem//=shape[axis]
    positions.append(at)
   assert len(set(positions))==len(positions) and min(positions)>=0
   storage=[0x7ff8deadbeef0001]*(max(positions)+4)
   for at,w in zip(positions,words):storage[at]=w
  cases.append(dict(index=len(cases),name=name,operation='sqrt',unary_operation=11,dtype=4,requires_grad=False,
   shape=shape,strides=strides,offset=offset,storage_words=storage,logical_words=list(words),origin=origin))
 for name,mode,pairs in scope['corpus']():
  if mode!=4:continue
  words=[x for x,y in pairs];assert all(y==0 for x,y in pairs);groups[name]=len(words)
  if name=='sqrt-special':special=words
  for start in range(0,max(1,len(words)),scope['LIMIT']):
   batch=words[start:start+scope['LIMIT']]
   add(name+'/original-batch-%06d'%start,batch,[len(batch)],origin=dict(original_case=name,start=start,stop=start+len(batch),original_batch_limit=scope['LIMIT']))
 assert len(cases)==8 and sum(groups.values())==236892 and len(groups)==6 and len(special)==40
 for i,w in enumerate(special):add('scalar-special-%02d'%i,[w],[],origin=dict(original_case='sqrt-special',index=i))
 for i,(shape,strides,offset) in enumerate([([2,5],[7,1],2),([2,2,3],[20,7,1],1),([2,2,2,3],[52,24,7,1],2)]):
  words=[special[(j+3*i)%len(special)] for j in range(math.prod(shape))]
  add('rank%d-full-padding-offset'%len(shape),words,shape,strides,offset,dict(group='explicit-public-geometry'))
 assert len(cases)==51
 return dict(schema=SCHEMA,original_oracle_sha256=ORIGINAL,original_sqrt_groups=groups,original_batch_limit=scope['LIMIT'],
  old_packet_strict55_failures_reclassified=False,original_five_sqrt_corpora_complete=True,
  host_expected_values_computed=False,native_executed=False,Torch_executed=False,cases=cases)
def summary(p):
 raw=json_bytes(p);r=p['cases']
 return dict(schema=SCHEMA,population_sha256=hashlib.sha256(raw).hexdigest(),population_bytes=len(raw),cases=len(r),
  elements=sum(len(x['logical_words']) for x in r),original_sqrt_elements=sum(p['original_sqrt_groups'].values()),
  original_sqrt_groups=p['original_sqrt_groups'],cases_by_rank={str(n):sum(len(x['shape'])==n for x in r) for n in range(5)},
  strided_cases=sum(x['strides'] is not None for x in r),output_oracles_computed=False)
