import hashlib,json,os,shutil
from pathlib import Path
source=Path('/workspace/scratch/c10d27f434b9/rank-strided-sum2831-v1')
root=Path('/tmp/heptatorch-image16-profile-local-v1')
root.mkdir(exist_ok=False)
rows=json.loads((source/'cold-support/actual-inputs.json').read_bytes())
out=[]
for i,row in enumerate(rows):
 original=source/row['snapshot'];raw=original.read_bytes()
 assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
 if i==0:relative=Path('sources/parent2830.hepta')
 elif i==12:relative=Path('toolchain/stack-linker-session')
 elif i==13:relative=Path('toolchain/stack-module-compiler')
 else:relative=Path('HeptaTorch')/row['recorded_path'].split('/repo/',1)[1]
 target=root/relative;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open('xb')as f:f.write(raw)
 os.chmod(target,row['mode'])
 assert target.stat().st_ino!=original.stat().st_ino or target.stat().st_dev!=original.stat().st_dev
 assert target.read_bytes()==raw
 out.append(dict(original=str(original),new_path=str(target),bytes=len(raw),sha256=row['sha256'],mode=row['mode']))
(root/'actual-source-materialization.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status='PASS_COMPLETE14_NEW_PHYSICAL_SOURCE_AND_TOOL_INPUTS',inputs=len(out),root=str(root))))
