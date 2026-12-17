#!/usr/bin/env python3
import ast,base64,gzip,hashlib,json,os,tarfile,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ZIP=Path('/tmp/heptatorch-hole2895-hosted50103606457-recovery-v1/HeptaTorch_Hole2895_CI_50103606457_CompleteOriginals.zip')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 root=ROOT/'repository-v2';root.mkdir(parents=True,exist_ok=False)
 pins=json.loads((ROOT/'base-file-pins.json').read_bytes());expected={r['path']:r for r in pins};found=set();seen=set()
 with ZIP.open('rb')as h:assert hashlib.file_digest(h,'sha256').hexdigest()=='e8efb5689cf0c62e98ae7dddb96c52090b01254201e3f1d598631dfc4a1ffc73'
 with zipfile.ZipFile(ZIP)as z:
  name=next(x for x in z.namelist()if x.endswith('.tar.gz'))
  with z.open(name)as raw,gzip.GzipFile(fileobj=raw)as gz:
   with tarfile.open(fileobj=gz,mode='r|')as t:
    for m in t:
     assert m.name not in seen;seen.add(m.name)
     if m.name.startswith('execution/repository/')and m.isfile():rel=m.name[len('execution/repository/'):]
     elif m.name=='execution/source-lock.json':rel='tools/ci/typed_leaf_hole2894_v1/source-lock.json'
     else:continue
     assert rel in expected and rel not in found
     b=t.extractfile(m).read();r=expected[rel];assert pin(b)=={k:r[k]for k in ('bytes','sha256')}
     assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_sha']
     p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(0o644);found.add(rel)
   while gz.read(1<<20):pass
   while raw.read(1<<20):pass
 assert found==set(expected)and len(seen)==791
 extras=json.loads((ROOT/'extra-source-payload.json').read_bytes())
 for r in extras:
  b=base64.b64decode(''.join(r['base64'].split()),validate=True)
  assert pin(b)=={k:r[k]for k in ('bytes','sha256')}and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_sha']
  p=root/r['path'];assert not p.exists();p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(0o644)
 parsed=[]
 for p in sorted(root.rglob('*.py')):ast.parse(p.read_bytes(),filename=str(p));parsed.append(str(p.relative_to(root)))
 result=dict(status='PASS_SOURCE_ONLY_FULL_HOSTED_BASE_AND_EXACT_EXTRA_SOURCE_MATERIALIZATION',source_archive_sha256='e8efb5689cf0c62e98ae7dddb96c52090b01254201e3f1d598631dfc4a1ffc73',original_base_files=len(found),extra_files=len(extras),Python_AST_sources=len(parsed),all_complete_original_source_bytes_SHA_Git_SHA_verified=True,new_native_executed=False,new_Torch_executed=False)
 (ROOT/'source-materialization-v2.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
