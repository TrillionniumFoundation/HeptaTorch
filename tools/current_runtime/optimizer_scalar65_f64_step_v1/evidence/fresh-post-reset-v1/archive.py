from pathlib import Path
import gzip,hashlib,io,json,stat,tarfile,time
R=Path('/run/heptatorch-root-scalar65-recovery-v1');O=R/'complete-fresh-evidence-v1';O.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
dirs=('source3759','source3786','inputs','storage-package','restored-base','build-recovery-v1','portable-recovery-v1','regression-package-v1','regression-run-v1','wide8-native-package-v1','wide8-native-run-v1','wide8-strict-v1','wide8-reference')
singles=('derive.py','build.py','unpack_archive.py','run_regressions.py','wide8-strict-v1.stdout','wide8-strict-v1.stderr','wide8-strict-v1.execution.json')
paths=sorted(set([p for n in dirs for p in (R/n).rglob('*') if p.is_file()]+[R/n for n in singles]));assert all(not p.is_symlink() for p in paths)
files=[];blobs={}
for p in paths:
 b=p.read_bytes();v=pin(b);files.append(dict(path=p.relative_to(R).as_posix(),mode=stat.S_IMODE(p.stat().st_mode),**v));blobs.setdefault(v['sha256'],p)
manifest=dict(schema='heptatorch.scalar65.complete-fresh-evidence.v1',files_count=len(files),unique_blobs=len(blobs),files=files,complete_old_unpublished_archive_recovered=False,fresh_native_wide8_observed=True,fresh_exact_public12_wide8_compared=True,full_pytorch_rewrite_complete=False)
raw=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode();(O/'archive-manifest.json').write_bytes(raw)
archive=O/'complete-fresh-evidence.tar.gz';start=time.monotonic()
with archive.open('xb') as handle:
 with gzip.GzipFile(filename='',mode='wb',fileobj=handle,mtime=0,compresslevel=6) as gz:
  with tarfile.open(fileobj=gz,mode='w|') as tf:
   def add(name,b):
    m=tarfile.TarInfo(name);m.size=len(b);m.mode=0o644;m.mtime=0;m.uid=m.gid=0;tf.addfile(m,io.BytesIO(b))
   add('manifest.json',raw)
   for digest,p in sorted(blobs.items()):
    b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==digest;add('blobs/'+digest,b)
with archive.open('rb') as f:
 with gzip.GzipFile(fileobj=f,mode='rb') as gz:
  seen=set()
  with tarfile.open(fileobj=gz,mode='r|') as tf:
   for member in tf:
    assert member.isfile();b=tf.extractfile(member).read();assert len(b)==member.size
    if member.name=='manifest.json':assert b==raw
    else:
     digest=member.name.removeprefix('blobs/');assert digest in blobs and digest not in seen and hashlib.sha256(b).hexdigest()==digest;seen.add(digest)
  assert not gz.read()
 assert f.tell()==archive.stat().st_size
assert seen==set(blobs)
parts=[];b=archive.read_bytes()
for i,offset in enumerate(range(0,len(b),1048576)):
 chunk=b[offset:offset+1048576];name='complete-fresh-evidence.tar.gz.part%02d'%i;(O/name).write_bytes(chunk);parts.append(dict(path=name,**pin(chunk)))
strict=json.loads((R/'wide8-strict-v1/report.json').read_text())
report=dict(status='PASS_COMPLETE_FRESH_EVIDENCE_ARCHIVE',archive=pin(b),files=len(files),unique_blobs=len(blobs),uncompressed_file_bytes=sum(f['bytes'] for f in files),seconds=time.monotonic()-start,parts=parts,paired_products=66,old_frozen_frames=9748,legacy_constructor_cases=256,legacy_constructor_frames=9748,inspection_cases=172,inspection_frames=7836,inspection_checks=24188,wide8_strict={k:strict[k] for k in ('status','cases','cycles','snapshots','fields','frames','words','difference_count','audit')},old_unpublished_numeric_archive_recovered=False,original14_qualified=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
(O/'archive-index.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='parts'},sort_keys=True),flush=True)
