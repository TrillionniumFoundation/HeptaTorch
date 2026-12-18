import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=Path('/dev/shm/heptatorch-typed-view-public2939-c10d-v2/source-admission-v3/aggregate.hepta')
raw=PARENT.read_bytes();assert len(raw)==9720581 and hashlib.sha256(raw).hexdigest()=='74764611917fe95fc1edb7b30a5724e7689686449aca4e52507b36e97b421f44'
pattern=re.compile(r'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',re.M);parent=raw.decode('ascii');bodies={m[1]:m[0]for m in pattern.finditer(parent)};assert len(bodies)==2939
exec(compile((HERE/'emitlib.py').read_bytes(),str(HERE/'emitlib.py'),'exec'))
helpers={};changes={};inverses=[]
def rename(body,old,new):
 assert body.startswith('fn '+old+'(');return body.replace('fn '+old+'(','fn '+new+'(',1)
def derived(old,new,edits):
 body=rename(bodies[old],old,new);steps=[]
 for a,b,n in edits:
  assert body.count(a)==n,(old,a,body.count(a));body=body.replace(a,b);steps.append(dict(before=a,after=b,count=n))
 inverse=body
 for e in reversed(steps):
  assert inverse.count(e['after'])==e['count'];inverse=inverse.replace(e['after'],e['before'])
 assert rename(inverse,new,old)==bodies[old];inverses.append(dict(original=old,adapted=new,edits=steps,complete_inverse=True));return body
def emit(f):helpers[f.name]=f.finish()
def alias(name):return 'leafov1_old_'+name
for phase in ('geometry.py','table.py','scatter.py','normalize.py'):
 path=HERE/phase;exec(compile(path.read_bytes(),str(path),'exec'))
source=parent;patches=[]
for name,new in changes.items():
 old=bodies[name];previous=rename(old,name,alias(name));replacement=previous+new;assert source.count(old)==1;source=source.replace(old,replacement,1);patches.append((old,replacement))
suffix=''.join(helpers.values());source+=suffix;inverse=source[:-len(suffix)]
for old,new in reversed(patches):assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
assert inverse==parent
(HERE/'kernels.hepta').write_text(''.join(changes.values())+suffix);(HERE/'aggregate.hepta').write_text(source)
(HERE/'derivation.json').write_text(json.dumps(dict(parent_sha256=hashlib.sha256(raw).hexdigest(),source_sha256=hashlib.sha256(source.encode()).hexdigest(),source_bytes=len(source),changed_original=list(changes),new_helpers=list(helpers),complete_parent_inverse=True,function_derivations=inverses,native_executed=False),sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status='COMPOSED_COMPLETE_PARENT_INVERSE_SOURCE_ONLY',bytes=len(source),functions=len(list(pattern.finditer(source))),changed=list(changes),helpers=len(helpers))))
