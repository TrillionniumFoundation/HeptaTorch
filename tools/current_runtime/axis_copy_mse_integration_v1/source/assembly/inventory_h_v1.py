"""Inventory the authorized frozen joint root without executing its programs."""
import collections,gzip,hashlib,json,os,stat,sys
from pathlib import Path
F=Path('/var/tmp/HeptaTorch-root-env6-axis-copy-mse-fusion-v1')
P=Path('/var/tmp/HeptaTorch-joint-publication-v1')
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
P.mkdir(exist_ok=False)
for n in ('source','private','private/inventory-pages','inventory','staging','repository/tools/current_runtime/axis_copy_mse_integration_v1'):(P/n).mkdir(parents=True,exist_ok=True)
def encoded(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(p,v):
 b=v if isinstance(v,bytes) else encoded(v)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 return pin(b)
save(P/'source/inventory_h_v1.py',sys.orig_argv[sys.orig_argv.index('-c')+1].encode())
attrs=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
rows=[];excluded=[];types=collections.defaultdict(lambda:{'files':0,'bytes':0})
for base,dirs,files in os.walk(F,followlinks=False):
 dirs[:]=sorted(d for d in dirs if not d.startswith('.hepta-') and not (Path(base)/d).is_symlink())
 for name in sorted(files):
  p=Path(base)/name;relative=str(p.relative_to(F))
  if name.startswith('.hepta-'):
   excluded.append({'relative':relative,'reason':'tool-private sidecar; not opened or statted'});continue
  s=p.lstat()
  if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1:
   excluded.append({'relative':relative,'reason':'nonordinary file; not opened','mode':s.st_mode,'link_count':s.st_nlink});continue
  row={'relative':relative,'path':str(p),'bytes':s.st_size,'mode':stat.S_IMODE(s.st_mode),'physical_decimal':{k:str(getattr(s,k)) for k in attrs}}
  rows.append(row);key=relative.split('/')[0];types[key]['files']+=1;types[key]['bytes']+=s.st_size
rows.sort(key=lambda r:r['relative'])
full={'schema':'heptatorch.joint-publication.private-inventory.v1','root':str(F),'rows':rows,'excluded':excluded,'content_opened':False,'publication_classification_pending':True}
raw=encoded(full);fullpin=save(P/'private/inventory-v1.json.gz',gzip.compress(raw,compresslevel=1,mtime=0));assert gzip.decompress((P/'private/inventory-v1.json.gz').read_bytes())==raw
pages=[];current=[]
def flush():
 if not current:return
 name='%04d.json'%len(pages);b=encoded(current);assert len(b)<=60000
 pages.append({'name':name,**save(P/'private/inventory-pages'/name,b),'rows':len(current)})
 current.clear()
for row in rows:
 if current and len(encoded(current+[row]))>55000:flush()
 current.append(row)
flush()
summary={'schema':'heptatorch.joint-publication.inventory-summary.v1','status':'INVENTORIED_NOT_PUBLISHED','root':str(F),'files':len(rows),'bytes':sum(r['bytes'] for r in rows),'top_levels':dict(types),'root_files':[r for r in rows if '/' not in r['relative']],'page_index':pages,'full_private_inventory':fullpin,'excluded_count':len(excluded),'native_Torch_compiler_executed':False}
result=save(P/'inventory/summary-v1.json',summary)
print(json.dumps({'status':summary['status'],'files':len(rows),'bytes':summary['bytes'],'pages':len(pages),'summary':result},sort_keys=True),flush=True)
