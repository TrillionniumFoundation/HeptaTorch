#!/usr/bin/env python3
"""Read only the terminated public224 failure and exact current public query functions."""
import ast, collections, gzip, hashlib, json, os, re, shutil, stat, sys
from pathlib import Path
OUT=Path('/tmp/HeptaTorch-public-cumsum224-initial-query-diagnostic-v1')
SOURCE=Path('/tmp/HeptaTorch-public-float-cumsum3604-native-H-v2/native-sampled-v1/build/source/aggregate.hepta')
RUN=Path('/tmp/HeptaTorch-public-float-cumsum224-native-H-v1')
PINS={
 'source':(11631346,'6008bd176cd43fba37325c0307fe43ec8e7fbe2a07879d2a6c7b351c7658e940'),
 'report':(1551641,'b3348c956cbded87501304b911bf93b1837082fc7ed843c6f6e506db95aaca0c'),
 'outer':(16904,'e458e45424ada0d7fae1f63ee975d8556de7b4040bbcaada54d7cc9f44d61774')}
def need(v,s):
 if not v:raise ValueError(s)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,k):
 before=p.stat();need(stat.S_ISREG(before.st_mode),'regular '+str(p))
 b=p.read_bytes();after=p.stat()
 need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),'stable '+str(p))
 need((len(b),hashlib.sha256(b).hexdigest())==PINS[k],'entire '+k)
 return b
def save(name,b):
 p=OUT/name
 with p.open('xb') as f:f.write(b)
 return dict(path=str(p),**pin(b))
def js(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
need(not OUT.exists(),'new independent output')
mem=[int(l.split()[1])*1024 for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:')]
need(len(mem)==1 and mem[0]>=512*(1<<20) and shutil.disk_usage('/tmp').free>=512*(1<<20),'small pure-reader resource reserve')
OUT.mkdir()
raw=read(RUN/'native/report.json','report');outer=read(RUN/'report.json','outer');source=read(SOURCE,'source')
obj=json.loads(raw);need(len(obj['cases'])==224,'entire original224 census')
rows=[];counts=collections.Counter()
for row in obj['cases']:
 details=None
 if row.get('error','').rfind('AssertionError: ')>=0:
  suffix=row['error'].rsplit('AssertionError: ',1)[1].strip()
  try:details=ast.literal_eval(suffix)
  except (SyntaxError,ValueError):pass
 fields=[]
 if isinstance(details,dict) and isinstance(details.get('actual'),dict) and isinstance(details.get('expected'),dict):
  fields=[k for k in sorted(set(details['actual'])|set(details['expected'])) if details['actual'].get(k)!=details['expected'].get(k)]
 rule=details.get('rule') if isinstance(details,dict) else None
 counts[(row['status'],rule,tuple(fields))]+=1
 rows.append(dict(index=row['index'],status=row['status'],checks=row['checks'],frames=row['frames'],difference_fields=fields,details=details,error=row.get('error'),process=row.get('process')))
matches=list(re.finditer(rb'(?m)^fn ([A-Za-z_][A-Za-z0-9_]*)',source));need(len(matches)==3604,'complete actual3604 function census')
bodies={}
for i,m in enumerate(matches):
 end=matches[i+1].start() if i+1<len(matches) else len(source)
 body=source[m.start():end];name=m.group(1).decode()
 if 'query' in name or name in {'command','rankn_command','u1524_rankn_command','dtype_command','typed_metadata','tensor_is_leaf','is_leaf','u1524_rankn_metadata','rankn_created_result'}:
  bodies[name]=dict(**pin(body),body=body.decode())
selected=dict(schema='heptatorch.current3604.public-query-complete-functions.v1',source=dict(path=str(SOURCE),**pin(source)),functions=bodies)
small=dict(schema='heptatorch.public-cumsum224.terminated-initial-query-diagnostic.v1',status='READ_COMPLETE_ORIGINAL_FAILURE',Torch_executed=False,native_executed=False,original_job='1a28aa2f9f3-774e-6330',source=pin(source),original_report=pin(raw),original_outer=pin(outer),case_count=len(rows),passed=sum(r['status']=='PASS' for r in rows),failed=sum(r['status']!='PASS' for r in rows),frames=sum(r['frames'] for r in rows),checks=sum(r['checks'] for r in rows),classifications=[dict(status=k[0],rule=k[1],fields=list(k[2]),count=v) for k,v in sorted(counts.items(),key=str)],query_functions=list(bodies))
files=[save('original-native-report.json.gz',gzip.compress(raw,mtime=0)),save('original-outer-report.json',outer),save('all224-failure-details.json.gz',gzip.compress(js(rows),mtime=0)),save('complete-public-query-functions.json.gz',gzip.compress(js(selected),mtime=0))]
small['files']=files;save('report.json',js(small))
need(read(RUN/'native/report.json','report')==raw and read(RUN/'report.json','outer')==outer and read(SOURCE,'source')==source,'all original bytes unchanged')
print(json.dumps(small,sort_keys=True),flush=True)
