from pathlib import Path
import json,hashlib
root=Path("/run/heptatorch-root-active-v1/rank5-full480-github-independent-v1")
out=root/'packet'
out.mkdir(exist_ok=False)
count=0
for transport in sorted((root/'transport').glob('rows-*.json')):
 for r in json.loads(transport.read_bytes()):
  p=Path(r['path']);assert not p.is_absolute() and '..' not in p.parts
  b=r['content'].encode();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
  assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob']
  target=out/p;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as f:f.write(b)
  target.chmod(0o755 if r.get('mode') in (493,'100755') else 0o644)
  assert target.read_bytes()==b
  count+=1
assert count==215
print(json.dumps({'status':'PASS_ALL_GITHUB_PACKET_BYTES_RESTORED','files':count}))
