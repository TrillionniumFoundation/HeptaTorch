#!/usr/bin/env python3
"""Extract exact ordinary public leaf-query ABI; never executes the candidate."""
import hashlib,json,re,gzip,stat,shutil
from pathlib import Path
OUT=Path('/tmp/HeptaTorch-public-cumsum224-leaf-ABI-source-v1')
P=Path('/tmp/HeptaTorch-public-float-cumsum3604-native-H-v2/native-sampled-v1/build/source/aggregate.hepta')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
mem=[int(l.split()[1])*1024 for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:')]
need(not OUT.exists() and len(mem)==1 and mem[0]>=512*(1<<20) and shutil.disk_usage('/tmp').free>=512*(1<<20),'new output and original small source reserve')
raw=P.read_bytes();need(pin(raw)==dict(bytes=11631346,sha256='6008bd176cd43fba37325c0307fe43ec8e7fbe2a07879d2a6c7b351c7658e940'),'whole actual3604')
marks=list(re.finditer(rb'(?m)^fn ([A-Za-z_][A-Za-z0-9_]*)',raw));need(len(marks)==3604,'whole census')
bodies={m.group(1).decode():raw[m.start():marks[i+1].start() if i+1<len(marks) else len(raw)] for i,m in enumerate(marks)}
names=sorted(n for n in bodies if any(s in n for s in ('leaf','metadata','retained','dtype_info')))
roots=sorted(n for n,b in bodies.items() if ('command' in n and re.search(rb'\{"value":\s*96\}',b)) or n in {'retained_enabled','rankn_write_query','rankn_adview_common_write_query'} or 'is_leaf' in n or 'metadata' in n)
selected=set(roots)
for depth in range(3):
 for n in list(selected):
  for c in re.findall(rb'\{"function":"([^"]+)"\}',bodies[n]):
   c=c.decode()
   if c in bodies and c not in {'getw','getr','dptr','putw','terror','so_uget','so_uput'}:selected.add(c)
need(len(selected)<500,'bounded exact ABI source closure')
obj=dict(schema='heptatorch.current3604.public-leaf-ABI-source.v1',source=dict(path=str(P),**pin(raw)),roots=roots,related_names=names,functions={n:dict(**pin(bodies[n]),body=bodies[n].decode()) for n in sorted(selected)})
OUT.mkdir();data=(json.dumps(obj,sort_keys=True,indent=2)+'\n').encode();gz=gzip.compress(data,mtime=0)
(OUT/'complete-functions.json').write_bytes(data);(OUT/'complete-functions.json.gz').write_bytes(gz)
report=dict(status='PASS_COMPLETE_SOURCE_EXTRACTION_ONLY',Torch_executed=False,native_executed=False,source=pin(raw),roots=roots,related_names=names,function_count=len(selected),raw=pin(data),gzip=pin(gz),output=str(OUT))
(OUT/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
need(P.read_bytes()==raw,'whole source unchanged')
print(json.dumps(report,sort_keys=True),flush=True)
