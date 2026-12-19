#!/usr/bin/env python3
from pathlib import Path
import hashlib,json
W=Path(__file__).resolve().parent;OLD=Path('/run/heptatorch-optimizer-capacity3844-v1/repair-package-v2');OUT=W/'repair-package-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
def main():
 assert not OUT.exists()
 original=(OLD/'original-repack-v1.py').read_bytes();basis=(OLD/'repack.py').read_bytes();inv=json.loads((OLD/'repack-whole-inverse.json').read_bytes());r=basis
 assert pin(r)==inv['current'] and pin(original)==inv['original']
 for e in reversed(inv['edits']):assert r.count(e['after'].encode())==e['occurrences']==1;r=r.replace(e['after'].encode(),e['before'].encode(),1)
 assert r==original
 edits=[("summary['functions']==3640","summary['functions']==3641"),
 ("dict(bytes=11467620,sha256='985e92519d736ec0b3519a9c7e3e26178583fbfafa6753c7f4b5594309c3378a')","dict(bytes=11472102,sha256='89236da63b844f92deb6a35dcab1394e567f94bde591206e3d1364ccd1fbc955')"),
 ('complete_dependency_refined_repacked3844_v1','complete_dependency_refined_repacked3845_v1'),('heptatorch.refined-order-repack3844.v2','heptatorch.refined-order-repack3845.v1')]
 current=basis
 for b,a in edits:
  assert current.count(b.encode())==1;current=current.replace(b.encode(),a.encode(),1)
 r=current
 for b,a in reversed(edits):assert r.count(a.encode())==1;r=r.replace(a.encode(),b.encode(),1)
 assert r==basis
 inv['edits'].extend([dict(before=b,after=a,occurrences=1)for b,a in edits]);inv['intermediate_complete3844']=pin(basis);inv['current']=pin(current);inv['successor_scope']='3845 whole source population and fixed input pin; complete DP unchanged'
 save(OUT/'repack.py',current);save(OUT/'original-repack-v1.py',original);save(OUT/'repack-whole-inverse.json',encode(inv));save(OUT/'refine_partition_v3.py',(OLD/'refine_partition_v3.py').read_bytes())
 save(W/'repack-preparation-v1/basis-repack3844.py',basis);save(W/'repack-preparation-v1/successor-inverse.json',encode(dict(original=pin(basis),current=pin(current),edits=[dict(before=b,after=a,occurrences=1)for b,a in edits],complete_inverse=True)))
 print(json.dumps(dict(status='PASS_COMPLETE_REPACK_INVERSE_ONLY',current=pin(current),source=dict(bytes=11472102,sha256='89236da63b844f92deb6a35dcab1394e567f94bde591206e3d1364ccd1fbc955')),sort_keys=True))
if __name__=='__main__':main()
