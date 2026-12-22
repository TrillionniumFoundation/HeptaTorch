import pathlib,json,hashlib,stat,os,tarfile,io,time
F=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
P=pathlib.Path('/var/tmp/HeptaTorch-silu376-publication-r36-v1');S=P/'snapshot-v1';out=P/'complete-scientific-v1';out.mkdir(mode=0o700)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 return {k:getattr(s,k) for k in F}
def read(p,w=None,identity=None):
 before=ph(p);b=p.read_bytes();assert ph(p)==before and len(b)==before['st_size']
 if w is not None:assert pin(b)=={k:w[k] for k in ('bytes','sha256')},str(p)
 if identity is not None:assert before==identity,('current identity drift',str(p))
 return b,before
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert p.read_bytes()==b
 return {'path':str(p),**pin(b),'physical9':ph(p)}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
specs=[
('frozen-source-rows.json',S/'frozen-source-rows.json',4868576,'03553c19fed7f709fae174bb01022e53669aa4cb334108e0dcffcc1f974ee304'),
('source-observations.json',S/'source-observations.json',8302766,'4b37c7500e8da89c6ef2bef368f10ed92d9715a2ea7734d904956e5c60944562'),
('exact-byte-recovery-report.json',P/'exact-byte-recovery-v1/report.json',2877437,'a79e90e06d07941f2fc0013ff53cfcd795d9765e1bd540f593ac1399918b6328'),
('aggregate-recovery-report.json',P/'aggregate-recovery-v1/report.json',2873596,'4dfa67b623d867de046b48d4e382fa79d32a5a95fdf3e81c2fd2f2d933bf71d5'),
('handoff.json',S/'metadata/handoff.json',12896,'f400de8bd947fc932bacb08cdfa3c6479bd0247808592bbe3419a1d886b8fc1a'),
('inventory.json',S/'metadata/inventory.json',4331336,'3c9470f9421666ce3351368340d67bcad00f18df82b2d4d3d6265d138a3d4a03'),
('external-reference-ledger.json',S/'metadata/external-reference-ledger.json',40076,'e4ab81dab81f635bc9e00fc3822c8f19ac67dcd37054b9ec6ef0937e4deb04dd')]
meta=[];data={};began=time.monotonic()
for name,path,size,sha in specs:
 raw,current=read(path,{'bytes':size,'sha256':sha});data[name]=json.loads(raw);saved=write(out/'metadata'/name,raw);meta.append({'name':name,'source':str(path),'source_current_physical9':current,'saved':saved})
rows=data['frozen-source-rows.json']['files'];assert len(rows)==6604 and sum(r['bytes'] for r in rows)==150304046
mapping={}
for kind,key,field in [('preserved_frozen_original','source-observations.json','snapshot'),('exact_duplicate_recovery','exact-byte-recovery-report.json','recovered'),('exact_original_aggregate_reconstruction','aggregate-recovery-report.json','recovered')]:
 for row in data[key]['files']:
  source=row['source'];assert source not in mapping;mapping[source]={'kind':kind,'copy':row[field]}
assert len(mapping)==6604 and set(mapping)=={r['source'] for r in rows}
copied=[];members=[]
for i,r in enumerate(rows):
 choice=mapping[r['source']];old=choice['copy'];raw,current=read(pathlib.Path(old['path']),r,old['physical9']);assert stat.S_IMODE(current['st_mode'])==r['mode']
 target=out/'restored-inputs-v1'/r['path'];copy=write(target,raw,r['mode'])
 copied.append({'source':r['source'],'path':r['path'],'bytes':r['bytes'],'sha256':r['sha256'],'mode':r['mode'],'historical_physical9':r['physical'],'recovery_kind':choice['kind'],'recovery_input':{'path':old['path'],'physical9':current},'current':copy})
 members.append({'name':'restored-inputs-v1/'+r['path'],'source':copy,'mode':r['mode']})
 if (i+1)%2000==0:print(json.dumps({'phase':'complete-byte-exact-scope-copied','files':i+1},sort_keys=True),flush=True)
observations={'schema':'heptatorch.silu376.complete-scientific-recovery-observations.v1','files':copied,'metadata':meta,'historical_physical_identities_are_preserved_as_data':True,'every_current_copy_independently_verified':True,'old_roots_backfilled_or_modified':False}
obs=write(out/'current-source-observations.json',enc(observations))
manifest=write(out/'scientific-source-manifest.json',enc({'schema':'heptatorch.silu-f32.scientific-base.v1','files':rows,'logical_files':6604,'logical_bytes':150304046,'historical_identities_not_current_stat':True}))
for m in meta:members.append({'name':'metadata/'+m['name'],'source':m['saved'],'mode':0o600})
for name,spec in [('current-source-observations.json',obs),('scientific-source-manifest.json',manifest)]:members.append({'name':name,'source':spec,'mode':0o600})
members.sort(key=lambda r:r['name'])
archive=out/'complete-scientific-originals.tar.xz';assert not archive.exists()
with tarfile.open(archive,'w:xz',format=tarfile.PAX_FORMAT,preset=6) as tf:
 for m in members:
  raw,current=read(pathlib.Path(m['source']['path']),m['source'],m['source']['physical9']);ti=tarfile.TarInfo(m['name']);ti.size=len(raw);ti.mode=m['mode'];ti.uid=0;ti.gid=0;ti.uname='';ti.gname='';ti.mtime=0;tf.addfile(ti,io.BytesIO(raw))
os.chmod(archive,0o600)
with archive.open('rb') as f:os.fsync(f.fileno())
seen=[]
with tarfile.open(archive,'r:xz') as tf:
 for ti in tf:
  assert ti.isfile() and not ti.issym() and not ti.islnk()
  m=members[len(seen)];assert ti.name==m['name'] and ti.mode==m['mode'];raw=tf.extractfile(ti).read();assert pin(raw)=={k:m['source'][k] for k in ('bytes','sha256')};seen.append(ti.name)
assert len(seen)==len(members)==6613
for m in members:read(pathlib.Path(m['source']['path']),m['source'],m['source']['physical9'])
archive_bytes,archive_ph=read(archive)
report={'schema':'heptatorch.silu376.complete-scientific-snapshot.v1','status':'PASS_ALL_6604_ORIGINAL_FILES_AND_ARCHIVE_MEMBERS','files':6604,'scientific_bytes':150304046,'archive_members':len(members),'archive':{'path':str(archive),**pin(archive_bytes),'physical9':archive_ph},'manifest':manifest,'observations':obs,'complete_restored_root':str(out/'restored-inputs-v1'),'all_original_bytes_and_modes_match':True,'all_archive_members_fully_read_back':True,'current_nine_field_identities_rechecked':True,'historical_and_current_physical_identities_separate':True,'new_native_Torch_compiler_or_observer_execution':False,'new_scientific_coverage_claimed':False,'old_roots_backfilled_or_modified':False,'seconds':time.monotonic()-began}
rp=write(out/'report.json',enc(report))
print(json.dumps({'status':report['status'],'report':{k:rp[k] for k in ('path','bytes','sha256')},'archive':{k:report['archive'][k] for k in ('path','bytes','sha256')},'manifest':{k:manifest[k] for k in ('path','bytes','sha256')},'observations':{k:obs[k] for k in ('path','bytes','sha256')},'restored_root':report['complete_restored_root'],'files':6604,'scientific_bytes':150304046,'archive_members':len(members)},sort_keys=True))
