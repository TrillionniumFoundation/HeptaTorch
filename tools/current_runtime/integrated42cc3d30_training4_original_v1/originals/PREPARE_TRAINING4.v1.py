#!/usr/bin/env python3
"""Bind a fresh four-case end-to-end cohort to the combined image and local fixed Torch site."""
import ast
import hashlib
import json
import struct
from pathlib import Path

B = Path('/workspace/library-files/heptatorch-execution-cp175')
D = B / 'root-integrated-runtime-v4'
OLD = B / 'root-integrated-runtime-v1/rrelu18-controls-v1/CHECK_RRELU.integrated.py'
OUT = D / 'training4-controls-v1'


def pin(data):
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                git_blob_sha=hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest())


def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        assert stream.write(data) == len(data)
    assert path.read_bytes() == data


def main():
    assert not OUT.exists()
    OUT.mkdir()
    old = OLD.read_text()
    replacements = (D / 'TRAINING4_FUNCTIONS.v1.py').read_text()
    functions = {node.name: ast.get_source_segment(replacements, node)
                 for node in ast.parse(replacements).body if isinstance(node, ast.FunctionDef)}
    assert set(functions) == {'audit_wire', 'run_case'}
    new = old
    edits = []

    def change(before, after, count=1):
        nonlocal new
        assert new.count(before) == count, (before, new.count(before), count)
        new = new.replace(before, after)
        edits.append(dict(before=before, after=after, occurrences=count))

    for name in ('audit_wire', 'run_case'):
        node = next(node for node in ast.parse(old).body
                    if isinstance(node, ast.FunctionDef) and node.name == name)
        change(ast.get_source_segment(old, node), functions[name])
    change('heptatorch.public-rrelu.actual-cohort.v1', 'heptatorch.integrated-training4.actual-cohort.v1')
    change("len(plan['cases']) == 18 and sum(2 + int(c['backward']) for c in plan['cases']) == 52",
           "len(plan['cases']) == 4 and sum(1 + 4 * len(c['training']) for c in plan['cases']) == 52")
    change('all18 predeclared cases and52 observations', 'all4 predeclared training cases and52 observations')
    change('PASS_ACTUAL_FIXED_TORCH_ALL18_RRELU_CASES', 'PASS_ACTUAL_FIXED_TORCH_ALL4_TRAINING_CASES', 2)
    change("reference['completed_cases'] == reference['passed_cases'] == 18",
           "reference['completed_cases'] == reference['passed_cases'] == 4")
    change('6a423d8751e60aa65faca12fd213a4f85690b17e9e2f1dfe590c481904c7f896',
           '42cc3d308d1929ec7b1a9b643e76a59debbd65969423e5021d4312e943e80feb')
    change('87275efa6cea977c08150b11fca0136cc0db08a96ab09c6f0aec365920496352',
           'd420dc19cb825ec7ee674bdfa4a3968e68ff968bfcef21776675b1a0a0d632f8')
    change('original installed Torch manifest', 'complete new localized fixed Torch manifest')
    change("                    before = path.stat()\n",
           "                    before = path.stat()\n"
           "                    C.need(C.physical(path) == wanted['physical_decimal_strings'],\n"
           "                           'exact new localized site physical identity')\n")
    change("C.need(sha == wanted['sha256'] and path.stat() == before, 'whole stable installed site bytes')",
           "C.need(sha == wanted['sha256'] and path.stat() == before and\n"
           "                           C.physical(path) == wanted['physical_decimal_strings'],\n"
           "                           'whole stable installed site bytes and new physical identity')")
    change("for name in ('torch/nn/functional.py', 'torch/nn/modules/activation.py'):",
           "for name in ('torch/nn/functional.py', 'torch/nn/modules/activation.py',\n"
           "                         'torch/optim/sgd.py', 'torch/optim/lr_scheduler.py'):")
    change('expected_cases = [None] * 18', 'expected_cases = [None] * 4')
    change("report['completed_cases'] == report['passed_cases'] == 18",
           "report['completed_cases'] == report['passed_cases'] == 4")
    change('PASS_ACTUAL_NATIVE_ALL18_RRELU_CASES', 'PASS_ACTUAL_NATIVE_ALL4_TRAINING_CASES')
    change('FAIL_ACTUAL_RRELU_COHORT', 'FAIL_ACTUAL_TRAINING_COHORT')
    inverse = new
    for edit in reversed(edits):
        assert inverse.count(edit['after']) == edit['occurrences']
        inverse = inverse.replace(edit['after'], edit['before'])
    assert inverse == old
    compile(new, str(OUT / 'CHECK_TRAINING4.py'), 'exec', dont_inherit=True)
    write(OUT / 'CHECK_TRAINING4.py', new.encode())
    write(OUT / 'COMPLETE_WORKER_RELATION.json', enc(dict(
        schema='heptatorch.integrated42cc3d30.training-worker.inverse.v1',
        before=dict(path=str(OLD), content=pin(old.encode()), text=old),
        after=dict(content=pin(new.encode()), text=new), edits=edits,
        whole_inverse_equal=True, new_execution_identity_required=True,
        original_resource_limits_unchanged=True, old66337_replayed=False)))
    original_outer = B / 'root-rrelu-public-v1/RUN_RRELU_ONCE.py'
    outer_old = original_outer.read_text()
    outer = outer_old
    outer_edits = [
        ('heptatorch.public-rrelu.once-request.v1', 'heptatorch.integrated-training4.once-request.v1'),
        ('dict(cases=18,stages=52)', 'dict(cases=4,stages=52)'),
        ("r.get('completed_cases')==r.get('passed_cases')==18", "r.get('completed_cases')==r.get('passed_cases')==4"),
    ]
    for before, after in outer_edits:
        assert outer.count(before) == 1
        outer = outer.replace(before, after)
    inverse = outer
    for before, after in reversed(outer_edits):
        assert inverse.count(after) == 1
        inverse = inverse.replace(after, before)
    assert inverse == outer_old
    compile(outer, str(OUT / 'RUN_TRAINING4_ONCE.py'), 'exec', dont_inherit=True)
    write(OUT / 'RUN_TRAINING4_ONCE.py', outer.encode())
    write(OUT / 'COMPLETE_OUTER_RELATION.json', enc(dict(
        schema='heptatorch.integrated42cc3d30.training-outer.inverse.v1',
        before=dict(path=str(original_outer), content=pin(outer_old.encode()), text=outer_old),
        after=dict(content=pin(outer.encode()), text=outer), edits=outer_edits,
        whole_inverse_equal=True, original_supervisor_unchanged=True)))
    for name in ('JOIN_COMMON.py', 'PROC_EXIT_NATIVE_HELPERS.v2.py', 'PROC_EXIT_PIPE_SUPERVISOR.v3.py'):
        write(OUT / name, (B / 'root-rrelu-public-v1' / name).read_bytes())
    def f32(value):
        return struct.unpack('<I', struct.pack('<f', value))[0]
    def f64(value):
        return struct.unpack('<Q', struct.pack('<d', value))[0]
    cases = []
    fixtures = [
        ('cat', [3], [[-2, -.5, .75], [.25, -1, 2]], [True, True, True], .5, .125, .5),
        ('stack', [2, 2], [[-2, -.5, .75, 1.25], [.25, -1, 2, -.75]], [True, False, True], .5, 0, -.5),
        ('views', [2, 2], [[-2, -.5, .75, 1.25], [.25, -1, 2, -.75]], [False, False, False], 0, 0, .5),
        ('empty', [0], [[], []], [True, True, True], .5, 0, .5),
    ]
    for index, (join, shape, values, training, momentum, decay, gamma) in enumerate(fixtures):
        cases.append(dict(case=index, join=join, shape=shape,
                          parameter_bits=[[f32(value) for value in row] for row in values],
                          constant_bits=[f32(value) for value in [-.5, 0, .5, 1]] if join == 'views' else [],
                          training=training, seed=1729 + index, lr_words=[f64(.125), f64(.25)],
                          step_size=2, momentum_word=f64(momentum), weight_decay_word=f64(decay),
                          gamma_word=f64(gamma), lower_word=f64(.125), upper_word=f64(.25)))
    plan = dict(schema='heptatorch.integrated-training4.ordinary-public-plan.v1', cases=cases,
                stages=52, iterations_per_case=3, ordinary_public_API_only=True)
    write(OUT / 'LEGAL_TRAINING4_PLAN.json', enc(plan))
    original_request = B / 'root-rrelu-public-v1/REFERENCE_REQUEST.v1.json'
    q = json.loads(original_request.read_bytes())
    q.update(schema='heptatorch.integrated-training4.once-request.v1', cohort=dict(cases=4, stages=52),
             expected_worker_status='PASS_ACTUAL_FIXED_TORCH_ALL4_TRAINING_CASES',
             output=str(D / 'actual-training-reference4-v1/result'),
             worker_report_path=str(D / 'actual-training-reference4-v1/result/REPORT.json'),
             site='/tmp/heptatorch-fixed-torch215-site-local-v1/site')
    def binding(path):
        return dict(path=str(path), content=pin(path.read_bytes()))
    q['worker'] = binding(OUT / 'CHECK_TRAINING4.py')
    q['plan'] = binding(OUT / 'LEGAL_TRAINING4_PLAN.json')
    q['site_manifest'] = binding(Path('/tmp/heptatorch-fixed-torch215-site-local-v1/LOCALIZED_SITE_MANIFEST.json'))
    q['site_localization_report'] = binding(B / 'precision/fixed-torch215-localization-v1/result/REPORT.json')
    q['site_localization_terminal'] = binding(B / 'precision/fixed-torch215-localization-v1/process-v1/TERMINAL.json')
    q['control_inputs'] = [binding(OUT / name) for name in (
        'CHECK_TRAINING4.py', 'RUN_TRAINING4_ONCE.py', 'JOIN_COMMON.py',
        'PROC_EXIT_NATIVE_HELPERS.v2.py', 'PROC_EXIT_PIPE_SUPERVISOR.v3.py')]
    q['control_inputs'].extend([q['site_localization_report'], q['site_localization_terminal']])
    write(OUT / 'REFERENCE_REQUEST.json', enc(q))
    write(OUT / 'REFERENCE_REQUEST_RELATION.json', enc(dict(
        before=dict(path=str(original_request), content=pin(original_request.read_bytes()),
                    text=original_request.read_text()),
        after=dict(content=pin(enc(q)), text=enc(q).decode()), original_limits_unchanged=True,
        new_execution_identity=True, previous_incomplete66337_not_replayed=True)))
    print(json.dumps(dict(status='PASS_PREPARED_COMPLETE_TRAINING4_CONTROLS',
                          worker=pin(new.encode()), plan=pin(enc(plan)),
                          reference_request=pin(enc(q)), edits=len(edits)), sort_keys=True))


if __name__ == '__main__':
    main()
