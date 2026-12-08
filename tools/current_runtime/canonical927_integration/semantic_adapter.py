"""Compose explicit refusal and success successors after current build metadata.

apply(relative, bytes) returns bytes and a complete source-only proof.
restore(relative, bytes) returns exactly the metadata-derived predecessor bytes.
The caller must then apply its own metadata inverse to obtain canonical800.
No numeric observation, expected result, packet, report or oracle data is ever
fed through these source transformations.
"""
import hashlib
import importlib.util
from pathlib import Path

HERE=Path(__file__).resolve().parent
sha=lambda raw:hashlib.sha256(raw).hexdigest()


def load(name):
    path=HERE/(name+'.py');spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def apply(relative,source_bytes):
    refusal=load('semantic_successors');success=load('semantic_successful_controls')
    middle,old_proof=refusal.apply(relative,source_bytes)
    current,new_proof=success.apply(relative,middle)
    return current,dict(schema='heptatorch.canonical933.composed-semantic-source.v1',
        status='SOURCE_DERIVATION_ONLY_NATIVE_NOT_RUN',path=Path(relative).as_posix(),
        applied=old_proof['applied'] or new_proof['applied'],input_sha256=sha(source_bytes),
        refusal_intermediate_sha256=sha(middle),derived_sha256=sha(current),
        refusal_successor=old_proof,numerical_successor=new_proof,
        whole_file_inverse_exact=old_proof['whole_file_inverse_exact'] and new_proof['whole_file_inverse_exact'],
        native_execution_performed=False,original_numeric_cases_changed=False,
        original_numeric_expected_values_changed=False,original_wire_requests_changed=False,
        additional_reference_rows=16,full_project_status='HOLD')


def restore(relative,derived_bytes):
    refusal=load('semantic_successors');success=load('semantic_successful_controls')
    middle,_=success.restore(relative,derived_bytes)
    _,policy=refusal.contract();row=policy['files'].get(Path(relative).as_posix());original=middle
    if row is not None:
        for site in reversed(row['replacements']):
            before,after=site['before'].encode(),site['after'].encode()
            if original.count(after)!=1:raise ValueError('exact refusal-successor inverse anchor')
            original=original.replace(after,before,1)
    current,proof=apply(relative,original)
    if current!=derived_bytes:raise ValueError('whole metadata-derived source inverse failed')
    return original,proof
