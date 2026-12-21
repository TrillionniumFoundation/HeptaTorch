#!/usr/bin/env python3
"""Run all597 fresh actual-Torch AD graphs with complete physical observations."""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding
import engine
import evidence

def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    names = ('repository', 'observer-source', 'reference-source', 'build-report', 'source-package', 'reference-suite', 'output')
    for name in names:
        p.add_argument('--' + name, type=Path, required=True)
    args = p.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 'isolated native gate with all predicates enabled')
    out = args.output.absolute()
    binding.need(all(not out.is_relative_to(path.resolve()) and not path.resolve().is_relative_to(out)
        for path in (args.reference_suite, args.source_package, HERE)), 'independent fresh native output')
    out.mkdir(parents=True, exist_ok=False)
    inputs = binding.initialize(args.observer_source)
    result = dict(schema='heptatorch.f64-unary-autograd2474.native.v1', status='FAIL_INCOMPLETE', results=[],
        failures=[], numerical_failures=[], structural_failures=[], native_executed=False, Torch_executed=False,
        host_expected_values_computed=False, source_sha256=binding.SOURCE, native_sha256=binding.IMAGE,
        frames=0, owner_reads=0, mapping_reads=0, checks=0,
        **{name.replace('-', '_'): str(getattr(args, name.replace('-', '_')).resolve()) for name in names if name != 'output'})
    try:
        context = binding.configure(args, inputs)
        before, build = context['proof'], context['build']
        binding.save(out / 'complete-build-before.json', before)
        inputs.bind(out / 'complete-build-before.json')
        reference = evidence.read_reference(args.reference_suite, context, inputs)
        result.update(reference_report=reference['report_identity'], population=reference['report']['population'],
            comparison_contract=context['contract'], actual_Torch_reference_admitted=True)
        original = context['original']
        wire = original.load_wire(context['repository'], inputs.bind)
        Live, _ = context['sessions']
        for row in reference['report']['rows']:
            index = row['index']; directory = out / ('case-%04d' % index)
            saved = dict(index=index, name=directory.name, status='FAIL_INCOMPLETE')
            session = observer = None
            try:
                session = Live(build / 'heptatorch', wire, directory, inputs.bind)
                result['native_executed'] = True
                observer = original.Observer(session, wire, reference)
                saved['result'] = engine.execute(observer, row, context['compare'])
                saved['status'] = 'PASS' if saved['result']['accepted'] else 'FAIL_NUMERICAL'
            except BaseException as error:
                saved.update(status='FAIL_STRUCTURAL', error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
            finally:
                if session is not None:
                    try:
                        saved['finish'] = session.finish()
                        saved['frame_endpoints'] = session.frame_endpoints
                        binding.need(len(saved['frame_endpoints']) == saved['finish']['frames'], 'both complete Owner endpoints on every frame')
                    except BaseException as error:
                        saved.update(status='FAIL_STRUCTURAL', finish_error=dict(type=type(error).__name__, message=str(error)))
                saved['checks'] = observer.checks if observer else 0
                if directory.exists():
                    binding.save(directory / 'observation.json', saved)
            result['results'].append(saved); result['checks'] += saved['checks']
            for key in ('frames', 'owner_reads', 'mapping_reads'):
                result[key] += saved.get('finish', {}).get(key, 0)
            if saved['status'] != 'PASS':
                result['failures'].append(index)
                result['numerical_failures' if saved['status'] == 'FAIL_NUMERICAL' else 'structural_failures'].append(index)
            if index % 16 == 0 or saved['status'] != 'PASS':
                print(json.dumps(dict(index=index, status=saved['status'], error=saved.get('error'),
                    mismatches=sum(len(v['numerical']['mismatches']) for v in saved.get('result', {}).get('comparisons', [])))), flush=True)
        _, after = binding.admit(args.build_report, args.source_package, context['reader'], inputs)
        binding.save(out / 'complete-build-after.json', after)
        binding.need(after == before, 'every whole build input/product and source proof unchanged')
        inputs.bind(out / 'complete-build-after.json'); inputs.recheck()
        result.update(cases=len(result['results']), summary=engine.summarize(result['results']), all_inputs_unchanged=True,
            complete_build_before=binding.identity(inputs.bind(out / 'complete-build-before.json')),
            complete_build_after=binding.identity(inputs.bind(out / 'complete-build-after.json')),
            every_native_frame_has_both_complete_Owner_endpoints=not result['structural_failures'])
        result['status'] = 'PASS_COMPLETE_ACTUAL_F64_AD597' if len(result['results']) == 597 and not result['failures'] else 'FAIL'
    except BaseException as error:
        result.update(status='FAIL', error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    result['inputs'] = inputs.records
    binding.save(out / 'report.json', result)
    print(json.dumps({k: result.get(k) for k in ('status', 'cases', 'frames', 'owner_reads', 'failures', 'summary', 'error')}), flush=True)
    return 0 if result['status'] == 'PASS_COMPLETE_ACTUAL_F64_AD597' else 1

if __name__ == '__main__':
    raise SystemExit(main())
