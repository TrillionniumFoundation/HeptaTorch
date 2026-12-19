#!/usr/bin/env python3
"""Archive complete source, ordinary build products and public14 originals."""
from pathlib import Path
import gzip,hashlib,io,json,stat,tarfile
R=Path('/run/heptatorch-f64-leafview-requires-v1')
OUT=R/'complete-result-v1';OUT.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
files={}
for label,root in [('source-package',R/'package-v2'),('native-package',R/'native-package-v1'),('public14-package',R/'public14-package-v1'),('actual-source',R/'source-checked-v2'),('actual-build',R/'build-v1'),('actual-native',R/'public14-native-v1'),('actual-pure',R/'public14-pure-v1'),('sdk',R/'actual-sdk'),('basis-public14',Path('/run/heptatorch-wide8-full14-v1/package-v4'))]:
 for p in sorted(root.rglob('*')):
  assert not p.is_symlink()
  if p.is_file():files[label+'/'+p.relative_to(root).as_posix()]=p
basis=Path('/run/heptatorch-root-scalar65-recovery-v1')
locked=json.loads((R/'native-package-v1/build-inputs-lock.json').read_bytes())
for name,want in locked['files'].items():
 p=basis/name;assert pin(p.read_bytes())=={k:want[k] for k in ('bytes','sha256')};files['fixed-build-inputs/'+name]=p
files['fixed-reference/report.json']=basis/'wide8-reference/report.json'
files['history/initial-source-admission.json']=R/'source-v1/source-admission.json'
names=set();rows=[]
for name,p in sorted(files.items()):
 assert name not in names and not name.startswith('/') and '..' not in Path(name).parts;names.add(name)
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink();raw=p.read_bytes()
 rows.append(dict(path=name,origin=str(p),mode=stat.S_IMODE(s.st_mode),**pin(raw)))
native=json.loads((R/'public14-native-v1/report.json').read_bytes());pure=json.loads((R/'public14-pure-v1/report.json').read_bytes());pair=json.loads((R/'build-v1/paired.json').read_bytes())
assert native['status']=='PASS_COMPLETE_PUBLIC8_NATIVE_OBSERVATIONS' and pure['status']=='PASS_EXACT_FIXED_PUBLIC14_FIELDS'
assert native['cases']==pure['cases']==8 and native['snapshots']==pure['snapshots']==1552 and native['frames']==pure['frames']==9756
assert pure['difference_count']==0 and pure['fields']==21728 and pure['audit']==dict(process_attempts=0,Torch_import_attempts=0)
assert pair['all_products_byte_identical'] and pair['product_count']==66 and pair['unit_count']==31
manifest=dict(schema='heptatorch.f64-leaf-view.complete-public14-archive.v1',files=rows,source=pair['source'],native=pair['native'],cases=8,cycles=64,snapshots=1552,frames=9756,fields=21728,difference_count=0,original_owner_tables_qualified=False,original35_qualified=False)
mraw=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode()
tarpath=OUT/'complete-source-build-public14.tar'
with tarfile.open(tarpath,'x',format=tarfile.PAX_FORMAT) as t:
 for name,p in sorted(files.items()):
  raw=p.read_bytes();row=next(x for x in rows if x['path']==name);assert pin(raw)=={k:row[k] for k in ('bytes','sha256')}
  i=tarfile.TarInfo(name);i.size=len(raw);i.mode=row['mode'];i.mtime=0;t.addfile(i,io.BytesIO(raw))
 i=tarfile.TarInfo('archive-manifest.json');i.size=len(mraw);i.mode=0o644;i.mtime=0;t.addfile(i,io.BytesIO(mraw))
gpath=OUT/'complete-source-build-public14.tar.gz'
with tarpath.open('rb') as inp,gpath.open('xb') as out:
 with gzip.GzipFile(fileobj=out,mode='wb',compresslevel=6,mtime=0,filename='') as g:
  while block:=inp.read(1024*1024):g.write(block)
report=dict(status='COMPLETE_ARCHIVE_WRITTEN',gzip=pin(gpath.read_bytes()),tar=pin(tarpath.read_bytes()),members=len(rows)+1,files=len(rows),source=pair['source'],native=pair['native'],cases=8,cycles=64,snapshots=1552,frames=9756,fields=21728,difference_count=0,complete_toolchain_source_objects_ELF_and_public_raw_included=True,original_owner_tables_qualified=False,original35_qualified=False)
(OUT/'index.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
