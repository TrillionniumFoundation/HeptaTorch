from pathlib import Path,PurePosixPath
import gzip,hashlib,io,json,tarfile
R=Path('/run/heptatorch-f64-leafview-joint3815-recovery-v2');O=R/'raw-preservation-v1';O.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
items={}
def add(name,p):
 assert name not in items and p.is_file() and not p.is_symlink()
 q=PurePosixPath(name);assert not q.is_absolute() and '..' not in q.parts
 items[name]=p
def tree(name,p):
 for q in sorted(p.rglob('*')):
  assert not q.is_symlink()
  if q.is_file():add(name+'/'+q.relative_to(p).as_posix(),q)
for name in ('source-package','native-package','public14-package','public14-source-v1','public14-native-v1','public14-pure-v1','storage164-source-v1','storage164-native-v1','storage164-pure-v1'):
 tree(name,R/name)
tree('basis-public14',Path('/run/heptatorch-wide8-full14-v1/package-v4'))
tree('basis-storage164',Path('/run/heptatorch-public-storage-layout164-recovery-v2/package'))
add('fixed-reference/report.json',Path('/run/heptatorch-wide8-full14-recovery-v2/reference/report.json'))
for p in sorted((R/'build-v1').rglob('*')):
 if p.is_file() and (p.suffix in ('.json','.stdout','.stderr') or p.name=='link.stderr'):
  add('build-records/'+p.relative_to(R/'build-v1').as_posix(),p)
add('actual-source/source-admission.json',R/'source-v1/source-admission.json')
N=json.loads((R/'public14-native-v1/report.json').read_bytes());P=json.loads((R/'public14-pure-v1/report.json').read_bytes())
SN=json.loads((R/'storage164-native-v1/report.json').read_bytes());SP=json.loads((R/'storage164-pure-v1/report.json').read_bytes())
assert N['cases']==P['cases']==8 and N['snapshots']==P['snapshots']==1552 and P['fields']==21728 and P['difference_count']==0 and P['frames']==N['frames']==9756
assert SN['cases']==SP['cases']==164 and SN['passed']==SP['passed']==164 and SN['failed']==SP['failed']==0 and SN['frames']==SP['frames']==9094 and SN['checks']==SP['checks']==25164
rows=[]
for name,p in sorted(items.items()):rows.append(dict(path=name,original=str(p),mode=p.stat().st_mode&511,**pin(p.read_bytes())))
manifest=dict(schema='heptatorch.complete-public3815-raw.v1',scope='All fresh public8 full14 and Storage164 saved input/output frames, reports, basis sources and complete cold receipts; raw source/object/ELF products are in the later full build archive.',files=rows,original_owner_tables_qualified=False,original35_qualified=False)
raw_manifest=(json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode()
output=O/'complete-public-raw.tar.gz'
with output.open('xb') as f:
 with gzip.GzipFile(filename='',mode='wb',fileobj=f,compresslevel=6,mtime=0) as z:
  with tarfile.open(fileobj=z,mode='w|',format=tarfile.USTAR_FORMAT) as t:
   m=tarfile.TarInfo('archive-manifest.json');m.size=len(raw_manifest);m.mode=0o644;m.mtime=0;t.addfile(m,io.BytesIO(raw_manifest))
   for r in rows:
    b=items[r['path']].read_bytes();assert pin(b)=={k:r[k] for k in ('bytes','sha256')} and items[r['path']].stat().st_mode&511==r['mode']
    m=tarfile.TarInfo(r['path']);m.size=len(b);m.mode=r['mode'];m.mtime=0;t.addfile(m,io.BytesIO(b))
packed=output.read_bytes();d=gzip.decompress(packed)
with tarfile.open(fileobj=io.BytesIO(d),mode='r:') as t:
 ms=t.getmembers();names=[m.name for m in ms];assert len(names)==len(set(names))==len(rows)+1
 lookup={r['path']:r for r in rows}
 for m in ms:
  assert m.isfile() and not PurePosixPath(m.name).is_absolute() and '..' not in PurePosixPath(m.name).parts
  b=t.extractfile(m).read()
  if m.name!='archive-manifest.json':
   r=lookup[m.name];assert pin(b)=={k:r[k] for k in ('bytes','sha256')} and m.mode==r['mode']
report=dict(status='PASS_COMPLETE_FRESH_PUBLIC_RAW_ARCHIVE',gzip=pin(packed),tar=pin(d),members=len(rows)+1,files=len(rows),public14=dict(cases=8,cycles=64,snapshots=1552,fields=21728,frames=9756,difference_count=0,native_report=pin((R/'public14-native-v1/report.json').read_bytes()),pure_report=pin((R/'public14-pure-v1/report.json').read_bytes())),storage164=dict(cases=164,frames=9094,checks=25164,failed=0,native_report=pin((R/'storage164-native-v1/report.json').read_bytes()),pure_report=pin((R/'storage164-pure-v1/report.json').read_bytes())),all_members_reread=True,raw_ELF_and_objects_included=False,original_owner_tables_qualified=False,original35_qualified=False)
(O/'index.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
(O/'archive-manifest.json').write_bytes(raw_manifest)
parts=[];D=O/'parts';D.mkdir()
for i,at in enumerate(range(0,len(packed),524288)):
 b=packed[at:at+524288];p=D/(str(i).zfill(4)+'.gzpart');p.write_bytes(b);p.chmod(0o644);parts.append(dict(path='parts/'+p.name,**pin(b)))
(O/'parts-index.json').write_text(json.dumps(dict(archive=pin(packed),parts=parts),indent=2,sort_keys=True)+'\n')
print(json.dumps(report,sort_keys=True));print('PARTS',len(parts))
