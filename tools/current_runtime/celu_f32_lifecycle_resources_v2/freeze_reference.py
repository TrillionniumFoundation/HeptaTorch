#!/usr/bin/env python3
"""Freeze an independent input contract before any new CELU reference observation."""
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path,value):
    with path.open('x') as stream:
        stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')


def module(name):
    path=HERE/(name+'.py')
    spec=importlib.util.spec_from_file_location('celu_supplement_freeze_'+name,path)
    result=importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),result.__dict__)
    return result


def offsets(lines):
    result=[0]
    for line in lines:result.append(result[-1]+len(line))
    return result


def main():
    mapping={name:name for name in ('common.py','gate.py','controls.py','resources.py','source_protocol.py')}
    mapping['reference_only.py']='observe_complete_reference.py'
    rows={}
    for name,original_name in mapping.items():
        actual=(HERE/name).read_bytes();original=(HERE/'templates'/original_name).read_bytes()
        old,new=original.splitlines(keepends=True),actual.splitlines(keepends=True)
        opos,npos=offsets(old),offsets(new)
        changes=[]
        for tag,a,b,c,d in difflib.SequenceMatcher(None,old,new,autojunk=False).get_opcodes():
            if tag!='equal':changes.append(dict(old_start=opos[a],old_end=opos[b],new_start=npos[c],new_end=npos[d],
                old_hex=original[opos[a]:opos[b]].hex(),new_hex=actual[npos[c]:npos[d]].hex()))
        rows[name]=dict(original_repository_path=('tools/current_runtime/gelu_f32_qualification_draft_v1/' if original_name == 'observe_complete_reference.py' else 'tools/current_runtime/gelu_f32_qualification_v1/')+original_name,
            template='templates/'+original_name,original_sha256=sha(original),original_bytes=len(original),
            derived_sha256=sha(actual),derived_bytes=len(actual),changes=changes)
    dump(HERE/'framework-derivation.json',dict(schema='heptatorch.celu-lifecycle-resources.complete-byte-derivation.v1',
        files=rows,old_1612_modified=False,native_execution_performed=False,
        explicit_changes=['GELU graph80/selector65559 to CELU graph79/selector65558',
          'Two approximation modes to exact raw64 alpha1.0/0.5, all43 roles per alpha preserved',
          'Separate negative0.5 lifecycle/resource inputs activate the CELU exponential branch',
          'Reference-only scope is the independent86+4 supplement, not the original1612 matrix',
          'Supplemental whole-dictionary resource result comparison; original predicates retained']))
    common,controls,framework=module('common'),module('controls'),module('framework_controls')
    _,inverse=framework.verify(HERE)
    specs=controls.specifications()
    assert len(specs)==86
    files={str(path.relative_to(HERE)):sha(path.read_bytes()) for path in sorted(HERE.rglob('*'))
           if path.is_file() and not path.is_symlink()}
    contract=dict(schema='heptatorch.celu-lifecycle-resources.reference-inputs.v1',
        lifecycle_cases=86,resource_reference_cases=4,
        lifecycle_specifications_sha256=common.digest(specs),local_inputs=files,shared_sources=common.FIXED,
        alpha_words=[word for _,word in common.ALPHAS],fixture_input_raw_F32_word=0xbf000000,
        original_celu_1612=dict(directory='tools/current_runtime/celu_f32_qualification_v1',
          input_contract_sha256='209f0f21ebf8b17cde0406ca23703ef9047403dad087e3f438fc9bc6a32d89a2'),
        oracle_python='/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/oracle/bin/python',
        oracle_lock='/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/strict-oracle.lock',
        comparison=dict(raw_F32_words_exact=True,NaN_sign_payload_quiet_bit_exact=True,infinity_sign_exact=True,
            zero_sign_exact=True,metadata_exact=True,relative_tolerance=0,absolute_tolerance=0),
        saved_version_refusals=20,saved_free_refusals=10,successful_lifecycle_backwards=92,
        real_forward_OOM_roles=2,real_backward_OOM_roles=2,
        native_executed=False,compiler_executed=False,old_1612_reexecuted=False)
    common.validate_specifications(controls,contract)
    dump(HERE/'reference-input-contract.json',contract)
    print(json.dumps(dict(status='FROZEN_SOURCE_ONLY_BEFORE_REFERENCE',lifecycle_cases=86,resource_roles=4,
        checker_sha256=sha((HERE/'reference_only.py').read_bytes()),
        reference_contract_sha256=sha((HERE/'reference-input-contract.json').read_bytes()),
        local_inputs=len(files),complete_inverse_files=len(inverse['files']),native_executed=False),sort_keys=True))


if __name__=='__main__':main()
