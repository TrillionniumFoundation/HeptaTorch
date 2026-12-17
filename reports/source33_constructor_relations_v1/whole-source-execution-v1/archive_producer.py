import hashlib,json,stat,struct,zipfile
from pathlib import Path,PurePosixPath
R=Path('/workspace/scratch/c10d27f434b9/heptatorch-root-v8/constructor-whole-inverses-v1')
OUT=R.parent/'HeptaTorch_Constructor_Whole_Inverses_CompleteOriginals_v1.zip'
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def need(ok,why):
 if not ok:raise AssertionError(why)
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary input')
 raw=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in FIELDS),'stable physical input')
 return raw,dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=stat.S_IMODE(a.st_mode),physical={k:getattr(a,k) for k in FIELDS})
rows={};paths={}
for p in sorted(R.rglob('*')):
 if p.is_file():
  n=p.relative_to(R).as_posix();rows[n]=read(p)[1];paths[n]=p
rows['archive_producer.py']=read(Path(__file__))[1];paths['archive_producer.py']=Path(__file__)
manifest=dict(schema='heptatorch.constructor-whole-inverses.complete-originals.v1',files=rows,complete_bytes=sum(x['bytes'] for x in rows.values()),original_files=len(rows),native_executed=False)
mr=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode()
with zipfile.ZipFile(OUT,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for n,p in paths.items():
  need(read(p)[1]==rows[n],'whole original before archive');z.write(p,n)
 i=zipfile.ZipInfo('manifest.json');i.external_attr=(stat.S_IFREG|0o644)<<16;i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,mr)
seen={}
with zipfile.ZipFile(OUT) as z:
 for m in z.infolist():
  n=m.filename;p=PurePosixPath(n);mode=m.external_attr>>16
  need(str(p)==n and not p.is_absolute() and '..' not in p.parts and n not in seen and stat.S_ISREG(mode),'unique canonical member')
  raw=z.read(m);actual=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=stat.S_IMODE(mode))
  expected=dict(bytes=len(mr),sha256=hashlib.sha256(mr).hexdigest(),mode=0o644) if n=='manifest.json' else {k:rows[n][k] for k in actual}
  need(actual==expected and len(raw)==m.file_size,'whole member SHA mode CRC EOF');seen[n]=actual
 need(set(seen)==set(rows)|{'manifest.json'} and z.read('manifest.json')==mr,'entire archive')
for n,p in paths.items():need(read(p)[1]==rows[n],'all original physical inputs unchanged')
raw,fact=read(OUT);q=raw.rfind(b'PK\x05\x06');need(q>=0 and q+22<=len(raw),'EOCD');e=struct.unpack_from('<4s4H2LH',raw,q);need(q+22+e[-1]==len(raw),'exact ZIP EOF')
report=dict(status='PASS_ALL_COMPLETE_CONSTRUCTOR_SOURCE_ORIGINALS',archive=dict(path=str(OUT),**fact),manifest=dict(bytes=len(mr),sha256=hashlib.sha256(mr).hexdigest()),original_files=len(rows),archive_members=len(seen),original_bytes=manifest['complete_bytes'],all_SHA_mode_CRC_EOF=True,all_original_physical_inputs_unchanged=True)
(R.parent/'constructor-whole-inverses-archive-readback.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(report,sort_keys=True))
