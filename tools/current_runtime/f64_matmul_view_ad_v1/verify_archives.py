"""Verify every byte and mode in the published F64 permutation custody archives."""
from pathlib import Path
import argparse,base64,gzip,hashlib,io,json,os,tarfile

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def safe(name):
 p=Path(name);assert not p.is_absolute()and '..'not in p.parts and p.parts
 return p
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument('--package',type=Path,default=Path(__file__).resolve().parent)
 p.add_argument('--restore',type=Path)
 p.add_argument('--report',type=Path)
 a=p.parse_args();package=a.package.resolve(strict=True)
 meta=json.loads((package/'evidence/complete-363-v1/archive-transfer.json').read_bytes())
 if a.restore:a.restore.mkdir(parents=True,exist_ok=False)
 results=[]
 for item in meta['archives']:
  chunks=[];offset=0
  for row in item['parts']:
   b=(package/safe(row['path'])).read_bytes();assert pin(b)==row['encoded']
   raw=base64.b64decode(b,validate=True);assert pin(raw)==row['decoded']and row['offset']==offset
   offset+=len(raw);chunks.append(raw)
  raw=b''.join(chunks);assert pin(raw)==item['archive']
  ib=(package/safe(item['index_path'])).read_bytes();assert pin(ib)==item['index']
  idx=json.loads(ib);assert idx['archive']==item['archive']
  expected={r['path']:r for r in idx['members']}
  assert len(expected)==len(idx['members'])==item['member_count'];seen=set();total=0
  with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz')as tar:
   for m in tar:
    assert m.isfile()and m.name in expected and m.name not in seen
    r=expected[m.name];b=tar.extractfile(m).read()
    assert pin(b)=={k:r[k]for k in('bytes','sha256')}and m.mode==r['mode']
    if a.restore:
     out=a.restore/item['name']/safe(m.name);out.parent.mkdir(parents=True,exist_ok=True)
     with out.open('xb')as f:f.write(b)
     os.chmod(out,m.mode)
     assert out.read_bytes()==b and out.stat().st_mode&0o7777==m.mode
    seen.add(m.name);total+=len(b)
  with gzip.GzipFile(fileobj=io.BytesIO(raw))as z:
   while z.read(1024*1024):pass
  assert seen==set(expected)and total==idx['original_bytes']
  results.append(dict(name=item['name'],members=len(seen),original_bytes=total,archive=pin(raw),status='PASS_CONTENT_CUSTODY',original_process_success=idx.get('process_success'),original_process_status=item['process_result_status'],original_exit_code=item.get('original_exit_code')))
 report=dict(schema='heptatorch.f64-matmul-view.complete-archive-verification.v1',status='PASS',
  archives=results,members=sum(r['members']for r in results),
  original_bytes=sum(r['original_bytes']for r in results),
  complete_member_readback=True,original_modes_verified=True,
  restored=bool(a.restore),original_physical_identities_restored=False,
  native_executed=False,qualification_transferred=False)
 if a.report:
  a.report.parent.mkdir(parents=True,exist_ok=True)
  with a.report.open('x')as f:json.dump(report,f,sort_keys=True,indent=2);f.write('\n')
 print(json.dumps(report,sort_keys=True))

if __name__=='__main__':main()
