#!/usr/bin/env python3
"""Freeze the finite public RReLU cohort and its distinct execution requests."""
import argparse
import ast
import hashlib
import json
import struct
from pathlib import Path

B = Path('/workspace/library-files/heptatorch-execution-cp175')
D = B / 'root-rrelu-public-v1'
J = B / 'precision/public-cat-stack-f32-v1'


def pin(data):
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                git_blob_sha=hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest())


def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def put(path, data):
    with path.open('xb') as stream:
        assert stream.write(data) == len(data)
    assert path.read_bytes() == data


def bound(path):
    return dict(path=str(path), content=pin(path.read_bytes()))


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--kind', choices=('prepare-reference', 'prepare-native'), required=True)
    args = parser.parse_args()
    if args.kind == 'prepare-reference':
        relations = []
        for name in ('PROC_EXIT_PIPE_SUPERVISOR.v3.py', 'PROC_EXIT_NATIVE_HELPERS.v2.py', 'JOIN_COMMON.py'):
            data = (J / 'controls' / name).read_bytes()
            ast.parse(data)
            put(D / name, data)
            relations.append(dict(source=str(J / 'controls' / name), target=name, content=pin(data),
                                  complete_original_bytes_unchanged=True))
        old = (J / 'controls/RUN_JOIN_ONCE.py').read_text()
        changes = [
            ('One fixed public-join cohort', 'One fixed public-RReLU cohort'),
            ('heptatorch.public-cat-stack.once-request.v1', 'heptatorch.public-rrelu.once-request.v1'),
            ('dict(cases=32,stages=94)', 'dict(cases=18,stages=52)'),
            ("==32 and r.get('completed_stages')==94", "==18 and r.get('completed_stages')==52"),
        ]
        updated = old
        for before, after in changes:
            assert updated.count(before) == 1
            updated = updated.replace(before, after)
        inverse = updated
        for before, after in reversed(changes):
            assert inverse.count(after) == 1
            inverse = inverse.replace(after, before)
        assert inverse == old
        ast.parse(updated)
        put(D / 'RUN_RRELU_ONCE.py', updated.encode())
        put(D / 'CONTROLLER_RELATION.json', enc(dict(parent=bound(J / 'controls/RUN_JOIN_ONCE.py'),
            candidate=bound(D / 'RUN_RRELU_ONCE.py'), replacements=changes, whole_inverse_equal=True,
            unchanged_helpers=relations, source_only=True)))
        cases = []
        default = [-2.0, -1.0, -0.0, 0.0, 0.5, 2.0]
        def add(label, *, values=default, shape=None, views=(), training=True,
                lower=0.125, upper=1.0 / 3, no_grad=False, module=False, requires_grad=True):
            case = dict(case=len(cases), label=label, shape=list(shape if shape is not None else [len(values)]),
                        input_bits=[struct.unpack('<I', struct.pack('<f', value))[0] for value in values],
                        views=list(views), training=training, no_grad=no_grad, module=module,
                        requires_grad=requires_grad, backward=requires_grad and not no_grad,
                        seed=12345, lower_word=struct.unpack('<Q', struct.pack('<d', lower))[0],
                        upper_word=struct.unpack('<Q', struct.pack('<d', upper))[0])
            cases.append(case)
        add('functional-training-default')
        add('functional-evaluation-default', training=False)
        add('training-equal-quarter', lower=0.25, upper=0.25)
        add('training-equal-zero', lower=0.0, upper=0.0)
        add('training-negative-bounds', lower=-0.75, upper=-0.25)
        add('evaluation-negative-bounds', training=False, lower=-0.75, upper=-0.25)
        add('training-negative-scalar', values=[-1.5], shape=[])
        add('evaluation-signed-zero-scalar', values=[-0.0], shape=[], training=False)
        add('training-rank-four', values=[-2.0, 0.25, -0.5, 1.0, -1.5, 0.0, -0.0, 2.0], shape=[1, 2, 2, 2])
        add('training-transposed-input', shape=[2, 3], views=[['transpose', 0, 1]])
        add('evaluation-gapped-input', values=[1.0, -1.0, 1.0, -2.0, 1.0, -3.0, 1.0, 4.0, 1.0, 1.0],
            views=[['as_strided', [2, 2], [4, 2], 1]], training=False)
        add('training-empty-rank-two', values=[], shape=[0, 3])
        add('evaluation-empty-rank-two', values=[], shape=[0, 3], training=False)
        add('training-seventeen-tail', values=[(index - 8) * 0.25 for index in range(17)])
        add('training-with-no-grad', no_grad=True)
        add('module-training', module=True)
        add('module-evaluation', training=False, module=True)
        add('training-non-differentiable-input', requires_grad=False)
        assert len(cases) == 18 and sum(2 + int(row['backward']) for row in cases) == 52
        put(D / 'LEGAL_CASES.v1.json', enc(dict(schema='heptatorch.public-rrelu.legal-f32-cases.v1',
            cases=cases, full_dtype_rank_qualification=False, inplace=False,
            scope='F32 ranks zero through four; ordinary valid public inputs; exact bits and RNG state')))
        files = sorted((D / 'candidate-v1/client/heptatorch').glob('*.py'))
        assert len(files) == 15
        for path in files:
            ast.parse(path.read_bytes())
        put(D / 'CLIENT15_MANIFEST.v1.json', enc({path.name: pin(path.read_bytes()) for path in files}))
    controls = [bound(D / name) for name in ('CHECK_RRELU.py', 'RUN_RRELU_ONCE.py',
                 'JOIN_COMMON.py', 'PROC_EXIT_NATIVE_HELPERS.v2.py', 'PROC_EXIT_PIPE_SUPERVISOR.v3.py')]
    native = args.kind == 'prepare-native'
    output = D / ('actual-native18-v1/result' if native else 'actual-reference18-v1/result')
    request = dict(schema='heptatorch.public-rrelu.once-request.v1',
                   kind='candidate-native' if native else 'reference',
                   limits=dict(CPU_seconds=90, alarm_seconds=120, outer_seconds=150,
                               AS_bytes=2147483648, nice=19, aggregate_cgroup_enforced=False),
                   cohort=dict(cases=18, stages=52), worker=bound(D / 'CHECK_RRELU.py'),
                   control_inputs=controls, plan=bound(D / 'LEGAL_CASES.v1.json'), output=str(output),
                   worker_report_path=str(output / 'REPORT.json'),
                   expected_worker_status='PASS_ACTUAL_NATIVE_ALL18_RRELU_CASES' if native else
                                          'PASS_ACTUAL_FIXED_TORCH_ALL18_RRELU_CASES')
    if native:
        parent = json.loads((J / 'NATIVE_REQUEST.json').read_bytes())
        request.update(image=parent['image'], image_binding=parent['image_binding'],
                       client=str(D / 'candidate-v1/client'), client_manifest=bound(D / 'CLIENT15_MANIFEST.v1.json'),
                       reference=bound(D / 'actual-reference18-v1/result/REPORT.json'))
        reference = json.loads(Path(request['reference']['path']).read_bytes())
        assert reference['status'] == 'PASS_ACTUAL_FIXED_TORCH_ALL18_RRELU_CASES'
    else:
        request.update(site=str(B / 'precision/lowprecision-rankn-sgd-v5/reference-download/site-v2'),
                       site_manifest=bound(B / 'precision/lowprecision-rankn-sgd-v5/actual-reference-audit-v3/result/INSTALLED_SITE_MANIFEST.json'))
    path = D / ('NATIVE_REQUEST.v1.json' if native else 'REFERENCE_REQUEST.v1.json')
    put(path, enc(request))
    print(json.dumps(dict(status='PASS_PREPARED_SOURCE_ONLY', request=bound(path), kind=args.kind,
                          cases=18, stages=52, native_or_Torch_started=False)))


if __name__ == '__main__':
    main()
