#!/usr/bin/env python3
"""Verify or restore every original file in this immutable public observation archive."""
import argparse,hashlib,json,os,tarfile
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
EXPECTED=dict(bytes=858441,sha256='0d3bbea67c8304739e96dcd74524008951f2873cdc739fc6f5f49f6f59824227')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--archive',type=Path,default=HERE/'complete-originals.tar.gz');p.add_argument('--output',type=Path);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
 raw=a.archive.read_bytes();assert pin(raw)==EXPECTED
 if a.output is not None:a.output.mkdir(parents=True,exist_ok=False)
 with tarfile.open(a.archive,'r:gz')as t:
  members=t.getmembers();assert all(m.isfile()for m in members)
  assert len({m.name for m in members})==len(members)
  manifest=json.loads(t.extractfile('manifest.json').read());seen=set();total=0
  assert len(manifest['files'])==manifest['files_count']==185
  expected={'manifest.json'}|{'blobs/'+r['sha256']for r in manifest['files']};assert {m.name for m in members}==expected
  for r in manifest['files']:
   path=PurePosixPath(r['path']);assert not path.is_absolute()and '..'not in path.parts and r['path']not in seen;seen.add(r['path'])
   data=t.extractfile('blobs/'+r['sha256']).read();assert pin(data)=={k:r[k]for k in('bytes','sha256')};total+=len(data)
   if a.output is not None:
    q=a.output.joinpath(*path.parts);q.parent.mkdir(parents=True,exist_ok=True)
    with q.open('xb')as f:f.write(data)
    q.chmod(r['mode']);assert pin(q.read_bytes())=={k:r[k]for k in('bytes','sha256')}and q.stat().st_mode&0o777==r['mode']
  assert total==manifest['raw_bytes']==16343651
 report=dict(status='PASS_COMPLETE_ORIGINAL_BYTES_AND_MODES',files=len(seen),original_bytes=total,archive=EXPECTED,restored=a.output is not None,numeric_tests_rerun=False)
 a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
