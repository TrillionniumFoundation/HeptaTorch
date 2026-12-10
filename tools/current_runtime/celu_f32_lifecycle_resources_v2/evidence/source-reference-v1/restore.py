#!/usr/bin/env python3
import argparse,hashlib,io,json,stat,tarfile
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--repository',type=Path,required=True);p.add_argument('--index',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
index=json.loads(a.index.read_bytes());parts=[]
for row in index['parts']:
 raw=(a.repository/row['path']).read_bytes();assert len(raw)==row['bytes'] and sha(raw)==row['sha256'];parts.append(raw)
raw=b''.join(parts);assert len(raw)==index['archive_bytes'] and sha(raw)==index['archive_sha256']
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:xz') as tar:
 members=tar.getmembers();assert len({m.name for m in members})==len(members) and all(m.isfile() for m in members)
 manifest_raw=tar.extractfile('manifest.json').read();assert sha(manifest_raw)==index['manifest_sha256'];manifest=json.loads(manifest_raw)
 objects={}
 for m in members:
  if m.name=='manifest.json':continue
  value=tar.extractfile(m).read();h=sha(value);assert m.name=='cas/'+h;objects[h]=value
 assert set(objects)=={r['sha256'] for r in manifest['files'].values()}
 a.output.mkdir(parents=True,exist_ok=False)
 for name,row in manifest['files'].items():
  relative=Path(name);assert not relative.is_absolute() and '..' not in relative.parts
  value=objects[row['sha256']];assert len(value)==row['bytes'];target=a.output/relative;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as f:f.write(value)
  target.chmod(row['mode']);assert sha(target.read_bytes())==row['sha256'] and stat.S_IMODE(target.stat().st_mode)==row['mode']
print(json.dumps(dict(status='PASS_ALL_ORIGINAL_BYTES_AND_MODES_RESTORED',files=len(manifest['files']),bytes=sum(x['bytes'] for x in manifest['files'].values()),native_executed=False),sort_keys=True))
