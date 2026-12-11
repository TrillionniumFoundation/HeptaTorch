#!/usr/bin/env python3
import argparse,hashlib,json,stat,tarfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
here=Path(__file__).resolve().parent;index=json.loads((here/'archive-index.json').read_bytes())
raw=(here/index['archive']).read_bytes()
assert len(raw)==index['archive_bytes'] and hashlib.sha256(raw).hexdigest()==index['archive_sha256']
cat=(here/'complete-members.json').read_bytes()
assert hashlib.sha256(cat).hexdigest()==index['catalog_sha256']
rows=json.loads(cat)['files'];assert len(rows)==index['original_files']
a.output.mkdir(exist_ok=False)
with tarfile.open(here/index['archive'],'r:xz') as tar:
 names=tar.getnames();assert len(names)==len(set(names)) and len(names)==index['unique_objects']+1
 assert tar.extractfile('complete-members.json').read()==cat
 expected={'complete-members.json'}|{'objects/'+r['sha256'] for r in rows}
 assert set(names)==expected and all(m.isfile() and m.mode==0o444 for m in tar.getmembers())
 for r in rows:
  rel=Path(r['logical_path']);assert not rel.is_absolute() and '..' not in rel.parts
  data=tar.extractfile('objects/'+r['sha256']).read()
  assert len(data)==r['bytes'] and hashlib.sha256(data).hexdigest()==r['sha256']
  target=a.output/rel;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as f:f.write(data)
  target.chmod(r['mode'])
  assert target.read_bytes()==data and stat.S_IMODE(target.stat().st_mode)==r['mode']
print(json.dumps(dict(status='PASS_COMPLETE_ORIGINAL_MEMBER_RESTORE',files=len(rows),bytes=sum(r['bytes'] for r in rows)),sort_keys=True))
