import hashlib,json,lzma,subprocess,sys,time
from pathlib import Path
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d');R=B/'HeptaTorch'
raw=(B/'runtime-publications/celu-lifecycle-native-source-v1.json.xz').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='3346699d8f0acf1cf663678f5e04bd54663f410a005c601b72fe0c249b6035a8'
v=json.loads(lzma.decompress(raw));target=R/v['directory']
for name,digest in v['existing'].items():assert hashlib.sha256((target/name).read_bytes()).hexdigest()==digest
assert all(not (target/name).exists() for name in v['files'])
for name,row in v['files'].items():
 data=row['content'].encode();assert hashlib.sha256(data).hexdigest()==row['sha256']
 p=target/name;assert '..' not in Path(name).parts and not Path(name).is_absolute()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(data)
 if p.suffix=='.py':compile(data,str(p),'exec',dont_inherit=True,optimize=0)
out=B/'celu-lifecycle-resources-v2/native-framework-source-v1'
out.mkdir(exist_ok=False)
cmd=[str(B/'native-activation-oracle-v1/python-base/bin/python3.12'),'-I','-S','-B',str(target/'source_controls_native.py'),'--expected-contract-sha256','bf4201b347e7b7631fffdacea7d24dc13fba55a8f21d0923bb66a34b0870fcbd','--reference-directory',str(B/'celu-lifecycle-resources-v2/reference-v1'),'--output',str(out/'controls')]
start=time.monotonic()
with (out/'stdout').open('xb') as o,(out/'stderr').open('xb') as e:r=subprocess.run(cmd,cwd=R,stdout=o,stderr=e,timeout=3600,check=False)
record=dict(argv=cmd,exit_code=r.returncode,elapsed_seconds=time.monotonic()-start,stdout_sha256=hashlib.sha256((out/'stdout').read_bytes()).hexdigest(),stderr_sha256=hashlib.sha256((out/'stderr').read_bytes()).hexdigest(),native_executed=False,Torch_executed=False)
(out/'process.json').write_text(json.dumps(record,sort_keys=True,indent=2)+'\n')
print(json.dumps(record,sort_keys=True),flush=True)
sys.exit(r.returncode)
