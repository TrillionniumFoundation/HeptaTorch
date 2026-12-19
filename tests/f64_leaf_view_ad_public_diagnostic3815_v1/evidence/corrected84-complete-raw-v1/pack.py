from pathlib import Path
import json,hashlib,gzip,tarfile,io
R=Path('/run/heptatorch-leafview-ad-diagnostic3815-v1');A=R/'corrected84-complete-raw-v1';A.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n');p.chmod(0o644)
report=json.loads((R/'native-v2/report.json').read_bytes());assert len(report['rows'])==84
total=0
for result in report['rows']:
 c=R/'native-v2'/('case-%03d'%result['index']);j=json.loads((c/'result.json').read_bytes());assert j==result
 frames=json.loads((c/'frames.json').read_bytes());t=json.loads((c/'transport.json').read_bytes());assert t==result['transport']
 assert t['exit_code']==0 and t['stderr_EOF']and t['stdout_EOF']and t['stdin_closed_normally']
 rq=(c/'requests.frames.bin').read_bytes();rp=(c/'responses.frames.bin').read_bytes()
 assert pin(rq)==t['requests']and pin(rp)==t['responses'];assert pin((c/'stderr.bin').read_bytes())==t['stderr']
 a=b=0
 for i,row in enumerate(frames,1):
  assert row['frame']==i and row['pid']==t['pid']
  x=rq[a:a+row['request']['bytes']];y=rp[b:b+row['response']['bytes']]
  assert pin(x)==row['request']and pin(y)==row['response'];a+=len(x);b+=len(y)
 assert a==len(rq)and b==len(rp)and len(frames)==t['frames']==result['frames']
 total+=len(frames)
assert total==report['frames']==2589
classification=dict(schema='ordinary-public-leafview-ad-corrected84-actual-v1',status='COMPLETE_DIAGNOSTIC_WITH_REAL_REFUSALS',native_report=pin((R/'native-v2/report.json').read_bytes()),cases=84,counts=report['counts'],frames=total,snapshots=report['snapshots'],public_records_verified=True,child_pid_exit_eof_verified=True,public_calls='clone opcode18; binary opcode2 with internal kind1(add) or3(mul); backward57; gradient91; requires90; fill201',native_refusals=[dict(index=r['index'],case=r['case'],stage=r['error']['stage'],refusal=r['error']['record']['decoded_refusal'])for r in report['rows']if r['error']],fixed_Torch_qualification=False,original_owner_tables_qualified=False,original35_qualified=False)
save(A/'classification.json',classification)
chosen=[]
for root in ('native-v2','package-v3','source-actual-v3'):
 for p in sorted((R/root).rglob('*')):
  if p.is_file():chosen.append((root+'/'+p.relative_to(R/root).as_posix(),p))
for name in ('classification.json',):chosen.append((name,A/name))
for name in ('clone-selected-current.json',):chosen.append((name,R/name))
rows=[dict(path=n,mode=p.stat().st_mode&0o777,**pin(p.read_bytes()))for n,p in chosen]
manifest=(json.dumps(dict(schema='complete-ordinary-public-ad-corrected84-archive-v1',files=rows),sort_keys=True,indent=2)+'\n').encode();(A/'archive-manifest.json').write_bytes(manifest)
t=io.BytesIO()
with tarfile.open(fileobj=t,mode='w')as f:
 info=tarfile.TarInfo('archive-manifest.json');info.size=len(manifest);info.mode=0o644;f.addfile(info,io.BytesIO(manifest))
 for name,p in chosen:
  b=p.read_bytes();info=tarfile.TarInfo(name);info.mode=p.stat().st_mode&0o777;info.size=len(b);f.addfile(info,io.BytesIO(b))
raw=t.getvalue();z=gzip.compress(raw,compresslevel=9,mtime=0);(A/'complete.tar.gz').write_bytes(z)
assert gzip.decompress(z)==raw
with tarfile.open(fileobj=io.BytesIO(gzip.decompress(z)),mode='r:')as f:
 ms=f.getmembers();assert len(ms)==len(rows)+1 and len({m.name for m in ms})==len(ms)
 for row in rows:
  m=f.getmember(row['path']);assert m.isfile()and not m.name.startswith('/')and'..'not in Path(m.name).parts
  assert m.mode==row['mode']and pin(f.extractfile(m).read())=={k:row[k]for k in('bytes','sha256')}
save(A/'index.json',dict(schema='complete-ordinary-public-ad-corrected84-index-v1',archive=pin(z),tar=pin(raw),members=len(rows)+1,files=len(rows),all_reopened_members_verified=True,all_public_frames_verified=total,diagnosis=classification))
print(json.dumps(dict(archive=pin(z),members=len(rows)+1,report=classification['native_report'],counts=report['counts'],frames=total),sort_keys=True))
