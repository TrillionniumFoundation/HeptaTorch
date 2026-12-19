"""Freeze the exact old consumers and current narrowly derived binding code."""
from pathlib import Path
import base64,hashlib,json,shutil
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
def main():
 out=ROOT/'source-package';assert not out.exists();out.mkdir()
 sources={
  'inputs/observer':ROOT/'basis-actual3838-observer29',
  'inputs/native36':Path('/run/heptatorch-contract-reshape113-signed-dimensions-v2/native'),
  'inputs/comparison84':Path('/run/heptatorch-contract-ad84-consumers3838-v2/repository/tests/f64_leaf_view_ad_public84_v1/joint3838-source-draft-v1/comparison'),
  'inputs/comparison36':Path('/run/heptatorch-contract-ad84-consumers3838-v2/repository/tests/f64_reshape113_public36_v1/comparison-source-v1/package')}
 for target,src in sources.items():
  for p in sorted(src.rglob('*')):
   if p.is_file():save(out/target/p.relative_to(src),p.read_bytes())
 files={
  'inputs/guard84.py':Path('/run/heptatorch-contract-ad84-consumers3838-v2/H-binding-actual-v1/original/bound/ad84/package/guard.py'),
  'inputs/guard36.py':Path('/run/heptatorch-contract-ad84-consumers3838-v2/reshape-guard-v1/guard.py'),
  'inputs/guard36-inverse.json':Path('/run/heptatorch-contract-ad84-consumers3838-v2/reshape-guard-v1/guard-inverse.json'),
  'inputs/process.py':Path('/run/heptatorch-contract-ad84-consumers3838-v2/repository/tests/f64_leaf_view_ad_public84_v1/joint3838-source-draft-v1/basis-process.py')}
 for n in('prepare_consumers.py','source_binding3840.py','successor_source_check.py'):files[n]=ROOT/n
 for name,p in files.items():save(out/name,p.read_bytes())
 rows=[dict(path=p.relative_to(out).as_posix(),**pin(p.read_bytes()),mode=0o644)for p in sorted(out.rglob('*'))if p.is_file()]
 assert len(rows)==70
 save(out/'source-lock.json',encode(dict(schema='heptatorch.saved3840.original84-and36-consumer-source.v1',files=rows,original84_and36_cases_unchanged=True,original_comparators_unchanged=True,original_phase_seconds=1200,original_outer_seconds=3600,native_executed=False,Torch_executed=False)))
 publish=[('package/'+p.relative_to(out).as_posix(),p)for p in sorted(out.rglob('*'))if p.is_file()]
 publish +=[(n,ROOT/n)for n in('freeze_inputs.py','binding-projection-source-report.json','original-lock-mode-inverse-v2.json','successor_source_check_v1.py')]
 publish +=[('prepared-source-only-report.json',ROOT/'prepared-source-v2/report.json')]
 export=[]
 for name,p in publish:
  b=p.read_bytes();export.append(dict(path=name,**pin(b),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),base64=base64.b64encode(b).decode()))
 save(ROOT/'publication-source-rows.json',encode(export));print(json.dumps(dict(package_files=71,publication_files=len(export),source_lock=pin((out/'source-lock.json').read_bytes())),sort_keys=True))
if __name__=='__main__':main()
