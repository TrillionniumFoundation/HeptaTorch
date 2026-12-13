"""Explicit94/145 terminal partition with a full inverse to the original88/151 checks."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import textwrap

HERE=Path(__file__).resolve().parent
sha=lambda raw:hashlib.sha256(raw).hexdigest()

def require(value,message):
    if not value:raise ValueError(message)

def verify(root,inputs):
    this=inputs.bind(Path(__file__).resolve())
    proof=json.loads(inputs.bind(HERE/'half47-terminal-derivation.json'))
    root=Path(root).resolve(strict=True)
    actual=inputs.bind(root/proof['donor_path'])
    if sha(actual)==proof['donor_file_sha256']:
        raw=actual
        donor_inverse=dict(schema='heptatorch.canonical933.unchanged-terminal-donor.v1',
            actual_source_sha256=sha(actual),original_sha256=sha(raw),
            whole_file_inverse_exact=True,native_execution_performed=False,
            historical_PASS_transferred=False,stages=0)
    else:
        path=root/'tools/current_runtime/canonical933_admission/runtime.py';inputs.bind(path)
        spec=importlib.util.spec_from_file_location('half47_terminal_original_donor_admission',path)
        admission=importlib.util.module_from_spec(spec);spec.loader.exec_module(admission)
        raw,donor_inverse=admission.restore_observer(proof['donor_path'],actual,inputs.bind)
        require(donor_inverse['whole_file_inverse_exact'] is True
            and donor_inverse['native_execution_performed'] is False,
            'complete actual donor metadata inverse with no inherited numeric qualification')
    require(sha(raw)==proof['donor_file_sha256'],'complete original terminal donor after explicit metadata restoration')
    cls=next(n for n in ast.parse(raw).body if isinstance(n,ast.ClassDef) and n.name=='Successor')
    outer=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='wrap_entry')
    node=next(n for n in outer.body if isinstance(n,ast.FunctionDef) and n.name=='execute')
    original=b''.join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
    actual_cls=next(n for n in ast.parse(actual).body if isinstance(n,ast.ClassDef) and n.name=='Successor')
    actual_outer=next(n for n in actual_cls.body if isinstance(n,ast.FunctionDef) and n.name=='wrap_entry')
    actual_node=next(n for n in actual_outer.body if isinstance(n,ast.FunctionDef) and n.name=='execute')
    actual_terminal=b''.join(actual.splitlines(keepends=True)[actual_node.lineno-1:actual_node.end_lineno])
    require(actual_terminal==original,'actual current predecessor terminal predicates remain byte-identical')
    node=next(n for n in ast.parse(this).body if isinstance(n,ast.FunctionDef) and n.name=='terminal')
    current=b''.join(this.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
    require(sha(original)==proof['donor_nested_function_sha256']
        and sha(current)==proof['derived_terminal_sha256'],'actual whole predecessor and successor terminal function identity')
    restored=current
    for site in reversed(proof['unique_replacements']):
        before,after=site['before'].encode(),site['after'].encode()
        require(restored.count(after)==site['count'],'exact terminal inverse site count')
        restored=restored.replace(after,before)
    require(sha(restored)==proof['dedented_template_sha256']
        and textwrap.indent(restored.decode(),'        ').encode()==original,
        'every original terminal predicate restored, including original Bool and private3 failures')
    return dict(proof,actual_donor_source_inverse=donor_inverse,actual_donor_file_sha256=sha(actual))

def terminal(driver,cloned,previous,semantic,accepted_mul,accepted_neg,accepted_addsub,accepted_fe,accepted_div,accepted_semantic):
    require(not driver.operations and not any((accepted_mul,accepted_neg,accepted_addsub,accepted_fe,accepted_div,accepted_semantic)),
        'fresh complete239 entry driver and all five successor logs')
    details=cloned(driver)
    require(details['actual_refusals']==len(driver.operations)==239
        and accepted_mul==previous.multiplication.proof['labels'] and accepted_neg==previous.negation.proof['labels']
        and accepted_addsub==previous.addsub.proof['single_command_labels']
        and accepted_fe==previous.addsub.proof['same_frame_FE_labels'] and accepted_div==previous.proof['labels']
        and accepted_semantic==semantic.labels,
        'all239 original requests, original88 arithmetic successes and explicit six new successes execute in exact original order')
    successful=[row for row in driver.operations if row['expected_status']==0]
    retained=[row for row in driver.operations if row['expected_status']!=0]
    domains=((previous.multiplication.rows,accepted_mul),(previous.negation.rows,accepted_neg),
        (previous.addsub.rows,accepted_addsub),(previous.addsub.fe_rows,accepted_fe),(previous.rows,accepted_div),(semantic.rows,accepted_semantic))
    require(len(successful)==94 and len(retained)==145
        and all([row['label'] for row in successful if row['label'] in domain]==labels for domain,labels in domains)
        and [row['label'] for row in successful if row['label'] in previous.addsub.rows or row['label'] in previous.addsub.fe_rows]==previous.addsub.proof['labels']
        and all(row['actual_status']==row['expected_status'] for row in driver.operations),
        'exact145 refusals plus22/2/40/2/22 prior successes and2sqrt/4view successes with no unmatched request')
    for labels in (previous.addsub.proof['retained_actual_Bool_error_labels'],previous.addsub.proof['retained_private3_protocol_refusal_labels']):
        actual=[row for row in retained if row['label'] in labels]
        require([row['label'] for row in actual]==labels and all(row['expected_status']==row['actual_status']==7 for row in actual),
            'all four actual Bool subtraction errors and eight private3 add/sub refusals stay intact')
    private_div=[f'half-binary-{side}-{half}-3-4' for half in (5,6) for side in ('left','right')]
    actual=[row for row in retained if row['label'] in private_div]
    require([row['label'] for row in actual]==private_div and all(row['actual_status']==row['expected_status']==7 for row in actual),
        'all four original private3 division requests remain explicit refusals')
    require(sum(previous.addsub.operations[label]==1 for label in accepted_addsub)==22
        and sum(previous.addsub.operations[label]==2 for label in accepted_addsub)==18,'unchanged actual add/sub partition')
    return dict(details,actual_refusals=145,actual_successful_multiplications=22,
        actual_successful_negations=2,actual_successful_additions=24,actual_successful_subtractions=18,
        actual_successful_addsub=42,actual_successful_single_command_addsub=40,actual_successful_FE_addsub=2,
        actual_successful_divisions=22,original_entry_requests=239,
        multiplication_successor=previous.multiplication.proof,negation_successor=previous.negation.proof,
        addsub_successor=previous.addsub.proof,division_successor=previous.proof,
        actual_successful_sqrts=2,actual_successful_views=4,actual_new_semantic_successors=6,
        semantic_successor=semantic.proof)


# Explicit successor. The complete original terminal above is retained unchanged.
def dense_terminal(driver,cloned,previous,semantic,accepted_mul,accepted_neg,accepted_addsub,accepted_fe,accepted_div,accepted_semantic,dense):
    require(not driver.operations and not any((accepted_mul,accepted_neg,accepted_addsub,accepted_fe,accepted_div,accepted_semantic,dense.accepted)),
        'fresh complete239 entry driver and all five successor logs')
    details=cloned(driver)
    require(details['actual_refusals']==len(driver.operations)==239
        and accepted_mul==previous.multiplication.proof['labels'] and accepted_neg==previous.negation.proof['labels']
        and accepted_addsub==previous.addsub.proof['single_command_labels']
        and accepted_fe==previous.addsub.proof['same_frame_FE_labels'] and accepted_div==previous.proof['labels']
        and accepted_semantic==semantic.labels and dense.accepted==dense.labels,
        'all239 original requests, original88 arithmetic successes and explicit six new successes execute in exact original order')
    successful=[row for row in driver.operations if row['expected_status']==0]
    retained=[row for row in driver.operations if row['expected_status']!=0]
    domains=((previous.multiplication.rows,accepted_mul),(previous.negation.rows,accepted_neg),
        (previous.addsub.rows,accepted_addsub),(previous.addsub.fe_rows,accepted_fe),(previous.rows,accepted_div),(semantic.rows,accepted_semantic),(dense.rows,dense.accepted))
    require(len(successful)==96 and len(retained)==143
        and all([row['label'] for row in successful if row['label'] in domain]==labels for domain,labels in domains)
        and [row['label'] for row in successful if row['label'] in previous.addsub.rows or row['label'] in previous.addsub.fe_rows]==previous.addsub.proof['labels']
        and all(row['actual_status']==row['expected_status'] for row in driver.operations),
        'exact143 refusals plus22/2/40/2/22 prior successes,2sqrt/4view and2detach successes; all239 requests')
    for labels in (previous.addsub.proof['retained_actual_Bool_error_labels'],previous.addsub.proof['retained_private3_protocol_refusal_labels']):
        actual=[row for row in retained if row['label'] in labels]
        require([row['label'] for row in actual]==labels and all(row['expected_status']==row['actual_status']==7 for row in actual),
            'all four actual Bool subtraction errors and eight private3 add/sub refusals stay intact')
    private_div=[f'half-binary-{side}-{half}-3-4' for half in (5,6) for side in ('left','right')]
    actual=[row for row in retained if row['label'] in private_div]
    require([row['label'] for row in actual]==private_div and all(row['actual_status']==row['expected_status']==7 for row in actual),
        'all four original private3 division requests remain explicit refusals')
    require(sum(previous.addsub.operations[label]==1 for label in accepted_addsub)==22
        and sum(previous.addsub.operations[label]==2 for label in accepted_addsub)==18,'unchanged actual add/sub partition')
    lifecycle=[dense.lifecycle(driver,dense.rows[label]) for label in dense.labels]
    require(len(lifecycle)==2 and len(driver.operations)==239,'two independent lifetimes leave original239 census unchanged')
    return dict(details,actual_refusals=143,actual_successful_multiplications=22,
        actual_successful_negations=2,actual_successful_additions=24,actual_successful_subtractions=18,
        actual_successful_addsub=42,actual_successful_single_command_addsub=40,actual_successful_FE_addsub=2,
        actual_successful_divisions=22,original_entry_requests=239,
        multiplication_successor=previous.multiplication.proof,negation_successor=previous.negation.proof,
        addsub_successor=previous.addsub.proof,division_successor=previous.proof,
        actual_successful_sqrts=2,actual_successful_views=4,actual_new_semantic_successors=6,
        semantic_successor=semantic.proof,actual_successful_detaches=2,
        explicit_dense_detach_successor=dense.proof,dense_detach_lifecycle=lifecycle,
        separate_dense_lifecycle_cases=2,original239_requests_unchanged=True)
