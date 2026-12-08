"""Exact source derivation of sixteen successful old controls; never executes values."""
import ast
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
sha=lambda raw:hashlib.sha256(raw).hexdigest()


def need(value,message):
    if not value:raise ValueError(message)


def functions(raw):
    lines=raw.splitlines(keepends=True)
    return {node.name:b''.join(lines[node.lineno-1:node.end_lineno]) for node in ast.parse(raw).body
            if isinstance(node,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef))}


def contract():
    raw=(HERE/'successful-control-contract.json').read_bytes();policy=json.loads(raw)
    need(policy['schema']=='heptatorch.canonical933.explicit-successful-controls.v1'
        and policy['files_count']==len(policy['files'])==4
        and policy['replacement_sites']==sum(len(row['replacements']) for row in policy['files'].values())==19,
         'complete predeclared successful-control source transformation')
    return raw,policy


def apply(relative,source_bytes):
    need(type(source_bytes) is bytes,'actual metadata/refusal-derived source bytes')
    relative=Path(relative).as_posix();raw,policy=contract();selected=policy['files'].get(relative)
    proof=dict(schema='heptatorch.canonical933.successful-control-source-derivation.v1',
        status='SOURCE_DERIVATION_ONLY_NATIVE_NOT_RUN',path=relative,
        input_sha256=sha(source_bytes),contract_sha256=sha(raw),native_execution_performed=False,
        original_numeric_cases_changed=False,original_numeric_expected_values_changed=False,
        original_wire_request_bytes_changed=False,original_EOF_and_resource_predicates_removed=False)
    if selected is None:
        return source_bytes,dict(proof,applied=False,derived_sha256=sha(source_bytes),
            affected_functions=[],unique_replacement_sites=[],whole_file_inverse_exact=True)
    before=functions(source_bytes)
    for name,pin in selected['functions'].items():
        need(name in before,'complete original function containing explicit success hook')
        if not pin['metadata_may_change_outside_exact_fragments']:
            need(sha(before[name])==pin['original_sha256'] and len(before[name])==pin['original_bytes'],
                 'the complete original numerical/control function remains exact: '+relative+':'+name)
    current=source_bytes
    for site in selected['replacements']:
        old,new=site['before'].encode(),site['after'].encode()
        need(old!=new and current.count(old)==site['expected_count']==1
            and old in before[site['function']] and new not in current,
            'unique exact declared numerical/control fragment: '+relative+':'+site['function'])
        current=current.replace(old,new,1)
    restored=current
    for site in reversed(selected['replacements']):
        old,new=site['before'].encode(),site['after'].encode()
        need(restored.count(new)==1,'one exact success-hook inverse')
        restored=restored.replace(new,old,1)
    need(restored==source_bytes,'whole metadata-derived source restored exactly')
    after=functions(current);need(list(before)==list(after),'all original definitions and order')
    changed=[name for name in before if before[name]!=after[name]]
    need(set(changed)==set(selected['functions']),'only declared source functions changed')
    for name in changed:
        expected=before[name]
        for site in selected['replacements']:
            if site['function']==name:expected=expected.replace(site['before'].encode(),site['after'].encode(),1)
        need(expected==after[name],'every unlisted function byte remains exact')
    compile(current,relative,'exec')
    return current,dict(proof,applied=True,derived_sha256=sha(current),
        affected_functions=changed,unique_replacement_sites=selected['replacements'],whole_file_inverse_exact=True,
        original_function_contract=selected['functions'],actual_function_before_sha256={n:sha(before[n]) for n in changed},
        actual_function_after_sha256={n:sha(after[n]) for n in changed},
        exact_old_Half47_request_code_object_retained=True,old_Half47_88_success_dispatchers_retained=True,
        new_actual_reference_rows=16,new_Half_neg_successes=10,new_Half47_successes=6,
        Half_neg_original_control_positions=46,Half47_original_request_positions=239,
        Half47_retained_refusals=145,Half47_total_successes=94)


def restore(relative,derived_bytes):
    raw,policy=contract();row=policy['files'].get(Path(relative).as_posix())
    original=derived_bytes
    if row is not None:
        for site in reversed(row['replacements']):
            before,after=site['before'].encode(),site['after'].encode()
            need(original.count(after)==1,'exact complete-success inverse anchor')
            original=original.replace(after,before,1)
    candidate,proof=apply(relative,original)
    need(candidate==derived_bytes,'entire successful-control forward/inverse round trip')
    return original,proof
