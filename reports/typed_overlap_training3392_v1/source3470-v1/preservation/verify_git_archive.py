#!/usr/bin/env python3
import base64,hashlib,json,lzma,os,stat,tarfile
from pathlib import Path
ROOT=Path('/tmp/heptatorch-training3392-overlap2954-source-c10d-v1')
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
raw=base64.b64decode((ROOT/'complete-archive.b64').read_bytes(),validate=False)
need(pin(raw)==dict(bytes=1194192,sha256='9fb864f589aa8fd3fb2f039830b36327b40673d265b461d95cc49efd0f34217b'),'whole Git-recovered archive')
archive=ROOT/'HeptaTorch_Training3392_TypedOverlap2954_Source3470_CompleteOriginals_v1.tar.xz'
with archive.open('xb') as f:f.write(raw)
archive.chmod(0o644)
out=ROOT/'complete-originals-readback-v1';out.mkdir()
restore=out/'restored';restore.mkdir()
with tarfile.open(archive,'r:xz') as tar:
 mraw=tar.extractfile('archive-manifest.json').read()
 need(pin(mraw)==dict(bytes=92755,sha256='4c4281d264d40b6757af36c6e15c9596412fdf7e44e9659bbde53c19a054e64e'),'whole original manifest')
 manifest=json.loads(mraw);rows=manifest['files'];index={r['path']:r for r in rows}
 need(len(rows)==len(index)==139,'whole original file count')
 seen=set();verified=[]
 for member in tar:
  name=member.name
  need(name not in seen and member.isfile() and not Path(name).is_absolute() and '..' not in Path(name).parts,'safe unique complete regular member')
  seen.add(name);b=tar.extractfile(member).read()
  if name=='archive-manifest.json':
   need(b==mraw and member.mode==0o644,'entire embedded manifest')
  else:
   r=index[name];need(pin(b)=={k:r[k] for k in ('bytes','sha256')} and member.mode==r['mode'],'whole original bytes and mode '+name)
  p=restore/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb') as f:f.write(b)
  p.chmod(member.mode)
  need(p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==member.mode and p.stat().st_nlink==1,'full restored byte/mode identity')
  verified.append(dict(path=name,mode=member.mode,**pin(b)))
 need(seen==set(index)|{'archive-manifest.json'},'exact complete member population')
h=hashlib.sha256();size=0
with lzma.open(archive,'rb') as f:
 while b:=f.read(1048576):h.update(b);size+=len(b)
 need(f.read(1)==b'','XZ EOF')
need(size==109895680 and h.hexdigest()=='11cfcf86b5a2551bf9dbb25d57413b216436015e2f32795f0cf4a5bcaa35b768','complete TAR stream/CRC/EOF')
sraw=(restore/'execution/source-v1/report.json').read_bytes()
need(pin(sraw)==dict(bytes=1313079,sha256='f50c9d187c22ae1b7c6e5fcf97923b9d515eb49b53fc51fb87cf2092444b6c46'),'entire actual source report')
s=json.loads(sraw)
need(s['status']=='PASS_COMPLETE_3392_AND_2954_BYTE_INVERSES_ALL3470_SOURCE_ONLY' and s['complete3392_byte_inverse'] is True and s['complete2954_byte_inverse'] is True,'actual source join status')
need(pin((restore/'execution/source-v1/aggregate.hepta').read_bytes())==s['source'],'entire candidate source')
result=dict(status='PASS_FRESH_GIT_ARCHIVE_ALL140_MEMBERS_AND_FULL_XZ_CRC_EOF',archive=pin(raw),source=s['source'],original_files=139,members=140,original_bytes=sum(r['bytes'] for r in rows),full_tar=dict(bytes=size,sha256=h.hexdigest()),verified_members=verified,old_physical_qualification_transferred=False,native_executed=False,Torch_executed=False)
(out/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
(out/'archive-manifest.json').write_bytes(mraw)
print(json.dumps({k:v for k,v in result.items() if k!='verified_members'},sort_keys=True))
