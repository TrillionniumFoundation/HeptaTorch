"""Exact source derivation for four explicit outcomes in the original19 controls."""
import ast
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
CONTRACT_PATH=ROOT/'tests/f64_half_controls/source-contract.json'
CONTRACT_SHA256='6b69f68c6ce6d99ee945738ec5b80ade0cdd11d32ebc545d3aeb4f42ca4a0258'
sha=lambda raw:hashlib.sha256(raw).hexdigest()


def need(value,message):
    if not value:raise ValueError(message)


def functions(raw):
    lines=raw.splitlines(keepends=True)
    return {node.name:b''.join(lines[node.lineno-1:node.end_lineno]) for node in ast.parse(raw).body
        if isinstance(node,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef))}


def contract():
    raw=CONTRACT_PATH.read_bytes();value=json.loads(raw)
    need(sha(raw)==CONTRACT_SHA256
        and value['schema']=='heptatorch.canonical933.f64-half-control-source-contract.v1'
        and set(value['files'])=={'tests/f64_view/native.py','tests/f64_view/run.py'}
        and value['replacement_sites']==sum(len(item['replacements']) for item in value['files'].values())==10
        and value['original_F64_cases']==1124 and value['original_native_sessions']==1175
        and value['original_control_positions']==19
        and value['packet_census']==dict(frames=94,owner_reads=81,mapping_reads=4),
        'complete predeclared control successor source and physical denominator')
    for name,row in value['runtime_inputs'].items():
        body=(CONTRACT_PATH.parent/name).read_bytes()
        need(len(body)==row['bytes'] and sha(body)==row['sha256'],'complete declared control helper: '+name)
    return raw,value


def apply(relative,source_bytes):
    need(type(source_bytes) is bytes,'complete actual metadata-derived source bytes')
    relative=Path(relative).as_posix();raw,policy=contract();row=policy['files'].get(relative)
    proof=dict(schema='heptatorch.canonical933.f64-half-control-source-derivation.v1',
        path=relative,status='SOURCE_DERIVATION_ONLY_NATIVE_NOT_RUN',input_sha256=sha(source_bytes),
        contract_sha256=sha(raw),native_execution_performed=False,
        original_numeric_cases_changed=False,original_numeric_expected_values_changed=False,
        original_wire_requests_changed=False,original_reference_matrices_trimmed=False)
    if row is None:
        return source_bytes,dict(proof,applied=False,derived_sha256=sha(source_bytes),
            unique_replacement_sites=[],affected_functions=[],whole_file_inverse_exact=True)
    before=functions(source_bytes)
    for name,pin in row['functions'].items():
        need(name in before,'complete declared original control/reference function')
        if not pin['metadata_may_change_outside_exact_fragments']:
            need(len(before[name])==pin['original_bytes'] and sha(before[name])==pin['original_sha256'],
                'entire original19 packet-control recipe remains exact before the declared replacements')
    current=source_bytes
    for site in row['replacements']:
        old,new=site['before'].encode(),site['after'].encode()
        need(current.count(old)==site['expected_count']==1 and old in before[site['function']]
            and new not in current,'unique declared original control or reference-binding fragment')
        current=current.replace(old,new,1)
    restored=current
    for site in reversed(row['replacements']):
        old,new=site['before'].encode(),site['after'].encode()
        need(restored.count(new)==1,'one exact whole-source successor inverse anchor')
        restored=restored.replace(new,old,1)
    need(restored==source_bytes,'every original metadata-derived byte is restored exactly')
    after=functions(current)
    need(list(before)==list(after),'all original definitions and ordering retained')
    changed=[name for name in before if before[name]!=after[name]]
    need(set(changed)==set(row['functions']),'only the four declared recipe/reference functions change')
    for name in changed:
        wanted=before[name]
        for site in row['replacements']:
            if site['function']==name:wanted=wanted.replace(site['before'].encode(),site['after'].encode(),1)
        need(wanted==after[name],'all unlisted function bytes remain exact')
    compile(current,relative,'exec')
    return current,dict(proof,applied=True,derived_sha256=sha(current),
        unique_replacement_sites=row['replacements'],affected_functions=changed,
        actual_function_before_sha256={name:sha(before[name]) for name in changed},
        actual_function_after_sha256={name:sha(after[name]) for name in changed},
        whole_file_inverse_exact=True,original_function_contract=row['functions'],
        original_control_positions=19,retained_original_refusals=15,
        registered_conv_dtype_refusals=2,explicit_successful_Half_views=2,
        original19_refusals_all_passed=False,original1124_cases_preserved=True,
        full_project_status='HOLD')


def restore(relative,derived_bytes):
    _,policy=contract();row=policy['files'].get(Path(relative).as_posix())
    previous=derived_bytes
    if row is not None:
        for site in reversed(row['replacements']):
            old,new=site['before'].encode(),site['after'].encode()
            need(previous.count(new)==1,'one exact complete inverse control fragment')
            previous=previous.replace(new,old,1)
    current,proof=apply(relative,previous)
    need(current==derived_bytes,'whole source successor forward/inverse round trip')
    return previous,proof
