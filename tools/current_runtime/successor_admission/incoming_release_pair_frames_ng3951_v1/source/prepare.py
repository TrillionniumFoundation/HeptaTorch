"""Copy complete immutable parents into a distinct physical source-only task root."""
import hashlib,json,os,stat
from pathlib import Path
R=Path(__file__).resolve().parent
B=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-recovered-work-v2')
T=R.parent/'retain-frames-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def physical(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=physical(p);assert stat.S_ISREG(a[2])and a[3]==1
 b=p.read_bytes();assert a==physical(p);return b,a
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
rows=[]
def copy(src,dst):
 b,a=read(src);dst.parent.mkdir(parents=True,exist_ok=True)
 with dst.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(dst,stat.S_IMODE(a[2]));assert read(dst)[0]==b and physical(src)==a
 rows.append(dict(source=str(src),path=str(dst.relative_to(R)),source_physical=a,copy_physical=physical(dst),mode=stat.S_IMODE(a[2]),**pin(b)))

def main():
 capture=json.loads(read(R/'upstream-git-capture.json')[0]);checks=[]
 for i,name in enumerate(['release-composition-root-review-v1','release-callers-v2-root-review']):
  pkg=B/name/'package';v=capture['upstream'][i]
  assert v['status']=='fulfilled' and not v['value'].get('isError')
  text=v['value']['structuredContent']['content'];raw=text.encode();local,a=read(pkg/'publication-manifest.json');assert local==raw
  m=json.loads(raw);public=[]
  for row in m['files']:
   b,old=read(pkg/row['path']);assert pin(b)=={k:row[k]for k in('bytes','sha256')}
   blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert blob==row['git_blob']
   public.append(dict(path=row['path'],physical=old,git_blob=blob,**pin(b)))
  checks.append(dict(namespace=m['namespace'],manifest=pin(raw),complete_public_files=len(public),full_public_readback=public))
  for n in ['publication-manifest.json','originals-manifest.json','README.md']:
   copy(pkg/n,R/'inputs/upstream-publications'/name/n)
 for p in sorted((T/'inputs/native').rglob('*')):
  if p.is_file():copy(p,R/'inputs/native'/p.relative_to(T/'inputs/native'))
 I=B/'incoming-gradient-retain-v2'
 for p in sorted((I/'source').glob('*.py')):copy(p,R/'source'/p.name)
 for n in ['source-capture.json','source-derivation.json','run.py']:
  copy(I/n,R/'inputs/upstream-incoming'/n)
 C=B/'release-composition-root-review-v1'
 for p in sorted((C/'package/source').rglob('*.py')):copy(p,R/'source/legacy_release'/p.relative_to(C/'package/source'))
 old=C/'originals/composition'
 for sub in ['current','previous']:
  for p in sorted((old/'inputs'/sub).glob('*.hepta')):copy(p,R/'inputs/release-legacy'/sub/p.name)
 for src,name in [
  (old/'input-capture.json','original-input-capture.json'),
  (old/'inputs/callers/proof.json','caller-proof.json'),
  (old/'inputs/release/source-proof.json','release-source-proof.json'),
  (old/'inputs/release/integer-bounds.json','release-integer-bounds.json'),
  (C/'fresh-functional/prove_composition/new-result/proof.json','composition-proof.json'),
  (C/'fresh-functional/prove_composition/new-result/controls.json','composition-controls.json'),
  (C/'fresh-functional/prove_composition/new-result/report.json','composition-report.json'),
  (C/'fresh-functional/replay_release_dependency_v2/new-result/report.json','release-report.json')]:
  copy(src,R/'inputs/release-legacy/reference'/name)
 out=dict(schema='heptatorch.incoming-release-frames-source-capture.v1',copies=rows,upstream_complete_public_readbacks=checks,all_sources_physically_unchanged=True,new_physical_copies=True,native_executed=False,source33_admitted=False)
 (R/'source-capture.json').write_bytes(enc(out))
 print(json.dumps(dict(status='PASS_COMPLETE_PARENT_CAPTURE',copied_inputs=len(rows),bytes=sum(r['bytes']for r in rows),publication_files=[x['complete_public_files']for x in checks],source_capture=pin(enc(out))),sort_keys=True))
if __name__=='__main__':main()
