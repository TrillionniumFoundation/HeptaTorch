from pathlib import Path
import base64,hashlib,json,sys
R=Path('/dev/shm/heptatorch-noalias-A6075-final-readback-c10d-v3')
P=R/'reports/portable_f64_factory3485_noalias_cold_v1/desktop-cold-A-v1/independent-bind-v2/complete-original-v1/original-gzip'
manifest=json.loads((P/'parts.json').read_bytes())
assert len(manifest['parts'])==23 and manifest['bytes']==11967718
out=R/'parts';out.mkdir(exist_ok=True)
reports=R/'materialization-receipts';reports.mkdir(exist_ok=True)
for n in map(int,sys.argv[1:]):
 row=manifest['parts'][n];src=R/'transport-b64'/('%03d.b64'%n)
 b=base64.b64decode(b''.join(src.read_bytes().split()),validate=True)
 assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob_sha1']
 p=out/row['path']
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
 rec=dict(index=n,path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=row['git_blob_sha1'],transport_base64_bytes=src.stat().st_size,transport_base64_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),whole_binary_readback=True)
 (reports/('%03d.json'%n)).write_text(json.dumps(rec,sort_keys=True,indent=2)+'\n')
 src.unlink()
 print(json.dumps(rec))
