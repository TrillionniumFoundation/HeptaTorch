from pathlib import Path
import json,hashlib,gzip,tarfile,io
R=Path('/run/heptatorch-leafview-ad-diagnostic3815-v1')
C=Path('/run/heptatorch-f64-leafview-ad3822-v2')
A=R/'audit-corrected84-complete-raw-v1';A.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n');p.chmod(0o644)
report=json.loads((R/'native-v4/report.json').read_bytes())
pure=json.loads((R/'pure-v2/report.json').read_bytes())
assert report['cases']==84 and len(report['rows'])==84 and report['frames']==3132 and report['snapshots']==492
assert pure['actual_report']==pin((R/'native-v4/report.json').read_bytes())
assert pure['frames']==3132 and pure['all_generated_requests_byte_identical'] and pure['all_original_results_byte_semantically_equal']
total=0
for row in report['rows']:
 d=R/'native-v4'/('case-%03d'%row['index'])
 assert json.loads((d/'result.json').read_bytes())==row
 t=json.loads((d/'transport.json').read_bytes());frames=json.loads((d/'frames.json').read_bytes())
 assert t==row['transport'] and t['exit_code']==0 and t['stderr_EOF'] and t['stdout_EOF'] and t['stdin_closed_normally']
 rq=(d/'requests.frames.bin').read_bytes();rp=(d/'responses.frames.bin').read_bytes()
 assert pin(rq)==t['requests'] and pin(rp)==t['responses'] and pin((d/'stderr.bin').read_bytes())==t['stderr']
 a=b=0
 for i,f in enumerate(frames,1):
  assert f['frame']==i and f['pid']==t['pid']
  x=rq[a:a+f['request']['bytes']];y=rp[b:b+f['response']['bytes']]
  assert pin(x)==f['request'] and pin(y)==f['response'];a+=len(x);b+=len(y)
 assert a==len(rq) and b==len(rp) and len(frames)==row['frames']==t['frames'];total+=len(frames)
assert total==3132
audit=[r['index'] for r in report['rows'] if r['error'] and r['error']['stage']=='audit_before_release']
assert audit==[]
f64=[r for r in report['rows']if r['case']['dtype']==4];assert len(f64)==42
for r in f64:
 assert r['error']is None and 'cleanup_audit_error'not in r and all(x['status']=='RELEASED'for x in r['cleanup'])
 if r['case'].get('saved_mutation'):
  assert r['status']=='REFUSAL_AFTER_OBSERVED_SAVED_INPUT_MUTATION'and r['saved_refusal']['decoded_refusal']['status']==6
  assert r['saved_mutation']['after']['version']==r['saved_mutation']['before']['version']+1
classification=dict(schema='ordinary-public-leaf-view-ad-audit-corrected3822-diagnostic-v1',
 status='PASS_F64_PUBLIC_AD_DIAGNOSTIC_WITH_SIX_F32_FILL_REFUSALS',cases=84,frames=3132,snapshots=492,
 native_report=pin((R/'native-v4/report.json').read_bytes()),pure_report=pin((R/'pure-v2/report.json').read_bytes()),
 counts=report['counts'],audit_failure_indices=audit,
 unchanged_f32_fill_refusal_indices=[72,73,74,75,76,77],
 statement='All42 F64 cases complete the finite forward/two backward or real Saved mutation/refusal path, untracked ancestors, public audit53, every release and final audit. Six F32 fill201 refusals remain unchanged. This is analytic diagnosis, not fixedTorch AD qualification.',
 fixed_Torch_qualification=False,original_owner_tables_qualified=False,original35_qualified=False,
 source=pin((C/'source-v1/aggregate.hepta').read_bytes()),native=pin((C/'build-v1/native-first/heptatorch').read_bytes()),
 paired=pin((C/'build-v1/paired.json').read_bytes()))
save(A/'classification.json',classification)
chosen=[]
for root in ('native-v4','pure-v2','package-v4','source-actual-v5'):
 for p in sorted((R/root).rglob('*')):
  if p.is_file():chosen.append((root+'/'+p.relative_to(R/root).as_posix(),p))
for name in ('native-v4.stdout','native-v4.stderr','raw_replay.py'):chosen.append((name,R/name))
for name in ('classification.json',):chosen.append((name,A/name))
for name in ('source-v1/source-admission.json','build-v1/paired.json'):
 chosen.append(('candidate/'+name,C/name))
rows=[dict(path=n,mode=p.stat().st_mode&0o777,**pin(p.read_bytes()))for n,p in chosen]
assert len({x['path']for x in rows})==len(rows)
manifest=(json.dumps(dict(schema='complete-public-leafview-ad-candidate-audit-failure-v1',files=rows),sort_keys=True,indent=2)+'\n').encode()
(A/'archive-manifest.json').write_bytes(manifest)
out=io.BytesIO()
with tarfile.open(fileobj=out,mode='w')as f:
 i=tarfile.TarInfo('archive-manifest.json');i.size=len(manifest);i.mode=0o644;f.addfile(i,io.BytesIO(manifest))
 for name,p in chosen:
  b=p.read_bytes();i=tarfile.TarInfo(name);i.mode=p.stat().st_mode&0o777;i.size=len(b);f.addfile(i,io.BytesIO(b))
raw=out.getvalue();z=gzip.compress(raw,compresslevel=9,mtime=0);(A/'complete.tar.gz').write_bytes(z)
assert gzip.decompress(z)==raw
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as f:
 ms=f.getmembers();assert len(ms)==len(rows)+1 and len({m.name for m in ms})==len(ms)
 for row in rows:
  m=f.getmember(row['path']);assert m.isfile() and not m.name.startswith('/') and '..'not in Path(m.name).parts
  assert m.mode==row['mode'] and pin(f.extractfile(m).read())=={k:row[k]for k in('bytes','sha256')}
save(A/'index.json',dict(schema='complete-public-leafview-ad-candidate-audit-failure-index-v1',archive=pin(z),tar=pin(raw),members=len(rows)+1,files=len(rows),all_members_pins_modes_verified=True,frames=3132,snapshots=492,classification=classification,raw_HIA_and_ELF_in_archive=False))
print(json.dumps(dict(archive=pin(z),tar=pin(raw),members=len(rows)+1,report=classification['native_report']),sort_keys=True))
