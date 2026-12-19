from pathlib import Path,PurePosixPath
import gzip,hashlib,io,json,tarfile
R=Path('/run/heptatorch-mixed48-public14-v1');O=R/'complete-raw-v1';O.mkdir(exist_ok=False)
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
for n in ('package','source-actual-v1','native-v1','pure-v1'):tree(n,R/n)
tree('fresh3815-admission',Path('/run/heptatorch-f64-leafview-joint3815-recovery-v2/public14-package'))
tree('original-public14-basis',Path('/run/heptatorch-wide8-full14-v1/package-v4'))
add('fixed-reference/report.json',Path('/run/heptatorch-scalar66-powcompat3811-portable-recovery-v2/actual-v1/work/inputs/fixed48-reference.json'))
for n in ('paired.json','phases.json'):
 add('cold-records/'+n,Path('/run/heptatorch-f64-leafview-joint3815-recovery-v2/build-v1')/n)
add('cold-records/source-admission.json',Path('/run/heptatorch-f64-leafview-joint3815-recovery-v2/source-v1/source-admission.json'))
N=json.loads((R/'native-v1/report.json').read_bytes());P=json.loads((R/'pure-v1/report.json').read_bytes())
assert N['cases']==P['cases']==48 and N['cycles']==P['cycles']==384 and N['snapshots']==P['snapshots']==9312 and P['fields']==130368 and P['difference_count']==0 and N['frames']==P['frames']==58560
assert P['audit']==dict(process_attempts=0,Torch_import_attempts=0)
rows=[]
for name,p in sorted(items.items()):rows.append(dict(path=name,original=str(p),mode=p.stat().st_mode&511,**pin(p.read_bytes())))
manifest=dict(schema='heptatorch.mixed48.genuine-view.public14.complete-raw.v1',scope='All original48 genuine-view public14 request/response frames, reports, unchanged source/reference and complete source admission. Raw ELF and object products are preserved separately in the fresh3815 complete-cold archive.',files=rows,autograd_qualified=False,original_owner_tables_qualified=False,original35_qualified=False)
mr=(json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode()
output=O/'complete-raw.tar.gz'
with output.open('xb') as f:
 with gzip.GzipFile(filename='',mode='wb',fileobj=f,compresslevel=6,mtime=0) as z:
  with tarfile.open(fileobj=z,mode='w|',format=tarfile.USTAR_FORMAT) as t:
   m=tarfile.TarInfo('archive-manifest.json');m.size=len(mr);m.mode=0o644;m.mtime=0;t.addfile(m,io.BytesIO(mr))
   for r in rows:
    b=items[r['path']].read_bytes();assert pin(b)=={k:r[k]for k in('bytes','sha256')}and items[r['path']].stat().st_mode&511==r['mode']
    m=tarfile.TarInfo(r['path']);m.size=len(b);m.mode=r['mode'];m.mtime=0;t.addfile(m,io.BytesIO(b))
packed=output.read_bytes();raw=gzip.decompress(packed)
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as t:
 ms=t.getmembers();ns=[m.name for m in ms];assert len(ns)==len(set(ns))==len(rows)+1
 rs={r['path']:r for r in rows}
 for m in ms:
  assert m.isfile()and not PurePosixPath(m.name).is_absolute()and '..' not in PurePosixPath(m.name).parts
  b=t.extractfile(m).read()
  if m.name!='archive-manifest.json':assert pin(b)=={k:rs[m.name][k]for k in('bytes','sha256')}and m.mode==rs[m.name]['mode']
report=dict(status='PASS_COMPLETE_MIXED48_PUBLIC14_RAW_ARCHIVE',gzip=pin(packed),tar=pin(raw),members=len(rows)+1,files=len(rows),cases=48,cycles=384,snapshots=9312,fields=130368,frames=58560,words=P['words'],difference_count=0,audit=P['audit'],native_report=pin((R/'native-v1/report.json').read_bytes()),pure_report=pin((R/'pure-v1/report.json').read_bytes()),all_members_reread=True,raw_ELF_and_objects_included=False,autograd_qualified=False,original_owner_tables_qualified=False,original35_qualified=False)
(O/'index.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');(O/'archive-manifest.json').write_bytes(mr)
parts=[];D=O/'parts';D.mkdir()
for i,at in enumerate(range(0,len(packed),524288)):
 b=packed[at:at+524288];p=D/(str(i).zfill(4)+'.gzpart');p.write_bytes(b);p.chmod(0o644);parts.append(dict(path='parts/'+p.name,**pin(b)))
(O/'parts-index.json').write_text(json.dumps(dict(archive=pin(packed),parts=parts),indent=2,sort_keys=True)+'\n')
print(json.dumps(report,sort_keys=True));print('PARTS',len(parts))
