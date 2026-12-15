#!/usr/bin/env python3
import hashlib,json,os,stat
from pathlib import Path
ROOT=Path('/workspace/scratch/96be4b2d4f31/root2077_formal_native_v340')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
review=json.loads((ROOT/'generated-v1/review.json').read_bytes())
publication={k:v['text'] for k,v in review['publication_files'].items()}
formal=review['formal_complete12']
sources={**formal,**publication}
lock=review['complete_source_lock']['files']
workflow='.github/workflows/typed-chain2077-add-layout-native.yml'
ci='tools/ci/typed_chain2077_add_layout_native_ci_v1'
wanted={**lock,workflow:pin(publication[workflow].encode()),ci+'/source-lock.json':pin(publication[ci+'/source-lock.json'].encode())}
checkout=ROOT/'source-only-checkout'
assert not checkout.exists()
checkout.mkdir(mode=0o700)
roots=[Path('/workspace/scratch/96be4b2d4f31/root2077_formal_v333/package/files'),Path('/workspace/scratch/96be4b2d4f31/runtime_v294/integration-v2/files'),Path('/workspace/scratch/96be4b2d4f31/root_cold2073/extracted/workspace')]
records={}
for name,identity in sorted(wanted.items()):
    if name in sources:
        raw=sources[name].encode();origin='complete generated review'
    else:
        options=[r/name for r in roots if (r/name).is_file()]
        raw=None
        for p in options:
            s=p.lstat()
            assert stat.S_ISREG(s.st_mode) and not p.is_symlink(),str(p)
            candidate=p.read_bytes()
            if pin(candidate)==identity:
                raw=candidate;origin=str(p);break
        assert raw is not None,('missing exact frozen input',name,[str(p)for p in options])
    assert pin(raw)==identity,('whole original bytes',name)
    target=checkout/name;target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('xb')as f:f.write(raw)
    os.chmod(target,0o644)
    assert target.read_bytes()==raw and target.stat().st_nlink==1
    records[name]=dict(identity=identity,origin=origin,new_local_copy=True)
(ROOT/'source-only-output').mkdir(mode=0o700)
out=dict(schema='heptatorch.2077-independent-source-checkout.v1',status='PASS_WHOLE71_CURRENT_INPUTS',files=records,execution=False)
(ROOT/'checkout-materialization.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=out['status'],files=len(records),bytes=sum(x['identity']['bytes']for x in records.values()))))
