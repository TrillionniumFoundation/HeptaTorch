#!/usr/bin/env python3
"""Verify every archived byte and optionally restore the original path tree under a new directory."""
import argparse,gzip,hashlib,io,json,tarfile
from pathlib import Path
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path);a=p.parse_args()
 index=json.loads((R/'archive-index.json').read_text());parts=[]
 for row in index['parts']:
  b=(R/row['path']).read_bytes();assert pin(b)=={k:row[k] for k in ('bytes','sha256')};parts.append(b)
 raw=b''.join(parts);assert pin(raw)==index['archive'];inflated=gzip.decompress(raw)
 with tarfile.open(fileobj=io.BytesIO(inflated),mode='r:') as tar:
  members=tar.getmembers();assert all(x.isfile() for x in members);names=[x.name for x in members];assert len(names)==len(set(names))
  mraw=tar.extractfile('manifest.json').read();assert mraw==(R/'manifest.json').read_bytes();manifest=json.loads(mraw)
  expected={'manifest.json'}|{'blobs/'+x['sha256'] for x in manifest['files']};assert set(names)==expected
  blobs={}
  for n in sorted(expected-{'manifest.json'}):
   b=tar.extractfile(n).read();assert hashlib.sha256(b).hexdigest()==n.split('/')[1];blobs[n]=b
  if a.output:a.output.mkdir(parents=True,exist_ok=False)
  for row in manifest['files']:
   b=blobs['blobs/'+row['sha256']];assert pin(b)=={k:row[k] for k in ('bytes','sha256')};relative=Path(row['path'].lstrip('/'));assert relative.parts and '..' not in relative.parts
   if a.output:
    q=a.output/relative;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b);q.chmod(int(row['mode'],8));assert q.read_bytes()==b and oct(q.stat().st_mode&0o777)==row['mode']
 print(json.dumps(dict(status='PASS_ALL_COMPLETE_BYTES_AND_MODES',files=len(manifest['files']),unique_blobs=len(blobs),original_bytes=manifest['original_bytes'],restored=bool(a.output)),sort_keys=True))
if __name__=='__main__':main()
