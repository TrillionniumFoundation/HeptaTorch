from pathlib import Path
import hashlib,io,json,lzma,os,stat,sys,tarfile,time
R=Path('/home/qq/heptatorch-c491-r41-recovery/HeptaTorch');D=R/'build/v32-v4-release'
spec=json.load(sys.stdin);name=spec['name'];assert name.replace('-','').isalnum()
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
def save(p,b):
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1,str(p)
 raw=p.read_bytes();z=p.lstat();f=lambda x:{k:str(getattr(x,k))for k in FIELDS}
 assert f(a)==f(z),str(p)
 return raw,{**pin(raw),'physical':f(z),'mode':stat.S_IMODE(z.st_mode)}
started=time.monotonic();save(D/(name+'-request.json'),enc(spec));paths={}
def add(p,arc=None):
 assert p.exists(),str(p)
 if p.is_dir():
  assert not p.is_symlink(),str(p)
  for q in sorted(p.rglob('*')):
   if q.is_dir():assert not q.is_symlink(),str(q);continue
   add(q)
 else:
  n=arc if arc is not None else str(p.relative_to(R));assert not n.startswith('/')and '..'not in Path(n).parts
  assert n not in paths or paths[n]==p,n
  paths[n]=p
for n in spec['roots']:add(R/n)
for p in spec.get('extra_paths',[]):add(Path(p))
for pattern in spec.get('build_globs',[]):
 for p in sorted((R/'build').glob(pattern)):
  if any(z in p.name for z in spec.get('exclude_names_containing',[])):continue
  add(p)
job_records={}
for jid in spec.get('jobs',[]):
 J=Path('/home/qq/.local/state/hepta-runtime-mac-worker/jobs')/jid
 assert (J/'exit.json').is_file(),jid
 terminal=json.loads((J/'exit.json').read_bytes());job_records[jid]=terminal
 for p in sorted(J.iterdir()):
  if p.name in ('request.json','stdin.bin','stdin','started.json','child.json','exit.json','exit.witness.json','stdout.log','stderr.log','launch.json','owner-intent.json'):
   add(p,'processes/'+jid+'/'+p.name)
for rel,expected in spec.get('required_json',{}).items():
 raw,_=read(R/rel);actual=json.loads(raw)
 for key,value in expected.items():assert actual[key]==value,(rel,key,actual[key],value)
manifest={'schema':'heptatorch.c491.v32-v4.complete-evidence-archive.v1','name':name,'created_from_closed_regular_files_only':True,'files':{},'jobs':job_records,'scope':spec.get('scope'),'archive_member_bytes_and_modes_verified':True}
for n,p in sorted(paths.items()):
 b,v=read(p);manifest['files'][n]={'source_path':str(p),**v}
manifest['member_count']=len(paths);manifest['uncompressed_source_bytes']=sum(v['bytes']for v in manifest['files'].values())
mb=enc(manifest);mp=D/(name+'-members.json');save(mp,mb);ap=D/(name+'.tar.xz')
def item(tf,n,b,v):
 t=tarfile.TarInfo(n);t.size=len(b);t.mode=v['mode'];t.uid=int(v['physical']['st_uid']);t.gid=int(v['physical']['st_gid']);t.mtime=int(v['physical']['st_mtime_ns'])//1000000000
 tf.addfile(t,io.BytesIO(b))
with ap.open('xb')as out:
 with lzma.LZMAFile(out,'wb',preset=3)as compressed:
  with tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT)as tf:
   for n,p in sorted(paths.items()):
    b,v=read(p);assert v=={k:manifest['files'][n][k]for k in('bytes','sha256','physical','mode')},str(p);item(tf,n,b,v)
   b,v=read(mp);item(tf,'MANIFEST.json',b,v)
 out.flush();os.fsync(out.fileno())
seen=set()
with tarfile.open(ap,'r:xz')as tf:
 for m in tf:
  assert m.isfile()and m.name not in seen,m.name;seen.add(m.name);b=tf.extractfile(m).read()
  if m.name=='MANIFEST.json':assert b==mb
  else:
   e=manifest['files'][m.name];assert pin(b)=={k:e[k]for k in('bytes','sha256')}and m.mode==e['mode'],m.name
assert seen==set(paths)|{'MANIFEST.json'}
for n,p in paths.items():_,v=read(p);assert v=={k:manifest['files'][n][k]for k in('bytes','sha256','physical','mode')},str(p)
result={'status':'PASS_COMPLETE_ARCHIVE_READBACK','name':name,'archive':{'path':str(ap),**pin(ap.read_bytes())},'manifest':{'path':str(mp),**pin(mb)},'members':len(paths),'uncompressed_source_bytes':manifest['uncompressed_source_bytes'],'all_archive_members_full_bytes_and_modes_verified':True,'all_source_bytes_and_nine_fields_unchanged':True,'elapsed_seconds':time.monotonic()-started}
save(D/(name+'-archive-report.json'),enc(result));print(json.dumps(result,sort_keys=True),flush=True)
