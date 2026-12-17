#!/usr/bin/env python3
"""Freeze every new 2925 cold artifact and all external build/reader source inputs."""
import gzip,hashlib,json,os,stat,tarfile,zipfile
from pathlib import Path
R=Path(__file__).resolve().parent
OUT=R/'archives';NAME='HeptaTorch_GeneralRank2925_RecapturedCold_Complete55Objects_Originals_v2'
def need(x,m):
 if not x:raise AssertionError(m)
def pin(p):
 with p.open('rb') as f:return dict(bytes=p.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def read(f):
 h=hashlib.sha256();n=0
 for b in iter(lambda:f.read(1048576),b''):h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def physical(p):
 s=p.lstat();d=dict(device=s.st_dev,inode=s.st_ino,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,mode=stat.S_IMODE(s.st_mode))
 if stat.S_ISREG(s.st_mode):d.update(type='file',**pin(p))
 elif stat.S_ISDIR(s.st_mode):d.update(type='directory',bytes=0)
 else:raise AssertionError('unexpected original member type '+str(p))
 return d
OUT.mkdir(exist_ok=False)
scopes=[('cold',R/'cold-v2'),('repo',R/'repo'),('cold-process',R/'cold-process'),('binding-process',R/'binding-process'),('inputs/parent2912.hepta',R/'restored2912/cold-root/cold/aggregate.hepta'),('inputs/stack-module-compiler',R/'restored2912/cold-root/cold/native/toolchain/stack-module-compiler'),('inputs/stack-linker-session',R/'restored2912/cold-root/cold/native/toolchain/stack-linker-session')]
names=['restore-parent.py','parent-restoration.json','original-parent-manifest.jsonl','restored-parent-path-map.json','support-restoration.json','git-materialization.json','check-binding.py','run-cold-recapture.py','pack-cold.py','cold-affinity.json','cold-inputs-before.json','cold-inputs-after.json','cold-observation.json','binding.json']
scopes += [(n,R/n) for n in names]
rows=[]
for prefix,source in scopes:
 need(source.exists(),'required complete scope '+str(source))
 paths=[source,*sorted(source.rglob('*'))] if source.is_dir() else [source]
 for p in paths:
  rel=prefix if p==source else prefix+'/'+str(p.relative_to(source))
  rows.append(dict(path=rel,source_path=str(p),**physical(p)))
need(len({r['path'] for r in rows})==len(rows),'unique archive paths')
inputs=json.loads((R/'cold-v2/inputs-before.json').read_bytes())
need(len(inputs)==17 and inputs==json.loads((R/'cold-v2/inputs-after.json').read_bytes()),'original seventeen complete inputs')
recorded={r['source_path']:r for r in rows if r['type']=='file'}
need(set(inputs)<=set(recorded),'all original outer build inputs covered')
for p,ident in inputs.items():need({k:recorded[p][k] for k in ('bytes','sha256')}==ident,'exact source coverage')
manifest=OUT/(NAME+'.manifest.jsonl')
manifest.write_text(''.join(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n' for r in rows))
archive=OUT/(NAME+'.tar.gz')
with archive.open('xb') as dest:
 with gzip.GzipFile(fileobj=dest,mode='wb',compresslevel=6,mtime=0) as gz:
  with tarfile.open(fileobj=gz,mode='w|',format=tarfile.PAX_FORMAT) as tf:
   for r in rows:
    ti=tarfile.TarInfo(r['path']);ti.mode=r['mode'];ti.mtime=r['mtime_ns']/1e9
    if r['type']=='directory':ti.type=tarfile.DIRTYPE;ti.size=0;tf.addfile(ti)
    else:
     ti.type=tarfile.REGTYPE;ti.size=r['bytes']
     with Path(r['source_path']).open('rb') as f:tf.addfile(ti,f)
count=0
with gzip.open(archive,'rb') as gz:
 with tarfile.open(fileobj=gz,mode='r|') as tf:
  for ti in tf:
   need(count<len(rows),'no extra member');r=rows[count]
   need(ti.name==r['path'] and ti.mode==r['mode'],'exact path and mode')
   if r['type']=='directory':need(ti.isdir(),'directory type')
   else:
    need(ti.isfile() and ti.size==r['bytes'],'exact regular member')
    need(read(tf.extractfile(ti))=={k:r[k] for k in ('bytes','sha256')},'entire member '+r['path'])
   count+=1
 need(count==len(rows),'exact complete member population')
 while gz.read(1048576):pass
for r in rows:need(physical(Path(r['source_path']))=={k:v for k,v in r.items() if k not in ('path','source_path')},'every physical input unchanged')
report=dict(status='PASS_COMPLETE_NEW2925_COLD_AND_BINDING_RAW_READBACK',scopes=[dict(name=n,source=str(p)) for n,p in scopes],entries=len(rows),files=sum(r['type']=='file' for r in rows),directories=sum(r['type']=='directory' for r in rows),raw_file_bytes=sum(r['bytes'] for r in rows),all_member_bytes_SHA256_modes_types_CRC_EOF=True,all_physical_inputs_before_after_unchanged=True,complete_original_outer_inputs=17,complete_cold_included_without_exclusions=True,archive=dict(name=archive.name,**pin(archive)),manifest=dict(name=manifest.name,**pin(manifest)),producer=pin(Path(__file__)),application_cases_executed=0,Torch_cases_executed=0,old60224_full_raw_lost_preserved=True)
verification=OUT/(NAME+'.verification.json');save(verification,report)
zip_path=OUT/(NAME+'.zip');parts=[archive,manifest,verification]
with zipfile.ZipFile(zip_path,'x',compression=zipfile.ZIP_STORED,allowZip64=True) as z:
 for p in parts:z.write(p,p.name)
with zipfile.ZipFile(zip_path) as z:
 need(z.namelist()==[p.name for p in parts],'three exact ZIP members')
 for p in parts:
  with z.open(p.name) as f:need(read(f)==pin(p),'whole ZIP member and CRC')
 need(z.testzip() is None,'all ZIP CRC')
ready=dict(status='PASS_COMPLETE_NEW2925_COLD_RAW_READY_FOR_LIBRARY',path=str(zip_path),**pin(zip_path),entries=report['entries'],files=report['files'],raw_file_bytes=report['raw_file_bytes'],complete_original_outer_inputs=17,Library_created=False,application_cases_executed=0)
save(OUT/'archive-ready.json',ready);print(json.dumps(ready),flush=True)
