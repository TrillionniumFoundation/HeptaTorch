#!/usr/bin/env python3
"""Seal and independently verify the complete F32 step-boundary native/pure run."""
import gzip,hashlib,io,json,stat,tarfile
from pathlib import Path
R=Path(__file__).resolve().parent;D=R/'native-success-evidence-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def main():
 D.mkdir(exist_ok=False)
 native=json.loads((R/'native-v2/report.json').read_bytes());pure=json.loads((R/'pure-v2/report.json').read_bytes())
 assert native['status']=='PASS_COMPLETE_PUBLIC16_F32_STEP_BOUNDARY_NATIVE_OBSERVATIONS'and not native['failed_cases']
 assert pure['status']=='PASS_EXACT_FROZEN_PUBLIC12_FIELDS'and pure['difference_count']==0 and not pure['differences']
 for key,value in dict(cases=16,cycles=128,snapshots=3168,frames=12728).items():assert native[key]==pure[key]==value
 assert pure['fields']==38016 and pure['words']=={'0':576,'4':6352}and len(pure['negative_controls'])==5
 assert pure['audit']==dict(process_attempts=0,Torch_import_attempts=0)
 controls=[]
 for name in('native-control-v2','pure-control-v2'):
  t=json.loads((R/name/'terminal.json').read_bytes());assert t['exit_code']==0 and t['stdout_EOF']and t['stderr_EOF']and not t['forced_cleanup']and not t['cleanup_errors']and t['stderr_bytes']==0 and t['timeout_seconds']==1200;controls.append(t)
 for row in native['rows']:
  t=row['transport'];assert row['status']=='PASS_PUBLIC_NATIVE_OBSERVATION'and t['exit_code']==0 and t['stdout_EOF']and t['stderr_EOF']and t['stdin_closed_normally']and not row.get('cleanup_errors')
 files=sorted(p for name in('native-v2','pure-v2','native-control-v2','pure-control-v2','native-package-v2','controllers-v2')for p in(R/name).rglob('*')if p.is_file())
 files += [R/x for x in('fixed-reference-report.json','native-preparation-v2.json','prepare_native_v2.py','image-source-admission.json')]
 rows=[];blobs={}
 for p in files:
  assert not p.is_symlink();raw=p.read_bytes();r=dict(path=p.relative_to(R).as_posix(),mode=stat.S_IMODE(p.stat().st_mode),**pin(raw));rows.append(r);blobs[r['sha256']]=raw
 manifest=dict(schema='heptatorch.f32-step16.complete-public-success.v2',files=rows,source_main='662d3f2d2aff1cf140a7cc3ea27570bb916db564',files_count=len(rows),raw_bytes=sum(r['bytes']for r in rows),all_original_frames=True,complete_captured_reference=True,original_H_custody_archive_separate=True,runtime_source=native['source'],runtime_native=native['native'],cases=16,cycles=128,frames=12728,snapshots=3168,fields=38016,reference_resampled=False)
 save(D/'manifest.json',manifest)
 with(D/'complete-originals.tar.gz').open('wb')as f:
  with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0)as z:
   with tarfile.open(fileobj=z,mode='w')as t:
    entries=[('manifest.json',(D/'manifest.json').read_bytes())]+[('blobs/'+key,raw)for key,raw in sorted(blobs.items())]
    for name,raw in entries:
     member=tarfile.TarInfo(name);member.size=len(raw);member.mode=0o644;member.mtime=0;t.addfile(member,io.BytesIO(raw))
 with tarfile.open(D/'complete-originals.tar.gz','r:gz')as t:
  assert len(t.getmembers())==len(blobs)+1
  assert json.loads(t.extractfile('manifest.json').read())==manifest
  for row in rows:assert pin(t.extractfile('blobs/'+row['sha256']).read())=={k:row[k]for k in('bytes','sha256')}
 for row in rows:
  p=R/row['path'];assert pin(p.read_bytes())=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(p.stat().st_mode)==row['mode']
 summary=dict(status='PASS_EXACT_COMPLETE_F32_STEP_BOUNDARY16',cases=16,cycles=128,snapshots=3168,fields=38016,frames=12728,difference_count=0,words=pure['words'],negative_controls=pure['negative_controls'],audit=pure['audit'],source=native['source'],native=native['native'],native_report=pin((R/'native-v2/report.json').read_bytes()),pure_report=pin((R/'pure-v2/report.json').read_bytes()),reference=pin((R/'fixed-reference-report.json').read_bytes()),original_limits_seconds=[x['timeout_seconds']for x in controls],actual_seconds=[x['elapsed_seconds']for x in controls],all_public_normal_releases=True,original14_qualified=False,original35_qualified=False,whole_PyTorch_rewrite_complete=False)
 save(D/'qualification.json',summary)
 save(D/'complete-verification.json',dict(status='PASS_ALL_ORIGINAL_SUCCESS_RUN_BYTES_VERIFIED',files=len(rows),unique_blobs=len(blobs),original_bytes=sum(r['bytes']for r in rows),archive=pin((D/'complete-originals.tar.gz').read_bytes()),all_source_bytes_and_modes_unchanged=True))
 print(json.dumps(summary,sort_keys=True));print((D/'complete-verification.json').read_text())
if __name__=='__main__':main()
