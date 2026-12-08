#!/usr/bin/env python3
"""Capture real Torch alias/version/lifetime observations for the narrow owner fix."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import runpy
import sys
import traceback
import weakref

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tests'))
from numeric_predicates.reference import identity, tensor
import pinned_reference_custody as custody
spec = importlib.util.spec_from_file_location('half_owner_case_contract', HERE / 'cases.py')
cases = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cases)
STATUS = 'OBSERVED_HALF_VIEW_OWNER40'
sha = lambda raw: hashlib.sha256(raw).hexdigest()


def observe(torch, spec, out):
    dtype = getattr(torch, cases.DTYPES[spec['dtype']])
    raw = cases.raw_input(spec['dtype'], spec['base'])
    value = torch.frombuffer(bytearray(raw), dtype=dtype).clone() if raw else torch.empty((0,), dtype=dtype)
    values = {'root': value}
    root_identity, storage_identity = value._cdata, value.untyped_storage()._cdata
    weak = {'root': weakref.ref(value)}
    del value

    def snapshot(label):
        return dict(label=label, tensors={name: tensor(torch, value, out) for name, value in values.items()},
            aliases={name: dict(shared_original_storage=value.untyped_storage()._cdata == storage_identity,
                original_root_base=(value._base is None if name == 'root' else
                    value._base is not None and value._base._cdata == root_identity))
                for name, value in values.items()},
            actual_Torch_Tensor_liveness={name: item() is not None for name, item in weak.items()})

    stages = [snapshot('base')]
    operations = cases.operations(spec)
    for index, operation in enumerate(operations):
        name, kind = operation['name'], operation['kind']
        if kind == 'write':
            coordinates = tuple(0 for _ in values[name].shape)
            values[name][coordinates] = operation['numeric']
        elif kind == 'view':
            values[name] = values[operation['source']].as_strided(spec['shape'], spec['strides'], spec['offset'])
            weak[name] = weakref.ref(values[name])
            assert values[name]._base is not None and values[name]._base._cdata == root_identity
        else:
            assert kind == 'release'
            values.pop(name)
        stages.append(snapshot('%02d-%s-%s' % (index, kind, name)))
    assert not values and all(item() is None for item in weak.values())
    return dict(spec=spec, operations=operations, stages=stages, Torch_accepted=True,
                all_Torch_Tensors_released=True, host_expected_values_computed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / 'blobs').mkdir()
    assert Path.cwd().resolve() == ROOT and not sys.flags.optimize
    files = [Path(__file__), HERE / 'cases.py', ROOT / 'tests/numeric_predicates/reference.py',
        ROOT / 'tests/numeric_predicates/cases.py', ROOT / 'tests/numeric_predicates/__init__.py',
        ROOT / 'tests/pytorch_oracle.py', ROOT / 'compatibility/pytorch-oracle-lock.json',
        ROOT / 'compatibility/upstream-lock.json', ROOT / 'build/pytorch-install.json',
        ROOT / 'build/pytorch-reference-support-install.json', ROOT / 'tests/pinned_reference_custody.py',
        ROOT / 'compatibility/pytorch-reference-requirements.txt', Path(sys.executable).resolve()]
    files += custody.source_files(ROOT)
    inputs = {str(path.resolve()): identity(path) for path in files}
    report = dict(schema='heptatorch.half-view-owner.reference.v1', status='RUNNING', expected_cases=40,
        rows=[], failures=[], inputs=inputs, case_sha256=cases.CASE_SHA256,
        Torch_executed=False, native_executed=False, compiler_executed=False,
        host_expected_values_computed=False, production_oracle_qualified=False,
        allow_unverified_local=False, requested_cpu_capability='avx2',
        inherited_cpu_capability=os.environ.get('ATEN_CPU_CAPABILITY'),
        actual_process=dict(pid=os.getpid(), argv=list(sys.orig_argv), python=identity(sys.executable)),
        full_project_status='HOLD', full_pytorch_rewrite_complete=False)
    capture = None
    try:
        capture = custody.begin(ROOT, out, __file__, False)
        report['cpu_environment'] = os.environ['ATEN_CPU_CAPABILITY']
        previous = sys.argv
        try:
            sys.argv = [str(ROOT / 'tests/pytorch_oracle.py'), str(out / 'NO_NATIVE_EXECUTION'),
                str(out / 'oracle-provenance.json'), str(ROOT / 'compatibility/pytorch-oracle-lock.json')]
            context = runpy.run_path(str(ROOT / 'tests/pytorch_oracle.py'), run_name='half_owner_strict_reference')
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
        for index, spec in enumerate(cases.LEGAL):
            row = observe(torch, spec, out)
            report['rows'].append(row)
            (out / ('case-%03d.json' % index)).write_text(json.dumps(row, indent=2, sort_keys=True) + '\n')
            assert bytes(torch.get_rng_state().tolist()) == rng
        custody.finish_reference(capture)
        assert all(identity(path) == inputs[str(path.resolve())] for path in files)
        report.update(status=STATUS, cases=40, inputs_unchanged=True, rng_unchanged=True, rng_sha256=sha(rng))
    except BaseException:
        if capture is not None:
            custody.finish_capture(capture)
        report.update(status='FAIL', production_oracle_qualified=False, error=traceback.format_exc())
    (out / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n')
    print(json.dumps({key: report.get(key) for key in ('status', 'cases', 'error')}), flush=True)
    return 0 if report['status'] == STATUS else 1


if __name__ == '__main__':
    raise SystemExit(main())
