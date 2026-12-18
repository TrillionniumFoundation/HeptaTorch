#!/usr/bin/env python3
"""Propagate the explicit control-order source lock into a fresh cold profile."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
OLD=Path('/tmp/heptatorch-factory3485-final-cold-c10d-v1/repository/tools/current_runtime/portable_f64_factory3485_final_cold_v1')
SOURCE=Path('/dev/shm/heptatorch-final3485-control-order-c10d-v1/repository/tools/current_runtime/portable_f64_factory3485_final_source_v2')
A7=Path('/workspace/scratch/c10d27f434b9/heptatorch-factory3485-source-c10d-v2/fixed-a7-cold')
OUT=ROOT/'repository/tools/current_runtime/portable_f64_factory3485_final_cold_v2'
OLD_LOCK='1e55a8f510f6f09f2124fb134075b34c49f082549c459a832ef4f70cd2200d0c'
OLD_SOURCE_LOCK='0f67fce8f1a53ed69eeed9e745cb9ade2789508ef473bd267870a78ba66028e7'
NEW_SOURCE_LOCK='be8e84b8f751c0b5cd89f71a2404c122fd939b345c264987bd98c9246b014c31'


def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(value,message):
    if not value:raise AssertionError(message)
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
    return m
def save(path,value):
    raw=value if type(value) is bytes else encoded(value);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    path.chmod(0o644);need(path.read_bytes()==raw,'complete new file')


def main():
    need(not OUT.exists(),'fresh complete cold source directory')
    lockraw=(OLD/'inputs.json').read_bytes();need(pin(lockraw)['sha256']==OLD_LOCK,'complete original cold consumer lock')
    oldlock=json.loads(lockraw);oldfiles={n:(OLD/n).read_bytes() for n in oldlock['files']}
    for name,raw in oldfiles.items():need(pin(raw)==oldlock['files'][name],'every entire original cold source')
    need(pin((SOURCE/'inputs.json').read_bytes())['sha256']==NEW_SOURCE_LOCK,'complete new source consumer lock')
    current=load(SOURCE/'common.py','_ordered_cold_source_common')
    need(current.PROFILE=='SOURCE_DERIVED3485_FINAL_FE_AND_ARGUMENT_ORDERED_CONTROLS_SOURCE_ONLY','explicit source predecessor')
    OUT.mkdir(parents=True)
    for name,raw in oldfiles.items():
        if name.startswith('basis-factory-cold/'):save(OUT/name,raw)
    oldD=load(OLD/'derivation.py','_ordered_cold_previous_derivations')
    transform=oldD.basis().basis().transform
    delta={}
    d,delta['derivation.py']=transform(oldfiles['derivation.py'],[(OLD_SOURCE_LOCK,NEW_SOURCE_LOCK,1)])
    save(OUT/'derivation.py',d)
    D=load(OUT/'derivation.py','_ordered_cold_current_derivations')
    need(oldD.basis().basis().definitions(d)==oldD.basis().basis().definitions(oldfiles['derivation.py']),
         'all complete source and artifact derivation functions unchanged')
    custody,proof=D.derive_custody((A7/'custody.py').read_bytes())
    delta_custody,custody_delta=transform(oldfiles['custody.py'],[(OLD_SOURCE_LOCK,NEW_SOURCE_LOCK,1)])
    need(custody==delta_custody,'actual complete custody chain equals explicit single lock propagation')
    delta['custody.py']=custody_delta;save(OUT/'custody.py',custody);save(OUT/'custody-inverse.json',proof)
    old_custody_sha=pin(oldfiles['custody.py'])['sha256'];new_custody_sha=pin(custody)['sha256']
    old_common={'bytes':7286,'sha256':'d6849fc78b0bce9861a4ac09863f208acc8a4745580eb8ad2d17de1401c236ec'}
    new_common=pin((SOURCE/'common.py').read_bytes())
    replacements={
        'build.py':[(old_custody_sha,new_custody_sha,1),(repr(old_common),repr(new_common),1),
                    ('SOURCE_DERIVED3485_FINAL_FE_AND_ARGUMENT_SOURCE_ONLY',current.PROFILE,1)],
        'binding.py':[(old_custody_sha,new_custody_sha,1)]}
    original_proofs=json.loads(oldfiles['producer-inverses.json'])
    newproofs=json.loads(oldfiles['producer-inverses.json'])
    for name,edits in replacements.items():
        raw,change=transform(oldfiles[name],edits);delta[name]=change;save(OUT/name,raw)
        inherited=original_proofs['files'][name]['inverse']
        all_edits=inherited['stages']+change['stages']
        rebuilt,whole=transform((OUT/'basis-factory-cold'/name).read_bytes(),
            [(s['before'],s['after'],s['count']) for s in all_edits])
        need(rebuilt==raw and whole['stages']==all_edits,'entire original factory-to-current source inverse recomputed')
        newproofs['files'][name]['inverse']=whole
        before,after=oldD.basis().basis().definitions(oldfiles[name]),oldD.basis().basis().definitions(raw)
        changed={n for n in before if before[n]!=after[n]}
        need(changed==({'source_check'} if name=='build.py' else set()),'only source profile comparison changes function body')
    save(OUT/'producer-inverses.json',newproofs)
    lock=dict(oldlock,successor_source_lock_sha256=NEW_SOURCE_LOCK,
        files={name:pin((OUT/name).read_bytes()) for name in sorted(oldlock['files'])})
    save(OUT/'inputs.json',lock)
    K=load(OUT/'custody.py','_ordered_cold_full_custody')
    expected=pin((OUT/'inputs.json').read_bytes())['sha256']
    consumers=K.bootstrap(OUT,expected)
    outer=D.verify_outer(K,OUT)
    B=load(OUT/'build.py','_ordered_cold_build')
    reader=load(OUT/'binding.py','_ordered_cold_binding')
    need(B.custody().SUCCESSOR_SOURCE_LOCK==NEW_SOURCE_LOCK and reader.custody().SUCCESSOR_SOURCE_LOCK==NEW_SOURCE_LOCK,
         'both current readers bind new complete source lock')
    original_builder=Path('/tmp/heptatorch-factory3485-final-cold-c10d-v1/original-builder.py').read_bytes()
    backend,backend_proof=D.derive_backend(original_builder,(A7/'builder_adapter.py').read_bytes())
    old_backend,old_backend_proof=oldD.derive_backend(original_builder,(A7/'builder_adapter.py').read_bytes())
    need(backend==old_backend and encoded(backend_proof)==encoded(old_backend_proof),'all original stages, budgets, process and artifact gates identical')
    artifact,artifact_proof=D.derive_artifact_reader((A7/'binding.py').read_bytes())
    old_artifact,old_artifact_proof=oldD.derive_artifact_reader((A7/'binding.py').read_bytes())
    need(artifact==old_artifact and encoded(artifact_proof)==encoded(old_artifact_proof),'entire artifact-only reader unchanged')
    need(set(p.relative_to(OUT).as_posix() for p in OUT.rglob('*') if p.is_file())==set(lock['files'])|{'inputs.json'},'complete15 cold closure')
    for path in OUT.rglob('*.py'):ast.parse(path.read_bytes(),filename=str(path))
    report=dict(status='PASS_ORDERED_SOURCE_LOCK_COLD_PROPAGATION_SOURCE_ONLY',
        old_consumer_lock=pin(lockraw),new_consumer_lock=pin((OUT/'inputs.json').read_bytes()),
        new_source_lock=pin((SOURCE/'inputs.json').read_bytes()),complete_v1_to_v2_source_inverses=delta,
        complete_original_factory_outer_inverses=outer,consumer_inputs=consumers,
        unchanged_complete_backend=pin(backend),unchanged_artifact_only_reader=pin(artifact),
        compiler_or_native_or_Torch_executed=False,actual_final_source_replay_pending=True,
        original21_to20_GiB_floor_unchanged=True,all_original120_1200_1200_1800_limits_unchanged=True)
    save(ROOT/'generation.json',report)
    print(json.dumps(dict(status=report['status'],new_lock=report['new_consumer_lock'],
        build=pin((OUT/'build.py').read_bytes()),binding=pin((OUT/'binding.py').read_bytes()),custody=pin(custody)),sort_keys=True))


if __name__=='__main__':main()
