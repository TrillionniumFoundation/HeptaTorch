"""Inventory fixed weighted scientific originals without changing them."""
import gzip,hashlib,io,json,os,re,stat,sys,tarfile,time
from pathlib import Path
W=Path('/var/tmp/HeptaTorch-root-weighted-mse-v1')
P=Path('/var/tmp/HeptaTorch-weighted-publication-v1')
PHYSICAL=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
TOP=('candidate-v2','candidate-v3','candidate-v4-square-layout-native','candidate-v5-sum7-owned-view','candidate-v6-combined-layout','compare173-baseline-v1','compare173-candidate-v1-v1','frozen-v1','inspect-v2','inspect.py','layout-diagnostic9-v1','native-source-extra-v1','native-source-layout2-v1','native-source-review-v1','native173-baseline-v1','native173-candidate-v1-v1','native173-controller-v1','prepare-v1-input.json','prepare-v1.py','torch-functional-mse.py','torch173-control-v1','wire173-baseline-v1','wire173-candidate-v1-v1')
TOKENS=re.compile(rb'"(ssh_target|launch_nonce|request_fingerprint|audit_recorded)"\s*:')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 return {k:str(getattr(s,k))for k in PHYSICAL}
def save(p,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 return pin(b)
archive_cache={}
def scan(name,b,depth=0):
 assert depth<=5
 if name.endswith(('.json','.jsonl')):
  return [{'member':name,'marker':x.decode()}for x in sorted(set(TOKENS.findall(b)))]
 if name.endswith('.json.gz'):
  return scan(name[:-3],gzip.decompress(b),depth+1)
 if name.endswith(('.tar.xz','.tar.gz','.tgz','.tar')):
  sha=hashlib.sha256(b).hexdigest()
  if sha in archive_cache:return archive_cache[sha]
  hits=[]
  with tarfile.open(fileobj=io.BytesIO(b),mode='r:*')as tf:
   seen=set()
   for m in tf:
    assert m.isfile() and m.name not in seen;seen.add(m.name)
    if m.name.endswith(('.json','.jsonl','.json.gz','.tar.xz','.tar.gz','.tgz','.tar')):
     x=tf.extractfile(m).read();assert len(x)==m.size
     hits.extend(scan(m.name,x,depth+1))
  archive_cache[sha]=hits;return hits
 return []
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
P.mkdir(exist_ok=False);(P/'source').mkdir();(P/'private').mkdir();start=time.monotonic()
save(P/'source/inventory_weighted_fixed_v1.py',sys.orig_argv[sys.orig_argv.index('-c')+1].encode())
rows=[];ledger={}
for top in TOP:
 root=W/top;assert root.exists()
 paths=[root]if root.is_file()else sorted(x for x in root.rglob('*')if x.is_file())
 for p in paths:
  ph=physical(p);b=p.read_bytes();assert physical(p)==ph
  rel=p.relative_to(W).as_posix();hits=scan(rel,b)
  rows.append({'path':str(p),'relative':rel,**pin(b),'mode':stat.S_IMODE(int(ph['st_mode'])),'physical':ph,'private_markers':hits})
  ledger[str(p)]=ph
assert all(physical(Path(p))==ph for p,ph in ledger.items())
result={'schema':'heptatorch.weighted173.fixed-scientific-inventory.v1','root':str(W),'fixed_top_levels':TOP,'files':len(rows),'bytes':sum(r['bytes']for r in rows),'rows':rows,'all_sources_unchanged':True,'private_marker_scan_is_explicit_not_general_secret_detection':True,'native_Torch_compiler_executed':False}
ip=save(P/'private/weighted-fixed-inventory-v1.json',result)
summary={'status':'PASS_WEIGHTED_FIXED_ORIGINALS_INVENTORY','files':len(rows),'bytes':result['bytes'],'inventory':ip,'private_candidates':[{'relative':r['relative'],'bytes':r['bytes'],'markers':r['private_markers']}for r in rows if r['private_markers']],'seconds':time.monotonic()-start}
save(P/'private/weighted-fixed-inventory-v1-summary.json',summary)
print(json.dumps(summary,sort_keys=True))
