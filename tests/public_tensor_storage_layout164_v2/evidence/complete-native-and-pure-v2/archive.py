import gzip,hashlib,io,json,pathlib,stat,tarfile
R=pathlib.Path('/run/heptatorch-public-storage-layout164-recovery-v2');O=R/'complete-primary-v2';O.mkdir(exist_ok=False)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink();b=p.read_bytes();z=p.lstat()
 assert len(b)==a.st_size and all(getattr(a,k)==getattr(z,k)for k in ('st_dev','st_ino','st_mode','st_size','st_nlink','st_mtime_ns','st_ctime_ns'))
 return b,stat.S_IMODE(a.st_mode)
records={};data={}
for group in ['package','source-v2','native-v2','pure-v2']:
 for p in sorted((R/group).rglob('*')):
  if p.is_dir():continue
  n=p.relative_to(R).as_posix();b,m=read(p);records[n]=dict(pin(b),mode=m);data[n]=b
n=json.loads(data['native-v2/report.json']);p=json.loads(data['pure-v2/report.json'])
assert n['status']==p['status']=='PASS' and n['rows']==p['rows']
assert n['cases']==p['cases']==n['passed']==p['passed']==164 and n['failed']==p['failed']==0
assert n['frames']==p['frames']==9094 and n['checks']==p['checks']==25164
assert n['native']==p['native']=={'bytes':12996608,'sha256':'b795bfe99ec44a177824dddde1f26b9a8974e79d1c9c16c852bd35e546781bbf'}
assert n['source']==p['source']=={'bytes':11127891,'sha256':'0329583049dda01ce51c3778cb8efd3bae4f070b6add88a62316b72471e252a7'}
for row in n['rows']:
 d='native-v2/case-%03d/'%row['index'];assert json.loads(data[d+'result.json'])==row
 t=json.loads(data[d+'transport.json']);assert t==row['process']
 assert t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and not t['forced_cleanup']
 for name,want in t['streams'].items():assert pin(data[d+name])==want
 assert not data[d+'stderr.bin'] and not data[d+'stdout.tail.bin']
manifest={'schema':'heptatorch.storage164.complete-originals.v2','scope':'Full original public164 native and exact pure replay on reconstructed b795 image. ELF/object bytes excluded. No Owner/full35 qualification.','files':records,'native_report':pin(data['native-v2/report.json']),'pure_report':pin(data['pure-v2/report.json']),'cases':164,'frames':9094,'checks':25164,'all_results_equal':True}
mb=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode();tar=io.BytesIO()
with tarfile.open(fileobj=tar,mode='w',format=tarfile.USTAR_FORMAT)as t:
 for name,b,m in [('archive-manifest.json',mb,0o644)]+[(name,data[name],records[name]['mode'])for name in sorted(records)]:
  q=tarfile.TarInfo(name);q.size=len(b);q.mode=m;q.uid=q.gid=0;q.mtime=0;t.addfile(q,io.BytesIO(b))
whole=tar.getvalue();compressed=gzip.compress(whole,compresslevel=9,mtime=0)
(O/'complete-native-and-pure.tar.gz').write_bytes(compressed);(O/'archive-manifest.json').write_bytes(mb)
for name,want in records.items():
 b,m=read(R/name);assert pin(b)=={k:want[k]for k in ('bytes','sha256')} and m==want['mode']
r={'status':'PASS_COMPLETE_STORAGE164_ORIGINAL_ARCHIVE','files':len(records),'members':len(records)+1,'archive':pin(compressed),'tar':pin(whole),'archive_manifest':pin(mb),'native_report':manifest['native_report'],'pure_report':manifest['pure_report'],'cases':164,'frames':9094,'checks':25164,'all_originals_unchanged':True,'full_original_results_equal':True,'original14_qualified':False,'Owner_qualified':False}
(O/'report.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(json.dumps(r))
