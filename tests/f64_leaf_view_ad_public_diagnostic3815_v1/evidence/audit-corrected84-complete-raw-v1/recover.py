from pathlib import Path,PurePosixPath
import argparse,json,hashlib,gzip,tarfile,io,os
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 a=argparse.ArgumentParser();a.add_argument('--archive',required=True,type=Path);a.add_argument('--index',required=True,type=Path);a.add_argument('--output',required=True,type=Path);x=a.parse_args()
 index=json.loads(x.index.read_bytes());z=x.archive.read_bytes();assert pin(z)==index['archive'];raw=gzip.decompress(z);assert pin(raw)==index['tar']
 assert not x.output.exists();x.output.mkdir(parents=True)
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as t:
  members=t.getmembers();assert len(members)==index['members'] and len({m.name for m in members})==len(members)
  for m in members:
   p=PurePosixPath(m.name);assert m.isfile() and not p.is_absolute() and '..'not in p.parts and m.name==p.as_posix()
  manifest=json.loads(t.extractfile('archive-manifest.json').read());rows=manifest['files'];assert len(rows)==index['files']
  assert {m.name for m in members}=={'archive-manifest.json'}|{r['path']for r in rows}
  for row in rows:
   m=t.getmember(row['path']);b=t.extractfile(m).read();assert m.mode==row['mode'] and pin(b)=={k:row[k]for k in('bytes','sha256')}
   p=x.output/row['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(row['mode']);assert pin(p.read_bytes())==pin(b)
 report=json.loads((x.output/'native-v4/report.json').read_bytes());pure=json.loads((x.output/'pure-v2/report.json').read_bytes());frames=0
 assert pin((x.output/'native-v4/report.json').read_bytes())==index['classification']['native_report']
 for row in report['rows']:
  d=x.output/'native-v4'/('case-%03d'%row['index']);assert json.loads((d/'result.json').read_bytes())==row
  f=json.loads((d/'frames.json').read_bytes());t=json.loads((d/'transport.json').read_bytes())
  assert t==row['transport'] and t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stdin_closed_normally']
  rq=(d/'requests.frames.bin').read_bytes();rp=(d/'responses.frames.bin').read_bytes()
  assert pin(rq)==t['requests'] and pin(rp)==t['responses'] and pin((d/'stderr.bin').read_bytes())==t['stderr']
  a=b=0
  for i,v in enumerate(f,1):
   assert v['frame']==i and v['pid']==t['pid'];p=rq[a:a+v['request']['bytes']];q=rp[b:b+v['response']['bytes']]
   assert pin(p)==v['request'] and pin(q)==v['response'];a+=len(p);b+=len(q)
  assert a==len(rq) and b==len(rp) and len(f)==row['frames']==t['frames'];frames+=len(f)
 assert frames==report['frames']==pure['frames']==3132 and report['snapshots']==492
 failures=[r['index']for r in report['rows']if r['error']and r['error']['stage']=='audit_before_release']
 assert failures==index['classification']['audit_failure_indices']
 out=dict(status='PASS_COMPLETE_ARCHIVE_IDENTITY_AND_ORIGINAL_PUBLIC_DIAGNOSTIC_REPLAY',members=len(members),files=len(rows),frames=frames,cases=84,snapshots=492,public_audit_failures=failures,actual_diagnostic_counts=report['counts'],native_executed=False,Torch_executed=False,fixed_Torch_qualification=False,original_owner_tables_qualified=False,original35_qualified=False)
 (x.output/'recovery-report.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,sort_keys=True))
if __name__=='__main__':main()
