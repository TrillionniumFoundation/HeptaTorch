from pathlib import Path,PurePosixPath
import hashlib,io,json,lzma,tarfile
R=Path('/run/heptatorch-f64-leafview-joint3815-recovery-v2');BASE=Path('/run/heptatorch-root-reset-recovery-v2/base');O=R/'complete-cold-v1';O.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
files={}
def tree(label,root):
 for p in sorted(root.rglob('*')):
  assert not p.is_symlink()
  if p.is_file():
   n=label+'/'+p.relative_to(root).as_posix();assert n not in files;files[n]=p
for n in ('source-package','native-package','public14-package','source-v1','build-v1','binding-preparation-v2'):
 tree(n,R/n)
tree('fixed-base',BASE)
files['fixed-parent3811/aggregate.hepta']=Path('/run/heptatorch-scalar66-powcompat3811-v1/source-v2/aggregate.hepta')
files['fixed-original3786/aggregate.hepta']=R/'fixed-inputs/source3786.hepta'
P=json.loads((R/'build-v1/paired.json').read_bytes());assert P['unit_count']==31 and len(P['products'])==66 and P['all_products_byte_identical']
assert P['native']==dict(bytes=13225984,sha256='837200aed19f567a2cf0c782589f0e60fca06c13dde6197ea530e25e64123a4f')
mode_rows=[]
for r in P['products']:
 a=R/'build-v1/native-first'/r['path'];b=R/'build-v1/native-second'/r['path'];assert a.read_bytes()==b.read_bytes() and (a.stat().st_mode&511)==(b.stat().st_mode&511)
 mode_rows.append(dict(path=r['path'],mode=a.stat().st_mode&511,**pin(a.read_bytes())))
receipts=[]
for side in ('native-first','native-second'):
 r=json.loads((R/'build-v1'/side/'build.json').read_bytes());assert r['status']=='PASS_NATIVE_BUILD_ONLY' and r['link_exit']==0 and r['all_inputs_unchanged'] and len(r['units'])==31 and len(r['processes'])==32
 for p in r['processes']:assert p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] and p['stderr_bytes']==0
 receipts.append(dict(side=side,units=31,processes=32))
rows=[dict(path=n,original=str(p),mode=p.stat().st_mode&511,**pin(p.read_bytes()))for n,p in sorted(files.items())]
manifest=dict(schema='heptatorch.complete3815.cold.v1',files=rows,source=P['source'],native=P['native'],all_products_byte_and_mode_equal=mode_rows,public_raw_commit='8acca3968da39947fd9643e9d24db7362e513f6b')
raw_manifest=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode()
class HashWriter:
 def __init__(self,out):self.out=out;self.sha=hashlib.sha256();self.size=0
 def write(self,b):self.sha.update(b);self.size+=len(b);return self.out.write(b)
 def flush(self):return self.out.flush()
archive=O/'complete-cold.tar.xz'
with archive.open('xb')as f:
 with lzma.LZMAFile(f,'wb',format=lzma.FORMAT_XZ,preset=6)as z:
  w=HashWriter(z)
  with tarfile.open(fileobj=w,mode='w|',format=tarfile.USTAR_FORMAT)as t:
   m=tarfile.TarInfo('archive-manifest.json');m.size=len(raw_manifest);m.mode=0o644;m.mtime=0;t.addfile(m,io.BytesIO(raw_manifest))
   for r in rows:
    b=files[r['path']].read_bytes();assert pin(b)=={k:r[k]for k in('bytes','sha256')} and files[r['path']].stat().st_mode&511==r['mode']
    m=tarfile.TarInfo(r['path']);m.size=len(b);m.mode=r['mode'];m.mtime=0;t.addfile(m,io.BytesIO(b))
  tarpin=dict(bytes=w.size,sha256=w.sha.hexdigest())
packed=archive.read_bytes();d=lzma.LZMADecompressor();raw=d.decompress(packed);assert d.eof and not d.unused_data and pin(raw)==tarpin
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as t:
 ms=t.getmembers();ns=[m.name for m in ms];assert len(ns)==len(set(ns))==len(rows)+1
 ix={r['path']:r for r in rows}
 for m in ms:
  q=PurePosixPath(m.name);assert m.isfile()and not q.is_absolute()and '..'not in q.parts
  b=t.extractfile(m).read()
  if m.name in ix:
   r=ix[m.name];assert pin(b)=={k:r[k]for k in('bytes','sha256')}and m.mode==r['mode']
report=dict(status='PASS_COMPLETE_FRESH3815_SOURCE_AND_PAIRED_ARCHIVE',xz=pin(packed),tar=tarpin,members=len(rows)+1,files=len(rows),source=P['source'],native=P['native'],unit_count=31,paired_products=66,compiler_linker_processes=64,external_call_sites=P['external_call_sites'],all_original_input_modes_preserved=True,all_members_reread=True,public_raw_commit='8acca3968da39947fd9643e9d24db7362e513f6b',original_owner_tables_qualified=False,original35_qualified=False)
(O/'index.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
(O/'archive-manifest.json').write_bytes(raw_manifest)
parts=[];D=O/'parts';D.mkdir()
for i,at in enumerate(range(0,len(packed),524288)):
 b=packed[at:at+524288];p=D/(str(i).zfill(4)+'.xzpart');p.write_bytes(b);p.chmod(0o644);parts.append(dict(path='parts/'+p.name,**pin(b)))
(O/'parts-index.json').write_text(json.dumps(dict(archive=pin(packed),parts=parts),sort_keys=True,indent=2)+'\n')
print(json.dumps(report,sort_keys=True));print('PARTS',len(parts))
