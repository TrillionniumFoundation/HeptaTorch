import pathlib,json,hashlib,stat,os,time
F=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
P=pathlib.Path('/var/tmp/HeptaTorch-silu376-publication-r36-v1');P.mkdir(mode=0o700)
out=P/'snapshot-v1';out.mkdir(mode=0o700)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 return {k:getattr(s,k) for k in F}
def read(p,want=None):
 before=ph(p);b=p.read_bytes();assert ph(p)==before and len(b)==before['st_size']
 if want is not None:assert pin(b)=={k:want[k] for k in ('bytes','sha256')},str(p)
 return b,before
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert p.read_bytes()==b
 return {'path':str(p),**pin(b),'physical9':ph(p)}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
metadata=[('handoff.json','/var/tmp/HeptaTorch-silu-f32-handoff-v1/handoff.json',12896,'f400de8bd947fc932bacb08cdfa3c6479bd0247808592bbe3419a1d886b8fc1a'),('inventory.json','/var/tmp/HeptaTorch-silu-f32-handoff-v1/inventory.json',4331336,'3c9470f9421666ce3351368340d67bcad00f18df82b2d4d3d6265d138a3d4a03'),('external-reference-ledger.json','/var/tmp/HeptaTorch-silu-f32-handoff-v1/external-reference-ledger.json',40076,'e4ab81dab81f635bc9e00fc3822c8f19ac67dcd37054b9ec6ef0937e4deb04dd')]
saved={};meta=[];began=time.monotonic()
for name,source,size,sha in metadata:
 raw,current=read(pathlib.Path(source),{'bytes':size,'sha256':sha});copy=write(out/'metadata'/name,raw);saved[name]=json.loads(raw);meta.append({'source':source,'source_current_physical9':current,'snapshot':copy});print(json.dumps({'phase':'metadata-preserved','name':name,**pin(raw)},sort_keys=True),flush=True)
inventory=saved['inventory.json'];ledger=saved['external-reference-ledger.json'];owned=inventory['files'];external=[r for r in ledger['references'] if r['kind']=='regular_file'];rows=owned+external
assert len(owned)==6558 and sum(r['bytes'] for r in owned)==77505381
assert len(external)==46 and sum(r['bytes'] for r in external)==72798665 and len(rows)==6604
assert len({r['path'] for r in rows})==len(rows)
missing=[];changed=[];copied=[];input_rows=[]
for index,r in enumerate(rows):
 source=r['path'];p=pathlib.Path(source);assert p.is_absolute() and str(p)==source and '..' not in p.parts
 old=r['physical9'];assert set(old)==set(F) and all(type(old[k])is int for k in F)
 input_rows.append({'source':source,'path':'originals/'+source.lstrip('/'),'bytes':r['bytes'],'sha256':r['sha256'],'mode':stat.S_IMODE(old['st_mode']),'physical':{k:str(old[k]) for k in F},'scope':'owned' if index<len(owned) else 'external_regular'})
 try:raw,current=read(p,r)
 except FileNotFoundError:
  missing.append({'source':source,**{k:r[k] for k in ('bytes','sha256')},'historical_physical9':old,'observation':'source_missing_during_individual_capture'});continue
 if current!=old:
  changed.append({'source':source,**pin(raw),'historical_physical9':old,'current_physical9':current,'observation':'exact_frozen_bytes_but_physical_identity_differs'});continue
 target=out/'inputs'/'originals'/source.lstrip('/');copy=write(target,raw,stat.S_IMODE(old['st_mode']))
 copied.append({'source':source,'source_observed_physical9':current,'historical_physical9':old,'snapshot':copy})
 if (index+1)%2000==0:print(json.dumps({'phase':'available-frozen-files-copied','scanned':index+1,'copied':len(copied),'missing':len(missing),'changed':len(changed)},sort_keys=True),flush=True)
for r in copied:
 p=pathlib.Path(r['snapshot']['path']);raw,current=read(p,r['snapshot']);assert current==r['snapshot']['physical9']
for item in meta:
 raw,current=read(pathlib.Path(item['snapshot']['path']),item['snapshot']);assert current==item['snapshot']['physical9']
observations={'schema':'heptatorch.silu376.current-source-snapshot-observations.v1','metadata':meta,'files':copied,'missing':missing,'changed_exact_bytes':changed,'source_scope_atomic_snapshot':False,'every_present_source_individually_checked_before_and_after':True,'all_snapshot_bytes_and_nine_physical_fields_rechecked':True,'historical_physical_identities_preserved_separately':True,'old_directories_backfilled_or_modified':False}
op=write(out/'source-observations.json',enc(observations));mp=write(out/'frozen-source-rows.json',enc({'files':input_rows}))
report={'schema':'heptatorch.silu376.available-inputs-preservation-result.v1','status':'CAPTURED_AVAILABLE_FROZEN_INPUTS_WITH_EXPLICIT_GAPS' if missing or changed else 'CAPTURED_ALL_FROZEN_INPUTS','expected_files':len(rows),'copied_files':len(copied),'copied_bytes':sum(r['snapshot']['bytes'] for r in copied),'missing':missing,'changed_exact_bytes':changed,'frozen_rows':mp,'observations':op,'metadata':meta,'new_native_Torch_compiler_execution':False,'publication_qualification_claimed':False,'old_directories_backfilled_or_modified':False,'seconds':time.monotonic()-began}
rp=write(out/'report.json',enc(report));print(json.dumps({'report':{k:rp[k] for k in ('path','bytes','sha256')},'status':report['status'],'copied_files':len(copied),'copied_bytes':report['copied_bytes'],'missing':[{k:r[k] for k in ('source','bytes','sha256')} for r in missing],'changed_count':len(changed),'frozen_rows':{k:mp[k] for k in ('path','bytes','sha256')}},sort_keys=True))
