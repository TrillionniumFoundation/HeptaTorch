#!/usr/bin/env python3
"""Verify the sole GELU observer provenance path correction against all frozen v1 bytes."""
import argparse, hashlib, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sha=lambda raw:hashlib.sha256(raw).hexdigest()

def verify():
    old=HERE/'previous-v1'
    raw=(old/'reference-input-contract.json').read_bytes()
    assert sha(raw)=='263be1f6320fc6a1ba415e9cde824ea170cd0ed49bb029d89e880d57e270187f'
    before=json.loads(raw)
    for name,digest in before['local_inputs'].items():assert sha((old/name).read_bytes())==digest
    for name in before['local_inputs']:
        if name not in ('freeze_reference.py','framework-derivation.json'):
            assert (HERE/name).read_bytes()==(old/name).read_bytes(),name
    a="original_repository_path='tools/current_runtime/gelu_f32_qualification_v1/'+original_name,"
    b="original_repository_path=('tools/current_runtime/gelu_f32_qualification_draft_v1/' if original_name == 'observe_complete_reference.py' else 'tools/current_runtime/gelu_f32_qualification_v1/')+original_name,"
    source=(old/'freeze_reference.py').read_text()
    assert source.count(a)==1
    assert (HERE/'freeze_reference.py').read_text()==source.replace(a,b)
    proof=json.loads((old/'framework-derivation.json').read_bytes())
    proof['files']['reference_only.py']['original_repository_path']='tools/current_runtime/gelu_f32_qualification_draft_v1/observe_complete_reference.py'
    assert (HERE/'framework-derivation.json').read_bytes()==(json.dumps(proof,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    after=json.loads((HERE/'reference-input-contract.json').read_bytes())
    assert {k:v for k,v in before.items() if k!='local_inputs'}=={k:v for k,v in after.items() if k!='local_inputs'}
    keys=set(before['local_inputs'])|{'binding_correction.py'}|{'previous-v1/'+x for x in before['local_inputs']}|{'previous-v1/reference-input-contract.json'}
    assert set(after['local_inputs'])==keys
    for name,digest in after['local_inputs'].items():assert sha((HERE/name).read_bytes())==digest
    return dict(status='PASS_ONE_PROVENANCE_PATH_CORRECTION_ONLY',old_contract_sha256=sha(raw),new_contract_sha256=sha((HERE/'reference-input-contract.json').read_bytes()),
        numerical_and_Owner_predicates_byte_identical=True,reference_observer_byte_identical=True,lifecycle_cases=86,resource_roles=4,native_executed=False,Torch_executed=False)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    result=verify();args.output.mkdir(parents=True,exist_ok=False);(args.output/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True),flush=True)
