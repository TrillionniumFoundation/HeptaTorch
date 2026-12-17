#!/usr/bin/env python3
"""Restore complete retained originals without executing any native/Torch code."""
from pathlib import Path
import hashlib,json,os,stat,zipfile
W=Path('/workspace/scratch/26f138161a0c')
OUT=W/'r120-control'
def pin(b): return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def write_json(p,v):
    with p.open('x') as f: f.write(json.dumps(v,sort_keys=True,indent=2)+'\n')
library=json.loads((OUT/'Library-core-local-readback.json').read_bytes())
for row in library['files']:
    p=Path(row['path']);assert p.is_file() and not p.is_symlink()
    assert pin(p.read_bytes())=={k:row[k] for k in ('bytes','sha256')}
    assert os.getxattr(p,'user.library-file-id').decode()==row['library_file_id']

jobs=[
  (W/'unified3128-r119-results/HeptaTorch_Unified3128_Original48_Complete_r119_v1.zip',
   W/'unified3128-r119-results/HeptaTorch_Unified3128_Original48_Complete_r119_v1.manifest.json',
   'rows',None,dict(bytes=11465955,sha256='e76958a136ba1cd55193fd694212e4d2edbe645ba7e9d39041792466abbaba6c')),
  (W/'unified3128-r119-numeric257-results/HeptaTorch_Unified3128_Original257_Inputs_r119_v1.zip',
   W/'unified3128-r119-numeric257-results/HeptaTorch_Unified3128_Original257_Inputs_r119_v1.members.json',
   'members',Path('/tmp/heptatorch-root-unified3128-numeric257-r119-v1'),dict(bytes=168290,sha256='ed725928983cb1f5148c274bcbe59a5f3134c266b9b4a35872cc67fc8fc472f9')),
]
results=[]
for archive,manifest,key,root,want in jobs:
    assert pin(archive.read_bytes())==want
    m=json.loads(manifest.read_bytes());rows=m[key];restored=[]
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        members=[x.get('member',x.get('path')) for x in rows]
        assert len(members)==len(set(members))
        assert set(z.namelist())==set(members)|({'manifest.json'} if key=='rows' else set())
        for row in rows:
            name=row.get('member',row.get('path'));raw=z.read(name)
            assert pin(raw)=={k:row[k] for k in ('bytes','sha256')}
            assert stat.S_IMODE(z.getinfo(name).external_attr>>16)==row['mode']
            if root is None:
                p=Path(row['original_path'])
                assert p.is_relative_to('/dev/shm/heptatorch-root-unified3128-regressions-r119-v1') or p.is_relative_to('/tmp/heptatorch-root-unified3128-r117-v1/paired/native-first') or p==W/'unified3128-r119-results/run-original48.py'
            else:
                p=root/row['path'];assert p.is_relative_to(root) and '..' not in Path(row['path']).parts
            assert not any(q.is_symlink() for q in [p,*p.parents])
            existed=p.exists()
            if existed:
                assert p.is_file() and p.read_bytes()==raw and stat.S_IMODE(p.stat().st_mode)==row['mode']
            else:
                p.parent.mkdir(parents=True,exist_ok=True)
                with p.open('xb') as f:f.write(raw)
                p.chmod(row['mode'])
            assert p.read_bytes()==raw and stat.S_IMODE(p.stat().st_mode)==row['mode']
            restored.append({**row,'path':str(p),'already_present_identical':existed})
    result=dict(archive=str(archive),archive_pin=want,files=len(rows),original_bytes=sum(x['bytes'] for x in rows),all_CRC_SHA_modes_and_physical_readback=True,rows=restored)
    target=OUT/('original48-physical-restore-r121.json' if root is None else 'numeric257-inputs-physical-restore-r121.json')
    if target.exists():
        prior=json.loads(target.read_bytes())
        assert prior['archive_pin']==want and prior['files']==len(rows)
        for old,new in zip(prior['rows'],restored,strict=True):
            assert all(old[k]==new[k] for k in ('path','bytes','sha256','mode'))
    else:write_json(target,result)
    results.append({k:v for k,v in result.items() if k!='rows'})
write_json(OUT/'all-original3128-physical-restore-r121.json',dict(status='PASS',library8_verified=True,native_executed=False,Torch_executed=False,restores=results))
print(json.dumps(results),flush=True)
