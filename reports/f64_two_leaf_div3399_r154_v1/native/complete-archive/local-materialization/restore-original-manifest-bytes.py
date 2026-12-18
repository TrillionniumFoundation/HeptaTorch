import ast,hashlib,json
from pathlib import Path
R=Path('/dev/shm/heptatorch-ng6-div48-archive-r154-v1')
ROWS=[{"name":"manifest/chunk-000.json","pin":{"bytes":87693,"sha256":"a9e29a74f9206498ab62a2d79deb1c0c0617f771ab465561decb0e6f7a454bc8"}},{"name":"manifest/chunk-001.json","pin":{"bytes":87698,"sha256":"202e5cecce9dea6ca96a12eec27e6026f61488e1bf242102bb1d5b497bf93fb0"}},{"name":"manifest/chunk-002.json","pin":{"bytes":70422,"sha256":"f22245d09e997e42e5b1ca244fe22b001b030f9d227728152f72ec65213f9fc6"}}]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
changes=[]
for row in ROWS:
 p=R/row['name'];b=p.read_bytes();assert b.endswith(b'\n') and pin(b[:-1])==row['pin']
 backup=R/'local-materialization-diagnostics/added-newline'/row['name'];backup.parent.mkdir(parents=True,exist_ok=True)
 with backup.open('xb') as f:f.write(b)
 assert backup.read_bytes()==b
 p.write_bytes(b[:-1]);assert p.read_bytes()==b[:-1] and pin(p.read_bytes())==row['pin']
 changes.append(dict(path=row['name'],before=pin(b),after=pin(b[:-1]),removed_only_local_added_final_newline=True,original_Git_blob_bytes_unchanged=True))
b=(R/'restore.py').read_bytes();assert pin(b)==dict(bytes=11547,sha256='5f114bf262a336403e509c0dd1f37348a67ca2f77a9ef95662397d03c26b458b');compile(ast.parse(b),'restore.py','exec',dont_inherit=True,optimize=0)
report=dict(status='PASS_EXACT_ORIGINAL_MANIFEST_CHUNK_BYTES_RESTORED_LOCALLY',changes=changes,old_local_materializations_retained=True,native_or_reference_executed=False)
q=R/'local-materialization-diagnostics/report.json';q.parent.mkdir(parents=True,exist_ok=True)
with q.open('x') as f:json.dump(report,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps(report),flush=True)
