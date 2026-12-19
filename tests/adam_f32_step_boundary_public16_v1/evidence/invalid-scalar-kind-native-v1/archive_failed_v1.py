#!/usr/bin/env python3
"""Seal every original failed public frame and verify the complete archive."""
import gzip,hashlib,io,json,stat,tarfile
from pathlib import Path
R=Path(__file__).resolve().parent;D=R/'native-failure-evidence-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def main():
 D.mkdir(exist_ok=False)
 files=sorted(p for name in('native-v1','native-control-v1')for p in(R/name).rglob('*')if p.is_file())
 rows=[];blobs={}
 for p in files:
  assert not p.is_symlink();raw=p.read_bytes();r=dict(path=p.relative_to(R).as_posix(),mode=stat.S_IMODE(p.stat().st_mode),**pin(raw));rows.append(r);blobs[r['sha256']]=raw
 report=json.loads((R/'native-v1/report.json').read_bytes());terminal=json.loads((R/'native-control-v1/terminal.json').read_bytes())
 assert report['frames']==2600 and report['snapshots']==344 and len(report['failed_cases'])==16
 assert terminal['exit_code']==1 and terminal['stdout_EOF']and terminal['stderr_EOF']and not terminal['forced_cleanup']and not terminal['cleanup_errors']
 for row in report['rows']:
  t=row['transport'];assert t['exit_code']==0 and t['stdout_EOF']and t['stderr_EOF']and not row.get('cleanup_errors')
 manifest=dict(schema='heptatorch.f32-step16.public-scalar-kind-failure.v1',files=rows,source_main='2190073edeb6b2e335cabdc1c4c8288b920641b2',files_count=len(rows),raw_bytes=sum(r['bytes']for r in rows),diagnosis='Public opcode204 field4 is Scalar kind; 0 is invalid. Target dtype is read from Tensor. These failures precede the large-step update and are not runtime numeric mismatches.',runtime_source=report['source'],runtime_native=report['native'],cases=16,frames=2600,snapshots=344,first_run_failed=True,reference_resampled=False)
 save(D/'manifest.json',manifest)
 with (D/'complete-originals.tar.gz').open('wb')as f:
  with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0)as z:
   with tarfile.open(fileobj=z,mode='w')as t:
    entries=[('manifest.json',(D/'manifest.json').read_bytes())]+[('blobs/'+key,raw)for key,raw in sorted(blobs.items())]
    for name,raw in entries:
     member=tarfile.TarInfo(name);member.size=len(raw);member.mode=0o644;member.mtime=0;t.addfile(member,io.BytesIO(raw))
 with tarfile.open(D/'complete-originals.tar.gz','r:gz')as t:
  assert len(t.getmembers())==len(blobs)+1
  m=json.loads(t.extractfile('manifest.json').read());assert m==manifest
  for row in rows:assert pin(t.extractfile('blobs/'+row['sha256']).read())=={k:row[k]for k in('bytes','sha256')}
 for row in rows:
  p=R/row['path'];assert pin(p.read_bytes())=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(p.stat().st_mode)==row['mode']
 save(D/'complete-verification.json',dict(status='PASS_ALL_ORIGINAL_FAILED_RUN_BYTES_VERIFIED',files=len(rows),unique_blobs=len(blobs),original_bytes=sum(r['bytes']for r in rows),archive=pin((D/'complete-originals.tar.gz').read_bytes()),all_source_bytes_unchanged=True,scope='Failed consumer request; no optimizer-boundary mathematical result'))
 print((D/'complete-verification.json').read_text())
if __name__=='__main__':main()
