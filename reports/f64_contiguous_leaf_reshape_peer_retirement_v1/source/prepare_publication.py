import hashlib,json,shutil,stat
from pathlib import Path
R=Path(__file__).resolve().parent
N=R/'publication/repository/reports/f64_contiguous_leaf_reshape_peer_retirement_v1'
(N/'source/prepare_publication.py').write_bytes(Path(__file__).read_bytes())
def row(p):
 b=p.read_bytes()
 return dict(path=str(p.relative_to(N.parent.parent)),source=str(p),bytes=len(b),mode='100644',sha256=hashlib.sha256(b).hexdigest(),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
rows=[row(p) for p in sorted(N.rglob('*')) if p.is_file()]
manifest=dict(schema='complete-duplicate-retirement-publication-v1',namespace='reports/f64_contiguous_leaf_reshape_peer_retirement_v1',member_count=len(rows),files=[{k:v for k,v in r.items() if k!='source'} for r in rows],source33_qualified=False,original35_qualified=False,native_executed=False)
m=N/'publication-manifest.json'
with m.open('x') as f:json.dump(manifest,f,indent=2,sort_keys=True);f.write('\n')
rows.append(row(m));rows.sort(key=lambda r:r['path'])
(R/'publication/prepared-rows.json').write_text(json.dumps(rows,indent=2,sort_keys=True)+'\n')
print(json.dumps(dict(files=len(rows),bytes=sum(r['bytes'] for r in rows),manifest=row(m))))
