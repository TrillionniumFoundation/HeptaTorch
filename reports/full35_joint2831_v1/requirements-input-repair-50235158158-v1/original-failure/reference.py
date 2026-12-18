#!/usr/bin/env python3
"""Observe two explicit Half/BF16 successors with the original strict wheel custody."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import runpy
import sys
import traceback
import weakref

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
from numeric_predicates.reference import identity, tensor
import pinned_reference_custody as custody
from f64_half_controls.cases import CASES, CASE_SHA256

STATUS = 'OBSERVED_EXPLICIT_HALF_VIEW_SUCCESSORS2'
sha = lambda raw: hashlib.sha256(raw).hexdigest()


def observe(torch, dtype, native_dtype, out):
    values = {'root': torch.zeros((1,), dtype=dtype)}
    root_identity = values['root']._cdata
    storage_identity = values['root'].untyped_storage()._cdata
    weak = {'root': weakref.ref(values['root'])}

    def snapshot(label):
        return dict(label=label, tensors={name: tensor(torch, value, out) for name, value in values.items()},
            aliases={name: dict(shared_original_storage=value.untyped_storage()._cdata == storage_identity,
                original_root_base=(value._base is None if name == 'root' else
                    value._base is not None and value._base._cdata == root_identity))
                for name, value in values.items()},
            actual_Torch_Tensor_liveness={name: item() is not None for name, item in weak.items()})

    stages = [snapshot('base')]
    values['view'] = values['root'].as_strided((1,), (1,), 0)
    weak['view'] = weakref.ref(values['view'])
    assert values['view']._cdata != root_identity
    stages.append(snapshot('view'))
    values['view'][0] = 1.0
    stages.append(snapshot('write-through-view'))
    values.pop('root')
    stages.append(snapshot('release-public-root'))
    values.pop('view')
    stages.append(snapshot('release-view'))
    assert all(item() is None for item in weak.values())
    return dict(name='canonical800-refused-half-view-111-successor-dtype%d' % native_dtype,
        native_dtype=native_dtype, original_request=dict(opcode=111, shape=[1], strides=[1], offset=0),
        factory=dict(native_dtype=native_dtype, shape=[1], raw_hex='0000'),
        mutation=dict(index=0, value=1.0, raw_word=0x3c00 if native_dtype == 5 else 0x3f80),
        stages=stages, Torch_accepted=True, all_public_handles_released=True,
        host_expected_values_computed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / 'blobs').mkdir()
    assert Path.cwd().resolve() == ROOT and not sys.flags.optimize
    files = [Path(__file__), HERE / '__init__.py', HERE / 'cases.py', ROOT / 'tests/numeric_predicates/reference.py',
        ROOT / 'tests/numeric_predicates/cases.py', ROOT / 'tests/numeric_predicates/__init__.py',
        ROOT / 'tests/pytorch_oracle.py', ROOT / 'compatibility/pytorch-oracle-lock.json',
        ROOT / 'compatibility/upstream-lock.json', ROOT / 'build/pytorch-install.json',
        ROOT / 'build/pytorch-reference-support-install.json', ROOT / 'tests/pinned_reference_custody.py',
        ROOT / 'compatibility/pytorch-reference-requirements.txt', Path(sys.executable).resolve()]
    files += custody.source_files(ROOT)
    inputs = {str(path.resolve()): identity(path) for path in files}
    assert inputs[str(ROOT / 'tests/pytorch_oracle.py')]['sha256'] == custody.SUPPORT
    assert inputs[str(ROOT / 'compatibility/pytorch-oracle-lock.json')]['sha256'] == custody.LOCK
    report = dict(schema='heptatorch.canonical933.f64-packet-half-reference.v1', status='RUNNING',
        expected_cases=2, case_sha256=CASE_SHA256, rows=[], failures=[], inputs=inputs, Torch_executed=False, native_executed=False,
        compiler_executed=False, host_expected_values_computed=False, production_oracle_qualified=False,
        allow_unverified_local=False, reference_observations_only=True, requested_cpu_capability='avx2',
        inherited_cpu_capability=os.environ.get('ATEN_CPU_CAPABILITY'),
        actual_process=dict(pid=os.getpid(), argv=list(sys.orig_argv), python=identity(sys.executable)),
        original_F64_cases_modified=False, original_nineteen_refusals_all_passed=False,
        full_project_status='HOLD', full_pytorch_rewrite_complete=False)
    capture = None
    try:
        capture = custody.begin(ROOT, out, __file__, False)
        report['cpu_environment'] = os.environ['ATEN_CPU_CAPABILITY']
        previous = sys.argv
        try:
            sys.argv = [str(ROOT / 'tests/pytorch_oracle.py'), str(out / 'NO_NATIVE_EXECUTION'),
                str(out / 'oracle-provenance.json'), str(ROOT / 'compatibility/pytorch-oracle-lock.json')]
            context = runpy.run_path(str(ROOT / 'tests/pytorch_oracle.py'), run_name='canonical933_f64_half_view_reference')
        finally:
            sys.argv = previous
        torch, provenance = context['torch'], context['PROVENANCE']
        assert provenance['status'] == 'PASS' and len(provenance['checks']) == 11 and all(provenance['checks'].values())
        assert torch.backends.cpu.get_cpu_capability() == 'AVX2' and torch.get_num_threads() == 1
        custody.finish_capture(capture)
        report['reference_custody'] = custody.capture(ROOT, out, __file__, torch, provenance, False, capture)
        report.update(Torch_executed=True, production_oracle_qualified=True, oracle_provenance=provenance,
                      cpu_capability='AVX2', torch_threads=1)
        rng = bytes(torch.get_rng_state().tolist())
        for dtype, native_dtype in ((torch.float16, 5), (torch.bfloat16, 6)):
            row = observe(torch, dtype, native_dtype, out)
            spec = CASES[len(report['rows'])]
            assert all(row[key] == value for key, value in spec.items())
            report['rows'].append(row)
            (out / ('dtype%d.json' % native_dtype)).write_text(json.dumps(row, indent=2, sort_keys=True) + '\n')
            assert bytes(torch.get_rng_state().tolist()) == rng
        custody.finish_reference(capture)
        assert all(identity(path) == inputs[str(path.resolve())] for path in files)
        report.update(status=STATUS, cases=2, inputs_unchanged=True, rng_unchanged=True, rng_sha256=sha(rng))
    except BaseException:
        if capture is not None:
            custody.finish_capture(capture)
        report.update(status='FAIL', production_oracle_qualified=False, error=traceback.format_exc())
    (out / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n')
    print(json.dumps({key: report.get(key) for key in ('status', 'cases', 'error')}), flush=True)
    return 0 if report['status'] == STATUS else 1


if __name__ == '__main__':
    raise SystemExit(main())
