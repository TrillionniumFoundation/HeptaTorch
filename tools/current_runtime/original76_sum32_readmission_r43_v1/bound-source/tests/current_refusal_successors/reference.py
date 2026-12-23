#!/usr/bin/env python3
"""Observe fourteen original unary and factory controls through unchanged strict Torch custody."""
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
from typed_relu.reference import setup
import pinned_reference_custody as custody
from current_refusal_successors.cases import CASES, CASE_SHA256, producer_files

STATUS = 'OBSERVED_EXPLICIT_CURRENT_REFUSAL_SUCCESSORS14'
sha = lambda raw: hashlib.sha256(raw).hexdigest()

def observe(torch, spec, out, rng):
    source=setup(torch,spec["input"])
    before=tensor(torch,source,out)
    source_weak=weakref.ref(source)
    if spec["kind"]=="factory":
        result=setup(torch,spec["input"]).requires_grad_(True)
    else:
        assert spec["kind"]=="unary"
        result=getattr(torch,spec["torch_operation"])(source)
    result_weak=weakref.ref(result)
    row=dict(spec=spec,input=before,result=tensor(torch,result,out),accepted=True,
        fresh_tensor=result._cdata!=source._cdata,
        fresh_storage=result.untyped_storage()._cdata!=source.untyped_storage()._cdata,
        gradient_is_none=result.grad is None,old_refusal_credited=False)
    assert row["fresh_tensor"] and row["fresh_storage"] and row["gradient_is_none"]
    assert row["result"]["requires_grad"] is (spec["kind"]=="factory")
    assert row["result"]["is_leaf"] is True and row["result"]["history_present"] is False
    assert tensor(torch,source,out)==before
    del source
    assert source_weak() is None
    row["after_source_release"]=tensor(torch,result,out)
    assert row["after_source_release"]==row["result"]
    del result
    assert result_weak() is None and bytes(torch.get_rng_state().tolist())==rng
    row.update(source_unchanged=True,source_released=True,result_released=True,rng_unchanged=True,
        host_expected_values_computed=False)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / 'blobs').mkdir()
    assert Path.cwd().resolve() == ROOT and not sys.flags.optimize
    files = producer_files(ROOT, sys.executable) + custody.source_files(ROOT)
    inputs = {str(path.resolve()): identity(path) for path in files}
    assert inputs[str(ROOT / 'tests/pytorch_oracle.py')]['sha256'] == custody.SUPPORT
    assert inputs[str(ROOT / 'compatibility/pytorch-oracle-lock.json')]['sha256'] == custody.LOCK
    report = dict(schema='heptatorch.original35.current-refusal-successor-reference.v1', status='RUNNING',
        expected_cases=14, case_sha256=CASE_SHA256, rows=[], failures=[], inputs=inputs,
        Torch_executed=False, native_executed=False, compiler_executed=False,
        host_expected_values_computed=False, production_oracle_qualified=False,
        allow_unverified_local=False, reference_observations_only=True, requested_cpu_capability='avx2',
        inherited_cpu_capability=os.environ.get('ATEN_CPU_CAPABILITY'),
        actual_process=dict(pid=os.getpid(), argv=list(sys.orig_argv), python=identity(sys.executable)),
        original405_and776_cases_modified=False, original405_and776_control_positions_retained=True,
        old_unary_refusals_all_passed=False, full_project_status='HOLD', full_pytorch_rewrite_complete=False)
    capture = None
    try:
        capture = custody.begin(ROOT, out, __file__, False)
        report['cpu_environment'] = os.environ['ATEN_CPU_CAPABILITY']
        previous = sys.argv
        try:
            sys.argv = [str(ROOT / 'tests/pytorch_oracle.py'), str(out / 'NO_NATIVE_EXECUTION'),
                str(out / 'oracle-provenance.json'), str(ROOT / 'compatibility/pytorch-oracle-lock.json')]
            context = runpy.run_path(str(ROOT / 'tests/pytorch_oracle.py'), run_name='original35_current_refusal_successor_reference')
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
        for index, spec in enumerate(CASES):
            row = dict(index=index, **observe(torch, spec, out, rng))
            report['rows'].append(row)
            (out / ('case-%02d.json' % index)).write_text(json.dumps(row, indent=2, sort_keys=True) + '\n')
        custody.finish_reference(capture)
        assert all(identity(path) == inputs[str(path.resolve())] for path in files)
        report.update(status=STATUS, cases=14, inputs_unchanged=True, rng_unchanged=True, rng_sha256=sha(rng))
    except BaseException:
        if capture is not None:
            custody.finish_capture(capture)
        report.update(status='FAIL', production_oracle_qualified=False, error=traceback.format_exc())
    (out / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n')
    print(json.dumps({key: report.get(key) for key in ('status', 'cases', 'error')}), flush=True)
    return 0 if report['status'] == STATUS else 1

if __name__ == '__main__':
    raise SystemExit(main())
