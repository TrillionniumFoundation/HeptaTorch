"""Capture every physical branch24 file, including both failed pure attempts, without changing sources."""
import hashlib,json,lzma,os,stat,tarfile,time
from pathlib import Path
BASE=Path('/workspace/scratch/26f138161a0c')
OUT=Path('/tmp/heptatorch-branch24-complete-capture-v1')
ROOTS=[BASE/name for name in ('HeptaTorch-native-branch24-cloud-v12-v1','HeptaTorch-native-branch24-cloud-v12-pure-v1','HeptaTorch-native-branch24-cloud-v12-pure-v2','HeptaTorch-native-branch24-cloud-v12-pure-pristine-v1')]
def need(v,m):
 if not v:raise ValueError(m)
def pin(path):
 b=path.lstat();need(stat.S_ISREG(b.st_mode) and not path.is_symlink(),'ordinary source')
 h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(b.st_size).encode()+b'\0');n=0
 with path.open('rb') as f:
  while True:
   raw=f.read(1048576)
   if not raw:break
   h.update(raw);g.update(raw);n+=len(raw)
 a=path.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')) and n==b.st_size,'full stable original')
 return dict(bytes=n,sha256=h.hexdigest(),blob=g.hexdigest(),mode=stat.S_IMODE(b.st_mode))
def save(path,value):
 with path.open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2)+'\n')
files={}
for root in ROOTS:
 need(root.is_dir() and not root.is_symlink(),'original branch root')
 for path in sorted(root.rglob('*')):
  need(not path.is_symlink(),'no linked original')
  if path.is_file():files[str(path)]=pin(path)
need(len(files)==1826 and sum(v['bytes'] for v in files.values())==77661276,'exact recovered four-tree scope')
rows={}
for i,(path,row) in enumerate(sorted(files.items())):rows[path]=dict(row,member='files/%06d.bin'%i)
index=dict(schema='heptatorch.branch24.complete-physical-originals.v1',roots=[str(x) for x in ROOTS],files=rows,file_count=len(rows),whole_bytes=sum(x['bytes'] for x in rows.values()),source='2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8',native='669f3b39b9f904d38fc01f445054775892145e9e2407433b692cb12270c73b73',scope='All original physical branch24 native24, both actual failed pure attempts, final successful pure24, and full source trees including five preserved foreign pyc files. Cold build dependencies are referenced by the original complete reports and are not claimed inside this branch-only archive.',earlier_desktop_unknown_preserved=True)
save(OUT/'archive-index.json',index)
archive=OUT/'complete.tar.xz'
with lzma.LZMAFile(archive,'xb',preset=3) as encoded:
 with tarfile.open(fileobj=encoded,mode='w|') as tar:
  for path,row in rows.items():
   need(pin(Path(path))=={k:row[k] for k in ('bytes','sha256','blob','mode')},'unchanged before archiving')
   info=tarfile.TarInfo(row['member']);info.size=row['bytes'];info.mode=row['mode'];info.mtime=0;info.uid=info.gid=0
   with Path(path).open('rb') as source:tar.addfile(info,source)
  info=tarfile.TarInfo('archive-index.json');info.size=(OUT/'archive-index.json').stat().st_size;info.mode=0o644;info.mtime=0
  with (OUT/'archive-index.json').open('rb') as source:tar.addfile(info,source)
# Independent sequential full decode, every byte, mode, ordering, duplicate and tail checked.
expected={row['member']:row for row in rows.values()}
expected['archive-index.json']=pin(OUT/'archive-index.json')
read={}
with lzma.LZMAFile(archive,'rb') as decoded:
 with tarfile.open(fileobj=decoded,mode='r|') as tar:
  for member in tar:
   need(member.name in expected and member.name not in read and member.isfile(),'exact unique ordinary archive population')
   row=expected[member.name];need(member.size==row['bytes'] and member.mode==row['mode'],'complete original size and mode')
   h=hashlib.sha256();n=0
   with tar.extractfile(member) as source:
    while True:
     raw=source.read(1048576)
     if not raw:break
     n+=len(raw);h.update(raw)
   need(n==row['bytes'] and h.hexdigest()==row['sha256'],'every archived whole original byte')
   read[member.name]=dict(bytes=n,sha256=h.hexdigest(),mode=member.mode)
  tail=decoded.read();need(not tail.strip(b'\0'),'canonical TAR zero padding only')
need(set(read)==set(expected),'full archive member census')
for path,row in files.items():need(pin(Path(path))==row,'all original bytes and modes unchanged after archive')
save(OUT/'complete-readback.json',dict(schema='heptatorch.branch24.complete-archive-full-read.v1',status='PASS_ALL_PHYSICAL_ORIGINALS_FULL_ARCHIVE_READ',file_count=len(files),whole_original_bytes=sum(x['bytes'] for x in files.values()),whole_archive=pin(archive),index=pin(OUT/'archive-index.json'),members=read,originals_unchanged=True,physical_second_restore_performed=False,compressed_archive_EOF=True,all_original_failures_and_foreign_pyc_retained=True,native_reexecuted=False,Torch_executed=False))
print(json.dumps(dict(status='PASS_BRANCH24_COMPLETE_ARCHIVE',files=len(files),bytes=sum(x['bytes'] for x in files.values()),archive=pin(archive),index=pin(OUT/'archive-index.json'),readback=pin(OUT/'complete-readback.json')),sort_keys=True),flush=True)

