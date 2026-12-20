import hashlib,json,stat
from pathlib import Path
P=Path(__file__).resolve().parent;R=P/'repository';NS='reports/f64_contiguous_leaf_reshape_peer_v1';N=R/NS
rows=[]
for p in sorted(N.rglob('*')):
 if not p.is_file():continue
 b=p.read_bytes();assert stat.S_IMODE(p.stat().st_mode)==0o644;b.decode('utf-8');rows.append(dict(path=str(p.relative_to(N)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),mode='100644'))
assert not (N/'publication-manifest.json').exists()
main=json.loads((N/'container.json').read_bytes());obs=json.loads((N/'observations/container.json').read_bytes())
manifest=dict(schema='heptatorch-independent-f64-reshape-peer-publication-v1',namespace=NS,reviewed_commit='cd13f5fceff12887e1219ba73b24cd2e1eeb6d49',member_count=len(rows),members=rows,complete_originals=main['members'],complete_original_bytes=main['logical_bytes'],archive=main['archive'],observation_originals=obs['members'],observation_original_bytes=obs['logical_bytes'],observation_archive=obs['archive'],independent_cold_processes=32,new_numerical_cases=114,new_native_frames=2338,focused_original_cases=20,focused_original_passed=19,source33_qualified=False,original35_qualified=False,default_image_changed=False,old_owner_proof_qualification_transferred=False,main_ref_updated=False)
p=N/'publication-manifest.json';p.write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n');p.chmod(0o644)
all_rows=[]
for p in sorted(N.rglob('*')):
 if p.is_file():
  b=p.read_bytes();all_rows.append(dict(source=str(p),path=str(p.relative_to(R)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),mode='100644'))
(P/'prepared-rows.json').write_text(json.dumps(all_rows,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(files=len(all_rows),bytes=sum(r['bytes'] for r in all_rows),manifest_bytes=(N/'publication-manifest.json').stat().st_size,manifest_sha256=hashlib.sha256((N/'publication-manifest.json').read_bytes()).hexdigest()),sort_keys=True))
