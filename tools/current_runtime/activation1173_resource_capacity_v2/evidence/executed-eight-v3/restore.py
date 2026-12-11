#!/usr/bin/env python3
import argparse,hashlib,io,json,stat,tarfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);args=p.parse_args()
here=Path(__file__).resolve().parent
index=json.loads((here/'archive-index.json').read_bytes());chunks=[];offset=0
for r in index['parts']:
 rel=Path(r['path']);assert not rel.is_absolute() and '..' not in rel.parts
 raw=(here/rel).read_bytes()
 assert len(raw)==r['bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256'] and r['offset']==offset
 chunks.append(raw);offset+=len(raw)
archive=b''.join(chunks)
assert len(archive)==index['archive_bytes'] and hashlib.sha256(archive).hexdigest()==index['archive_sha256']
catalog=(here/'complete-members.json').read_bytes()
assert hashlib.sha256(catalog).hexdigest()==index['catalog_sha256']
rows=json.loads(catalog)['files'];assert len(rows)==index['original_files']
args.output.mkdir(exist_ok=False)
with tarfile.open(fileobj=io.BytesIO(archive),mode='r:xz') as tar:
 members=tar.getmembers();names=[r.name for r in members]
 assert len(names)==len(set(names))==index['unique_objects']+1
 assert all(r.isfile() and r.mode==0o444 for r in members)
 assert set(names)=={'complete-members.json'}|{'objects/'+r['sha256'] for r in rows}
 assert tar.extractfile('complete-members.json').read()==catalog
 for r in rows:
  rel=Path(r['logical_path']);assert not rel.is_absolute() and '..' not in rel.parts
  raw=tar.extractfile('objects/'+r['sha256']).read()
  assert len(raw)==r['bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256']
  target=args.output/rel;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as f:f.write(raw)
  target.chmod(r['mode'])
  assert target.read_bytes()==raw and stat.S_IMODE(target.stat().st_mode)==r['mode']
print(json.dumps(dict(status='PASS_COMPLETE_EXECUTED_EVIDENCE_RESTORE',files=len(rows),bytes=sum(r['bytes'] for r in rows)),sort_keys=True))
