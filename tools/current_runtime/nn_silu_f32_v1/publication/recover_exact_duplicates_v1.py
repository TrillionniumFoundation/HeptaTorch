import pathlib,json,hashlib,stat,os,tarfile,io,sys
F=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
P=pathlib.Path('/var/tmp/HeptaTorch-silu376-publication-r36-v1');S=P/'snapshot-v1';out=P/'exact-byte-recovery-v1';out.mkdir(mode=0o700)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 return {k:getattr(s,k) for k in F}
def read(p,w=None,identity=None):
 before=ph(p);b=p.read_bytes();assert ph(p)==before and len(b)==before['st_size']
 if w is not None:assert pin(b)=={k:w[k] for k in ('bytes','sha256')},str(p)
 if identity is not None:assert before==identity,('changed current source identity',str(p))
 return b,before
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert p.read_bytes()==b
 return {'path':str(p),**pin(b),'physical9':ph(p)}
spec=[('report.json',792923,'2c151c6e9f9d876f05188b1ec770e5340e3b447e29a9adf5d6a173feb21b0dbb'),('source-observations.json',8302766,'4b37c7500e8da89c6ef2bef368f10ed92d9715a2ea7734d904956e5c60944562'),('frozen-source-rows.json',4868576,'03553c19fed7f709fae174bb01022e53669aa4cb334108e0dcffcc1f974ee304')]
inputs={};input_pins={}
for name,size,sha in spec:
 b,p=read(S/name,{'bytes':size,'sha256':sha});inputs[name]=json.loads(b);input_pins[name]={'bytes':size,'sha256':sha,'current_physical9':p}
report=inputs['report.json'];observations=inputs['source-observations.json'];frozen={r['source']:r for r in inputs['frozen-source-rows.json']['files']}
assert report['expected_files']==6604 and report['copied_files']==5316 and not report['changed_exact_bytes']
missing=report['missing'];assert len(missing)==1288
wanted={(r['sha256'],r['bytes']) for r in missing};candidates={};cache={};origins={};unavailable=[]
for r in observations['files']:
 key=(r['snapshot']['sha256'],r['snapshot']['bytes'])
 if key in wanted:candidates.setdefault(key,[]).append(r)
for key,group in candidates.items():
 for r in group:
  p=pathlib.Path(r['snapshot']['path'])
  try:b,current=read(p,r['snapshot'],r['snapshot']['physical9'])
  except FileNotFoundError:unavailable.append({'path':str(p),'kind':'retained_snapshot_missing'});continue
  cache[key]=b;origins[key]={'kind':'verified_duplicate_in_retained_silu_snapshot','snapshot_source':r['source'],'current_source':str(p),'current_physical9':current,**pin(b)};break
qpin={'bytes':73638406,'sha256':'ba701ca892dffbff2204e03bc88efcb7ebc2597d907ce86badc917d3f355526e'};q=None;qobs=None
qpaths=[pathlib.Path('/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-publication-v1/payload-v1/manifest.json'),pathlib.Path('/var/tmp/HeptaTorch-joint3892-scientific-recovery-r36-v3/scientific-manifest.json')]
for p in qpaths:
 try:b,current=read(p,qpin)
 except FileNotFoundError:unavailable.append({'path':str(p),'kind':'known_joint_manifest_copy_missing'});continue
 q=json.loads(b);qobs={'path':str(p),**qpin,'current_physical9':current};break
if q is not None:
 assert q['schema']=='heptatorch.abs-softplus-logsigmoid-joint.scientific-base.v1' and len(q['files'])==96765
 qby={}
 for r in q['files']:
  key=(r['sha256'],r['bytes'])
  if key in wanted and key not in cache:qby.setdefault(key,[]).append(r)
 for key,group in qby.items():
  atom=pathlib.Path('/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-publication-v1/payload-v1/atoms')/key[0]
  choices=[(atom,'verified_joint_payload_atom',group[0])]+[(pathlib.Path('/var/tmp/HeptaTorch-joint3892-scientific-recovery-r36-v3/restored-inputs-v1')/r['path'],'verified_joint_recovery_copy',r) for r in group]
  for p,kind,r in choices:
   try:b,current=read(p,{'bytes':key[1],'sha256':key[0]})
   except FileNotFoundError:unavailable.append({'path':str(p),'kind':'known_joint_matching_copy_missing'});continue
   cache[key]=b;origins[key]={'kind':kind,'joint_manifest':qpin,'joint_original_source':r['source'],'current_source':str(p),'current_physical9':current,**pin(b)};break
for r in observations['files']:
 if not r['source'].endswith(('.tar.xz','.tar.gz','.tgz','.tar')):continue
 if wanted.issubset(cache):break
 p=pathlib.Path(r['snapshot']['path'])
 try:b,current=read(p,r['snapshot'],r['snapshot']['physical9'])
 except FileNotFoundError:unavailable.append({'path':str(p),'kind':'retained_archive_missing'});continue
 with tarfile.open(fileobj=io.BytesIO(b),mode='r:*') as archive:
  for member in archive:
   if not member.isfile():continue
   name=pathlib.PurePosixPath(member.name);assert not name.is_absolute() and '..' not in name.parts and str(name)==member.name
   sizes={k[1] for k in wanted if k not in cache}
   if member.size not in sizes:continue
   body=archive.extractfile(member).read();assert len(body)==member.size;key=(hashlib.sha256(body).hexdigest(),len(body))
   if key in wanted and key not in cache:cache[key]=body;origins[key]={'kind':'exact_member_of_retained_frozen_archive','archive_original_source':r['source'],'current_archive':str(p),'archive_pin':pin(b),'archive_current_physical9':current,'member':member.name,**pin(body)}
recovered=[];unresolved=[]
for r in missing:
 key=(r['sha256'],r['bytes']);old=frozen[r['source']]
 assert {k:old[k] for k in ('bytes','sha256')}=={k:r[k] for k in ('bytes','sha256')} and old['physical']=={k:str(r['historical_physical9'][k]) for k in F}
 if key not in cache:unresolved.append(r);continue
 body=cache[key];assert pin(body)=={k:r[k] for k in ('bytes','sha256')}
 target=out/'inputs'/old['path'];assert '..' not in pathlib.PurePosixPath(old['path']).parts and not pathlib.PurePosixPath(old['path']).is_absolute()
 copy=write(target,body,old['mode']);recovered.append({'source':r['source'],'historical_physical9':r['historical_physical9'],'recovery_origin':origins[key],'recovered':copy})
for r in recovered:
 b,current=read(pathlib.Path(r['recovered']['path']),r['recovered'],r['recovered']['physical9']);assert stat.S_IMODE(current['st_mode'])==frozen[r['source']]['mode']
result={'schema':'heptatorch.silu376.exact-byte-duplicate-recovery.v1','status':'ALL_INITIAL_MISSING_FROZEN_BYTES_RECOVERED' if not unresolved else 'UNRESOLVED_FROZEN_BYTE_GAPS_REMAIN','expected_files':6604,'retained_snapshot_files':5316,'initial_missing_files':len(missing),'recovered_files':len(recovered),'recovered_bytes':sum(r['recovered']['bytes'] for r in recovered),'unresolved':unresolved,'source_unavailable_observations':unavailable,'input_pins':input_pins,'joint_manifest_input':qobs,'files':recovered,'all_recovered_bytes_modes_and_current_nine_fields_verified':True,'historical_physical_identities_preserved_separately':True,'old_directories_backfilled_or_modified':False,'new_native_Torch_compiler_execution':False,'new_numeric_qualification_claimed':False,'recovery_interpreter':sys.version}
rp=write(out/'report.json',enc(result));counts={}
for r in recovered:counts[r['recovery_origin']['kind']]=counts.get(r['recovery_origin']['kind'],0)+1
print(json.dumps({'report':{k:rp[k] for k in ('path','bytes','sha256')},'status':result['status'],'initial_missing':len(missing),'recovered':len(recovered),'recovered_bytes':result['recovered_bytes'],'unresolved_count':len(unresolved),'origin_counts':counts,'unresolved_sample':[{k:r[k] for k in ('source','bytes','sha256')} for r in unresolved[:20]]},sort_keys=True))
