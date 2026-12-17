#!/usr/bin/env python3
"""Admit the complete new variant images through both unchanged profile readers."""
from pathlib import Path
import hashlib
import importlib.util
import json

ROOT=Path(__file__).resolve().parent
OLD=ROOT/'generator131-variants-v3'
OUT=ROOT/'generator131-profiles-admitted-v1'
OUT.mkdir(exist_ok=False)
def ident(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,data):
    raw=(json.dumps(data,sort_keys=True,indent=2)+'\n').encode();path.write_bytes(raw);return ident(raw)
producer=ROOT/'repo/tools/current_runtime/generator131_image16_v1/build_variants.py'
original=producer.read_bytes()
a=b'heptatorch.original35.complete-source-bound-family-profile-set.v1'
b=b'heptatorch.family-watchpoint.profile-bundle.v1'
assert original.count(a)==1 and b not in original
corrected=original.replace(a,b,1)
assert corrected.replace(b,a,1)==original
(producer.parent/'build.py').write_bytes(corrected)
save(producer.parent/'profile-format-inverse.json',dict(schema='heptatorch.generator131-image16.profile-format-correction.v1',
    original=ident(original),corrected=ident(corrected),original_schema=a.decode(),replacement_schema=b.decode(),
    complete_source_byte_inverse=True,occurrences=1,native_processes_reexecuted=0,
    all_original_numerical_and_exit_assertions_unchanged=True))
prepared=json.loads((OLD/'preparation.json').read_bytes())
assert prepared['status']=='PASS_NATIVE_VARIANTS_AND_ORIGINAL_ABI_CONTRACT_ONLY'
assert ident(original)=={k:prepared['inputs'][str(producer)][k] for k in ('bytes','sha256')}
raw=(OLD/'profiles.json').read_bytes()
assert ident(raw)==prepared['profile_bundle']
bundle=json.loads(raw)
assert bundle['schema']==a.decode() and len(bundle['profiles'])==3
bundle['schema']=b.decode()
inverse=dict(bundle);inverse['schema']=a.decode()
assert (json.dumps(inverse,sort_keys=True,indent=2)+'\n').encode()==raw
index={r['native_sha256']:r for r in bundle['profiles']}
base=json.loads((OLD/'base-entry-abi.json').read_bytes())
assert set(index)=={base['native']['sha256']}|{v['native']['sha256'] for v in prepared['variants'].values()}
proofs={base['native']['sha256']:('base-entry-abi.json',ROOT/'base-originals/cold-a-v1/native/heptatorch')}
proofs.update({v['native']['sha256']:(name+'-binding.json',OLD/('step-probe' if name=='probe' else 'reordered-service'))
               for name,v in prepared['variants'].items()})
for digest,(filename,image) in proofs.items():
    proof_raw=(OLD/filename).read_bytes();proof=json.loads(proof_raw);profile=index[digest]
    assert ident(image.read_bytes())==proof['native']==dict(bytes=profile['native_bytes'],sha256=digest)
    assert profile['complete_object_relocation_binding']==dict(objects=proof['objects_count'],
        relocations=proof['relocations_recomputed'],report_sha256=ident(proof_raw)['sha256'])
    assert profile['entry_address']==proof['entry']['address']
    assert profile['expected_return_address']==proof['entry_calls'][0]['return_address']
    assert profile['argument_convention']==proof['packed_abi']
readers=[]
for name,pin,method in [('family_watchpoint.py','82281a62b19b422e3b3b55a4e4634741cb7bbf1193274a1cd91590389bcecc2d','admitted_profiles'),
                        ('family_observation.py','e111aaffbe5df4060ab6330ee0f65aad9531015bdeb956f1e15526e68e5516c0','profiles')]:
    path=ROOT/'monitor-support'/name;src=path.read_bytes()
    assert ident(src)['sha256']==pin
    spec=importlib.util.spec_from_file_location(name[:-3],path);module=importlib.util.module_from_spec(spec)
    exec(compile(src,str(path),'exec'),module.__dict__)
    assert getattr(module,method)(bundle)==index
    readers.append(dict(path=str(path),**ident(src),method=method,complete_three_image_population=True))
profile_identity=save(OUT/'profiles.json',bundle)
report=dict(schema='heptatorch.generator131-image16.profile-readers-admission.v1',
    status='PASS_BOTH_UNCHANGED_READERS_COMPLETE_THREE_IMAGES',original_bundle=ident(raw),
    admitted_bundle=profile_identity,original_schema=a.decode(),replacement_schema=b.decode(),
    complete_json_byte_inverse=True,readers=readers,native_images=list(index),native_processes_reexecuted=0,
    original131_qualification=False,original35_qualification=False)
save(OUT/'report.json',report)
print(json.dumps(report,sort_keys=True))
