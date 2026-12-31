#!/usr/bin/env python3
"""Correct the complete copy/fixed PROFILE binding without changing its comparisons."""
import ast, hashlib, json, shutil
from pathlib import Path
R=Path(__file__).parent;A=R/'integration-v4';B=R/'integration-v5'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
assert not B.exists();shutil.copytree(A,B)
def change(name,pairs=None,value=None):
    original=(A/'install'/name).read_bytes();s=original;steps=[]
    if value is not None:
        pairs=[('exact complete metadata replacement',original.decode(),value.decode())]
    for label,old,new in pairs:
        old=old.encode();new=new.encode();assert s.count(old)==1,label
        at=s.index(old);after=s[:at]+new+s[at+len(old):]
        assert after[:at]+old+after[at+len(new):]==s
        steps.append(dict(label=label,offset=at,removed=old.decode(),inserted=new.decode(),before=pin(s),after=pin(after)));s=after
    (B/'install'/name).write_bytes(s)
    proof=enc(dict(schema='heptatorch.owner-v9.capacity-v2.complete-control-inverse.v1',target=name,before=dict(**pin(original),whole_utf8=original.decode()),after=dict(**pin(s),whole_utf8=s.decode()),steps=steps,whole_forward_equal=True,whole_inverse_equal=True))
    filename=Path(name).name+'.PROFILE_BINDING_INVERSE.json'
    (B/'inverses'/filename).write_bytes(proof);(B/'install/tests/current110_owner_capacity/inverses'/filename).write_bytes(proof)
    return s
T='tools/current_runtime/current110_owner_capacity';F='tests/current110_owner_capacity/COPY_FIXED_FROZEN_INPUTS.json'
C=json.loads((A/'CI_COMPONENTS.json').read_bytes());oldf=(A/'install'/F).read_bytes()
f=json.loads(oldf);profile=(B/'install/tools/current_runtime/current110_owner_capacity/EXPECTED_PROFILE.json').read_bytes()
assert pin(profile)==C['profile']
f['canonical_profile']=dict(**pin(profile),git_blob_sha1=git(profile));newf=change(F,value=enc(f))
cp=change(T+'_copy_fixed.py',[('entire complete original112/208 input identity','FROZEN_IDENTITY = '+repr(pin(oldf)),'FROZEN_IDENTITY = '+repr(pin(newf)))])
driver=change(T+'_ci.py',[
 ('exact complete original112/208 controller pin','COPY_FIXED_PIN = '+repr((C['copy_fixed']['bytes'],C['copy_fixed']['sha256'])),'COPY_FIXED_PIN = '+repr((len(cp),pin(cp)['sha256']))),
 ('exact complete original112/208 frozen input pin','COPY_FIXED_INPUTS_PIN = '+repr((C['copy_fixed_inputs']['bytes'],C['copy_fixed_inputs']['sha256'])),'COPY_FIXED_INPUTS_PIN = '+repr((len(newf),pin(newf)['sha256'])))])
C.update(copy_fixed=pin(cp),copy_fixed_inputs=pin(newf),ci=pin(driver));(B/'CI_COMPONENTS.json').write_bytes(enc(C))
D=json.loads((B/'DERIVED_COMPONENTS.json').read_bytes());D.update(copy_fixed=pin(cp),copy_fixed_inputs=pin(newf));(B/'DERIVED_COMPONENTS.json').write_bytes(enc(D))
for p in (B/'install').rglob('*.py'):ast.parse(p.read_bytes(),filename=str(p))
assets={p.relative_to(B/'install').as_posix():pin(p.read_bytes())for p in sorted((B/'install').rglob('*'))if p.is_file()and p.name!='CONTROL_ASSETS.json'}
manifest=dict(schema='heptatorch.owner-v9.capacity-v2.installed-controls.v1',files=assets,components=C,source_composition_actual_only=True,new_native_result=None,new_machine_result=None,new_application_results=None)
(B/'install/tests/current110_owner_capacity/CONTROL_ASSETS.json').write_bytes(enc(manifest))
print(json.dumps(dict(status='COMPLETE_PROFILE_BINDING_CORRECTION_PRE_EXECUTION',changed=3,source=pin(profile),copy_fixed=pin(cp),frozen=pin(newf),driver=pin(driver),other_original_inputs_equal=True),sort_keys=True))

