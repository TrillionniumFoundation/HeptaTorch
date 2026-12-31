#!/usr/bin/env python3
"""Record exact service-identity correction before any CI execution."""
import hashlib, json, shutil
from pathlib import Path
R=Path(__file__).parent
A=R/'integration-v3';B=R/'integration-v4'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def change(name,pairs):
    before=(A/'install'/name).read_bytes();s=before;steps=[]
    for label,old,new in pairs:
        old=old.encode();new=new.encode();assert s.count(old)==1,label
        at=s.index(old);after=s[:at]+new+s[at+len(old):]
        assert after[:at]+old+after[at+len(new):]==s
        steps.append(dict(label=label,offset=at,removed=old.decode(),inserted=new.decode(),before=pin(s),after=pin(after)));s=after
    (B/'install'/name).write_bytes(s)
    proof=dict(schema='heptatorch.owner-v9.capacity-v2.complete-control-inverse.v1',target=name,before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(s),whole_utf8=s.decode()),steps=steps,whole_forward_equal=True,whole_inverse_equal=True)
    (B/'inverses'/(Path(name).name+'.SERVICE_IDENTITY_INVERSE.json')).write_bytes(enc(proof))
    return s
assert not B.exists();shutil.copytree(A,B)
p='tools/current_runtime/current110_owner_capacity'
old='heptatorch-current110-(?:toolchain|native|source|machine|api112|copy112|fixed208|sgd-lifecycle|original3043-matching|original3043-canonical)-[0-9]+-[0-9]+'
prepare=change(p+'_prepare_ci.py',[('exact independent preparation service',old,'heptatorch-current110-owner-capacity-prepare-[0-9]+-[0-9]+')])
C=json.loads((A/'CI_COMPONENTS.json').read_bytes())
driver=change(p+'_ci.py',[
    ('exact independent ten-stage service namespace',old,old.replace('heptatorch-current110-','heptatorch-current110-owner-capacity-')),
    ('complete preparation controller identity',"PREPARE_CONTROLLER_PIN = "+repr(C['prepare_ci']),"PREPARE_CONTROLLER_PIN = "+repr(pin(prepare)))])
C.update(prepare_ci=pin(prepare),ci=pin(driver));(B/'CI_COMPONENTS.json').write_bytes(enc(C))
print(json.dumps(dict(status='COMPLETE_SERVICE_IDENTITY_CORRECTION_PRE_EXECUTION',prepare_ci=pin(prepare),driver=pin(driver),other_controls_unchanged=True),sort_keys=True))
