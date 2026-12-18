from pathlib import Path
import base64,hashlib,io,json,lzma,os,stat,tarfile
root=Path('/tmp/heptatorch-factory3485-source-c10d-v3');prod=root/'repository/tools/current_runtime/portable_f64_factory3485_cold_v1';basis=Path('/workspace/scratch/c10d27f434b9/heptatorch-factory3485-source-c10d-v2');pub=root/'cold-publication-v2';pub.mkdir()
fixed={}
for directory,prefix in [(prod,'production'),(root/'cold-controls-v1','controls-v1'),(root/'cold-controls-v2','controls-v2'),(basis/'fixed-a7-cold','basis/a7'),(basis/'fixed-e891-cold','basis/e891')]:
 for p in sorted(directory.rglob('*')):
  if p.is_file() or p.is_symlink():fixed[prefix+'/'+p.relative_to(directory).as_posix()]=p
for name in ['generate-cold.py','cold-build-functions.py','cold-controls.py','cold-controls-v1-executed.py','cold-controls-v1-execution.json','cold-controls-v2-execution.json','cold-generation-report.json','original-builder16789.py','COLD_README.md','package-cold.py']:fixed['evidence/'+name]=root/name
fields=('st_dev','st_ino','st_mode','st_size','st_nlink','st_mtime_ns','st_ctime_ns')
def read(p):
 s=p.lstat();identity={n:getattr(s,n) for n in fields}
 if stat.S_ISLNK(s.st_mode):return {'kind':'symlink','target':os.readlink(p),'mode':stat.S_IMODE(s.st_mode),'physical_identity':identity}
 if not stat.S_ISREG(s.st_mode):raise AssertionError(str(p))
 b=p.read_bytes();assert {n:getattr(p.lstat(),n) for n in fields}==identity
 return {'kind':'file','bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'mode':stat.S_IMODE(s.st_mode),'physical_identity':identity}
manifest={'schema':'heptatorch.factory3485.complete-finite-control-originals.v1','scope':'SOURCE_AND_ORDINARY_PROCESS_ONLY','files':{n:read(p) for n,p in fixed.items()},'historical_physical_identities_transfer_to_restore':False}
manifestraw=(json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode();(pub/'complete-manifest.json').write_bytes(manifestraw)
archive=pub/'complete-source-controls.tar.xz'
with tarfile.open(archive,'w:xz',format=tarfile.PAX_FORMAT) as t:
 for n,p in fixed.items():t.add(p,arcname=n,recursive=False)
 m=tarfile.TarInfo('complete-manifest.json');m.size=len(manifestraw);m.mode=0o644;t.addfile(m,io.BytesIO(manifestraw))
raw=archive.read_bytes();dec=lzma.LZMADecompressor();tarbytes=dec.decompress(raw);assert dec.eof and not dec.unused_data
with tarfile.open(fileobj=io.BytesIO(tarbytes),mode='r:') as t:
 members=t.getmembers();assert len(members)==len(fixed)+1 and len({m.name for m in members})==len(members)
 assert {m.name for m in members}==set(fixed)|{'complete-manifest.json'}
 for m in members:
  if m.name=='complete-manifest.json':assert t.extractfile(m).read()==manifestraw;continue
  row=manifest['files'][m.name];assert m.mode==row['mode']
  if row['kind']=='symlink':assert m.issym() and m.linkname==row['target']
  else:
   assert m.isfile() or m.islnk();b=t.extractfile(m).read();assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
 assert {n:read(p) for n,p in fixed.items()}==manifest['files']
observed={'status':'PASS_COMPLETE_FINITE_CONTROL_ARCHIVE_READBACK_ONLY','archive':{'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()},'members':len(members),'original_file_entries':sum(v['kind']=='file' for v in manifest['files'].values()),'original_symbolic_link_entries':sum(v['kind']=='symlink' for v in manifest['files'].values()),'raw_regular_bytes':sum(v.get('bytes',0) for v in manifest['files'].values()),'complete_xz_eof':True,'every_complete_member_bytes_mode_and_link_target_checked':True,'all_source_inputs_unchanged':True,'native_executed':False}
(pub/'archive-readback.json').write_text(json.dumps(observed,indent=2,sort_keys=True)+'\n')
reportprefix='reports/portable_f64_factory3485_cold_v1/source-consumer-v1/'
files={('tools/current_runtime/portable_f64_factory3485_cold_v1/'+p.name):p for p in sorted(prod.iterdir()) if p.is_file()}
for n,p in [('README.md',root/'COLD_README.md'),('generate-cold.py',root/'generate-cold.py'),('cold-build-functions.py',root/'cold-build-functions.py'),('controls.py',root/'cold-controls.py'),('initial-failed-controls.py',root/'cold-controls-v1-executed.py'),('initial-execution.json',root/'cold-controls-v1-execution.json'),('final-execution.json',root/'cold-controls-v2-execution.json'),('generation.json',root/'cold-generation-report.json'),('controls-report.json',root/'cold-controls-v2/report.json'),('complete-manifest.json',pub/'complete-manifest.json'),('complete-source-controls.tar.xz',archive),('archive-readback.json',pub/'archive-readback.json'),('package-cold.py',root/'package-cold.py')]:files[reportprefix+n]=p
items=[]
for n,p in files.items():
 b=p.read_bytes();items.append({'path':n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),'mode':'100644','encoding':'base64','content':base64.b64encode(b).decode()})
(root/'cold-publication-files.json').write_text(json.dumps(items,separators=(',',':')))
print(json.dumps({'publication_files':len(items),'publication_bytes':sum(x['bytes'] for x in items),'archive':observed},sort_keys=True))
