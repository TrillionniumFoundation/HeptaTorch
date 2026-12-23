import json,hashlib,stat,sys
from pathlib import Path
R=Path('/home/qq/heptatorch-c491-r41-recovery/HeptaTorch');D=R/'build/v30-original-f64-view-v1';P=D/'package';T=D/'target'
x=json.load(sys.stdin)
sha=lambda b:hashlib.sha256(b).hexdigest()
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
watch={}
def read(p,h):
 a=physical(p);b=p.read_bytes();assert a==physical(p)and sha(b)==h
 watch[str(p)]={'physical9':a,'sha256':h,'bytes':len(b)};return b
old=read(Path('/home/qq/heptatorch-r43-b2f3-original1175-9990/run_original.py'),'12d86ad9ed9862e84904dded0de93b9d0b22c2012082bd307f0f75a9b2a0ee63')
assert old==x['before'].encode()
new=old
for e in x['replacements']:
 a,b=e['before'].encode(),e['after'].encode();assert new.count(a)==e['count'];new=new.replace(a,b,e['count'])
assert new==x['after'].encode()
rev=new
for e in reversed(x['replacements']):
 a,b=e['before'].encode(),e['after'].encode();assert rev.count(b)==e['count'];rev=rev.replace(b,a,e['count'])
assert rev==old
rows=[(rel,R/path,h)for rel,path,h in x['products']]
accepted=[(rel,p,read(p,h))for rel,p,h in rows]
assert not D.exists();P.mkdir(parents=True)
def put(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(mode);assert p.read_bytes()==b and physical(p)[3]==1
put(P/'before.py',old);put(P/'run.py',new);put(P/'prepare.py',x['prepare'].encode())
binding={k:v for k,v in x.items()if k not in('before','after','prepare')}
binding.update(schema='heptatorch.v30.original-f64-five-product-bindings.v1',before={'bytes':len(old),'sha256':sha(old)},after={'bytes':len(new),'sha256':sha(new)},complete_byte_inverse=True,comparison_functions_and_fixtures_changed=False,source33_admitted=False,default_promoted=False)
put(P/'BINDING.json',(json.dumps(binding,indent=2,sort_keys=True)+'\n').encode())
copied={}
for rel,p,b in accepted:
 put(T/rel,b,stat.S_IMODE(p.stat().st_mode));copied[rel]={'source':str(p),'bytes':len(b),'sha256':sha(b)}
for p,r in watch.items():assert physical(Path(p))==r['physical9']and sha(Path(p).read_bytes())==r['sha256']
report={'status':'PASS_EXACT_PRODUCTS_AND_FIVE_BINDING_INVERSE','original_inputs':watch,'all_original_bytes_and_nine_fields_unchanged':True,'target':copied,'binding':binding}
put(P/'STAGING.json',(json.dumps(report,indent=2,sort_keys=True)+'\n').encode())
print(json.dumps({'status':report['status'],'run':binding['after']}),flush=True)
