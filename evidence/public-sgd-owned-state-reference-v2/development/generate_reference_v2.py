#!/usr/bin/env python3
"""Build the independent lifecycle-v2 reference sources, without Torch/native."""
import argparse
import ast
import difflib
import hashlib
import json
import os
from pathlib import Path


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())


def encode(value):
    return json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n'


def replace(text, before, after):
    need(before != after and text.count(before) == 1, 'one explicit whole edit: ' + before[:90])
    return text.replace(before, after, 1)


def delta(before, after):
    edits = []
    matcher = difflib.SequenceMatcher(a=before.splitlines(True), b=after.splitlines(True), autojunk=False)
    a, b = before.splitlines(True), after.splitlines(True)
    for tag, i, j, k, l in matcher.get_opcodes():
        if tag != 'equal':
            edits.append(dict(tag=tag, before_range=[i, j], after_range=[k, l],
                              before=''.join(a[i:j]), after=''.join(b[k:l])))
    forward = a[:]
    for edit in reversed(edits):
        i, j = edit['before_range']
        need(''.join(forward[i:j]) == edit['before'], 'exact forward whole block')
        forward[i:j] = edit['after'].splitlines(True)
    inverse = b[:]
    for edit in reversed(edits):
        i, j = edit['after_range']
        need(''.join(inverse[i:j]) == edit['after'], 'exact inverse whole block')
        inverse[i:j] = edit['before'].splitlines(True)
    need(''.join(forward) == after and ''.join(inverse) == before, 'whole file two-way equality')
    return dict(before_pin=pin(before), after_pin=pin(after), before=before, after=after, edits=edits)


def function(text, name):
    tree = ast.parse(text)
    matches = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
               and node.name == name]
    need(len(matches) == 1, 'one original function ' + name)
    node = matches[0]
    return ''.join(text.splitlines(True)[node.lineno - 1:node.end_lineno])


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = text.encode()
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
    try:
        os.fchmod(fd, 0o644)
        at = 0
        while at < len(raw):
            count = os.write(fd, raw[at:])
            need(count > 0, 'complete immutable write')
            at += count
        os.fsync(fd)
    finally:
        os.close(fd)
    need(path.read_bytes() == raw, 'complete physical readback')
    return pin(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--fields-template', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists() and not args.output.is_symlink(), 'new independent source output')
    parents = json.loads(args.inputs.read_text())
    original_contract = parents['parent_contract']['text']
    need(pin(original_contract) == parents['parent_contract']['pin'], 'whole original contract')
    contract = json.loads(original_contract)
    before = {}
    for name, row in parents['parent_files'].items():
        need(pin(row['text']) == row['pin'] == contract['runtime_files'][name], 'whole actual parent ' + name)
        before[name] = row['text']
    need(set(before) == set(contract['runtime_files']), 'all fifteen current parent runtime sources')
    for key in ('lifecycle_source', 'extended_schedule', 'parent_reference_input'):
        row = parents[key]
        need(pin(row['text']) == {name: row[name] for name in ('bytes', 'sha256', 'git_blob_sha1')},
             'complete separately frozen parent ' + key)
    files = dict(before)
    format_contract = dict(
        schema='heptatorch.public-sgd.lifecycle-observation-format.v2',
        schedule_schema='heptatorch.owned-sgd.original-five-official-observations.v2',
        original_step_fields=['step', 'gradient_input', 'status', 'after_zero_grad', 'loss',
                              'growth_inputs', 'after_backward', 'after_step'],
        additional_step_fields=['state_lifecycle_before_reset', 'state_lifecycle_after_reset'],
        additional_row_fields=['state_lifecycle_initial', 'state_lifecycle_before_destruction',
                               'state_lifecycle_final'],
        raw_tensor_fields=['shape', 'strides', 'storage_offset_bytes', 'storage_bytes', 'dtype',
                           'requires_grad', 'is_leaf', 'version', 'binary32_words', 'values',
                           'tensor_identity', 'storage_identity'],
        exact_step_field_count=10, exact_successful_schedule_field_count=9,
        raw_tensor_field_count=12, original_schedule_count=5, original_step_count=288,
        lifecycle_step_records=576, lifecycle_capture_count=591,
        observed_values={'Version': 'actual_nonnegative_integer_not_predicted_or_normalized',
                         'identities': 'actual_decimal_TensorImpl_and_Storage_not_predicted',
                         'Saved_outcome': 'exact_UNPACKED_tensor_or_full_RAISED_error',
                         'weak_lifetime': 'actual_boolean_not_predicted'},
        original_numeric_recipes_changed=False, native_execution=False)
    files['observation-contract.json'] = encode(format_contract)
    template = args.fields_template.read_text()
    need(template.count('__FORMAT_SHA__') == 1, 'one explicit new format input pin')
    files['lifecycle_fields.py'] = template.replace('__FORMAT_SHA__', pin(files['observation-contract.json'])['sha256'])
    files['reference_lifecycle.py'] = parents['lifecycle_source']['text']
    schedule_before = parents['extended_schedule']['text']
    schedule = replace(schedule_before,
        'from reference_lifecycle import ReferenceStateLifetime\n',
        'from reference_lifecycle import ReferenceStateLifetime\nfrom lifecycle_fields import observation_contract\n')
    schedule = replace(schedule,
        "             str(HERE/'reference_lifecycle.py'):pin(read(HERE/'reference_lifecycle.py'))}",
        "             str(HERE/'reference_lifecycle.py'):pin(read(HERE/'reference_lifecycle.py')),\n"
        "             str(HERE/'lifecycle_fields.py'):pin(read(HERE/'lifecycle_fields.py')),\n"
        "             str(HERE/'observation-contract.json'):pin(read(HERE/'observation-contract.json'))}")
    schedule = replace(schedule, 'heptatorch.owned-sgd.original-five-official-observations.v1',
                       'heptatorch.owned-sgd.original-five-official-observations.v2')
    schedule = replace(schedule, '        plan_sha256=PLAN_SHA,reference_source_commit=PIN,reference_support_sha256=SUPPORT_SHA,',
                       '        lifecycle_observation_contract=observation_contract(),\n'
                       '        plan_sha256=PLAN_SHA,reference_source_commit=PIN,reference_support_sha256=SUPPORT_SHA,')
    need(function(schedule_before, 'execute') == function(schedule, 'execute'),
         'whole lifecycle-enabled mathematical execute function unchanged')
    files['reference_schedule5.py'] = schedule
    observed = replace(before['observations.py'],
        '"""Validate exact independent original24 and same-five observation schemas."""',
        '"""Strict v2 reader for original24 and the complete five lifecycle schedules."""')
    observed = replace(observed, 'from common import PLAN_SHA, need, plan\n',
        'from common import PLAN_SHA, need, plan\nfrom lifecycle_fields import observation_contract, schedule_lifecycle\n')
    observed = replace(observed, 'heptatorch.owned-sgd.original-five-official-observations.v1',
                       'heptatorch.owned-sgd.original-five-official-observations.v2')
    observed = replace(observed, "    need(len(long_schedules['rows'])==5,'complete schedule output population')",
        "    need(long_schedules['lifecycle_observation_contract']==observation_contract(),\n"
        "         'one exact explicit lifecycle-v2 format; no unversioned field extension')\n"
        "    need(len(long_schedules['rows'])==5,'complete schedule output population')\n"
        "    lifecycle_rows=[]")
    observed = replace(observed,
        "and set(row)=={'step','gradient_input','status','after_zero_grad','loss','growth_inputs','after_backward','after_step'},",
        "and set(row)=={'step','gradient_input','status','after_zero_grad','loss','growth_inputs','after_backward','after_step',\n"
        "                     'state_lifecycle_before_reset','state_lifecycle_after_reset'},")
    observed = replace(observed,
        "                 'both original independent capacity-growth source values')\n    return dict(",
        "                 'both original independent capacity-growth source values')\n"
        "        lifecycle_rows.append(schedule_lifecycle(observed,wanted))\n"
        "    need(sum(row['captures']for row in lifecycle_rows)==591,\n"
        "         'all576 step captures and15 initial/destruction captures')\n"
        "    return dict(")
    observed = replace(observed,
        "        old_explicit_state_Version_gap='OPEN_UNCHANGED',native_executed_by_reader=False)",
        "        old_explicit_state_Version_gap='OPEN_UNCHANGED',native_executed_by_reader=False,\n"
        "        lifecycle_schema='heptatorch.public-sgd.lifecycle-observation-format.v2',\n"
        "        lifecycle_step_records=576,lifecycle_capture_count=591,lifecycle_rows=lifecycle_rows,\n"
        "        observed_Version_identity_and_exceptions_normalized=False,Torch_executed_by_reader=False)")
    files['observations_v2.py'] = observed
    admission = replace(before['admission.py'],
        'heptatorch.successor2044.owned-sgd-source.v1',
        'heptatorch.public-sgd.lifecycle-reference-source.v2')
    admission = replace(admission, "    wanted=set(value['runtime_files'])",
        "    from lifecycle_fields import observation_contract\n"
        "    need(value['observation_format']==observation_contract()\n"
        "         and value['ancestor_contract']=={'bytes':6492,\n"
        "             'sha256':'f313db515053a9c731254ed9f8856c372306dbb7675da8e147f8c2b6b9a90f1d',\n"
        "             'git_blob_sha1':'d9250c883d0f731d789139237691c624eba9f702'},\n"
        "         'complete versioned format and exact prior published reference contract')\n"
        "    wanted=set(value['runtime_files'])")
    files['admission.py'] = admission
    run = replace(before['run_reference.py'], 'from observations import check', 'from observations_v2 import check')
    run = replace(run, 'heptatorch.successor2044.owned-sgd-independent-reference.v1',
                  'heptatorch.public-sgd.lifecycle-independent-reference.v2')
    run = replace(run, '        original_reference_body_changed=False,all_partial_outputs_preserved=True)',
        '        original24_reference_body_changed=False,original_schedule_math_changed=False,\n'
        '        lifecycle_observation_extension=True,all_partial_outputs_preserved=True)')
    files['run_reference.py'] = run
    reader_before = parents['parent_reference_input']['text']
    reader = replace(reader_before, 'from common import ROOT, module, need, pin',
                     'from common import HERE, ROOT, module, need, pin, write')
    reader = replace(reader, 'from record_io import census', 'from record_io import Inputs, census')
    reader = replace(reader, 'from observations import check', 'from observations_v2 import check')
    reader = replace(reader,
        "REFERENCE=ROOT/'tests/successor2044_owned_sgd_reference_v1'\n"
        "REFERENCE_CONTRACT_SHA='9f6967084659edf79318835c7cb736f62a27e0415d4d2a703ef95fb0d143e5f5'",
        'REFERENCE=HERE')
    reader = replace(reader, "BRIDGE_SHA='7e10b4de72786e3f87b8a59a263af9f7a3872281b45d223ab2e8d9dece2385eb'",
                     "BRIDGE_SHA='" + pin(files['custody_reader.py'])['sha256'] + "'")
    reader = replace(reader, 'def read(directory,expected_report_sha256,inputs):',
        'def read(directory,expected_report_sha256,inputs,*,expected_source_contract_sha256):\n'
        "    need(type(expected_source_contract_sha256)is str and len(expected_source_contract_sha256)==64\n"
        "         and all(c in '0123456789abcdef'for c in expected_source_contract_sha256),\n"
        "         'explicit independently frozen v2 source contract identity')\n"
        '    REFERENCE_CONTRACT_SHA=expected_source_contract_sha256')
    reader = replace(reader, 'heptatorch.successor2044.owned-sgd-source.v1',
                     'heptatorch.public-sgd.lifecycle-reference-source.v2')
    reader = replace(reader, "    for name,row in table['runtime_files'].items():",
        "    from admission import contract\n"
        "    need(contract(REFERENCE_CONTRACT_SHA,inputs)==table,'entire exact v2 source population admitted')\n"
        "    for name,row in table['runtime_files'].items():")
    reader = replace(reader, 'heptatorch.successor2044.owned-sgd-independent-reference.v1',
                     'heptatorch.public-sgd.lifecycle-independent-reference.v2')
    reader = replace(reader,
        "         and report['default_runtime_changed']is False and report['original_reference_body_changed']is False",
        "         and report['default_runtime_changed']is False and report['original24_reference_body_changed']is False\n"
        "         and report['original_schedule_math_changed']is False and report['lifecycle_observation_extension']is True")
    reader = replace(reader,
        "bridge=module(HERE/'reference_custody.py','owned_sgd_independent_reference_raw_bridge',BRIDGE_SHA)",
        "bridge=module(HERE/'custody_reader.py','owned_sgd_lifecycle_v2_reference_raw_bridge',BRIDGE_SHA)")
    # The appended CLI is a new pure consumer; no native/Torch process is launched.
    reader += '\n\n' + """def main():
    import argparse
    import sys
    import traceback
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory',type=Path,required=True)
    parser.add_argument('--expected-report-sha256',required=True)
    parser.add_argument('--expected-source-contract-sha256',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize,'isolated unoptimized pure reference reader')
    output=args.output.absolute()
    need(output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink()
         and not output.is_relative_to(ROOT)and not output.is_relative_to(args.directory.absolute()),
         'independent new pure output preserves every original source and reference file')
    inputs=Inputs()
    result=dict(schema='heptatorch.public-sgd.lifecycle-reference-pure.v2',status='RUNNING',
        native_executed=False,Torch_executed=False,actual_reference_report=args.expected_report_sha256,
        expected_source_contract=args.expected_source_contract_sha256,Version_exceptions_allowed=0)
    try:
        original,schedules,proof=read(args.directory,args.expected_report_sha256,inputs,
            expected_source_contract_sha256=args.expected_source_contract_sha256)
        need(inputs.recheck()==[],'all complete original observations, custody and inputs unchanged')
        result.update(status='PASS_READ_ONLY_LIFECYCLE_V2_REFERENCE',proof=proof,error=None)
    except BaseException as error:
        result.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error),
            traceback=traceback.format_exc()))
    finally:
        result['changed_inputs']=inputs.recheck()
        if result['changed_inputs']:
            result['status']='FAIL'
        result['inputs']=inputs.records
        write(output,result)
        print(__import__('json').dumps({k:v for k,v in result.items()if k!='inputs'},sort_keys=True))
    return 0 if result['status']=='PASS_READ_ONLY_LIFECYCLE_V2_REFERENCE'else 1


if __name__=='__main__':
    raise SystemExit(main())
"""
    # Direct file execution under -I uses the same explicit source-directory insertion as the parent runner.
    reader = replace(reader, 'from pathlib import Path\n',
                     'from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parent))\n')
    files['reference_input_v2.py'] = reader
    inverses = {name: delta(before[name], files[name])
                for name in ('admission.py', 'run_reference.py')}
    inverses['reference_schedule5.py'] = delta(schedule_before, schedule)
    inverses['observations_v2.py'] = delta(before['observations.py'], observed)
    inverses['reference_input_v2.py'] = delta(reader_before, reader)
    original_to_lifecycle = delta(before['reference_schedule5.py'], schedule_before)
    derivation = dict(schema='heptatorch.public-sgd.lifecycle-source-derivation.v2',
        status='SOURCE_ONLY_NOT_EXECUTED', exact_ancestor_contract=parents['parent_contract'],
        original_schedule_to_lifecycle=original_to_lifecycle, complete_inverses=inverses,
        unchanged_parent_files={name: pin(text) for name,text in before.items()if files.get(name)==text},
        frozen_lifecycle_body=pin(files['reference_lifecycle.py']),
        lifecycle_execute_whole_bytes_unchanged=True, original_plan_whole_bytes_unchanged=True,
        actual_reference=None,actual_native=None,unknown_default_session='64866',unknown_session_replayed=False)
    files['lifecycle-source-derivation.json'] = encode(derivation)
    final_contract = dict(contract)
    final_contract.update(schema='heptatorch.public-sgd.lifecycle-reference-source.v2',
        status='SOURCE_ONLY_UNEXECUTED',actual_native=None,actual_reference=None,
        ancestor_contract=pin(original_contract),observation_format=format_contract,
        runtime_files={name:pin(text)for name,text in sorted(files.items())})
    files['source-contract.json'] = encode(final_contract)
    args.output.mkdir()
    package=args.output/'repository/tests/public_sgd_owned_state_reference_v2'
    manifest={name:write(package/name,text)for name,text in sorted(files.items())}
    ast_paths=[]
    for name,text in sorted(files.items()):
        if name.endswith('.py'):
            ast.parse(text,filename=name)
            ast_paths.append(name)
    result=dict(schema='heptatorch.public-sgd.lifecycle-source-static-result.v2',
        status='PASS_SOURCE_ONLY',package='tests/public_sgd_owned_state_reference_v2',
        runtime_files=len(final_contract['runtime_files']),all_source_files=len(files),
        sources=manifest,AST=ast_paths,whole_inverse_count=len(inverses),
        published_schedule_to_lifecycle_whole_inverse=True,
        lifecycle_execute_whole_bytes_unchanged=True,original_plan_whole_bytes_unchanged=True,
        unchanged_parent_files=derivation['unchanged_parent_files'],
        source_contract_inverse=delta(original_contract,files['source-contract.json']),
        actual_reference=None,actual_native=None,products_executed=False)
    write(args.output/'source-static-result.json',encode(result))
    print(encode({key:result[key]for key in ('status','package','runtime_files','all_source_files',
                                           'whole_inverse_count','products_executed')}),end='')


if __name__=='__main__':
    main()
