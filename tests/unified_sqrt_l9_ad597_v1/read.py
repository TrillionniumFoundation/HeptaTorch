#!/usr/bin/env python3
"""Independently consume all597 requests, responses, complete Owners and gradients."""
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
    p.add_argument('--records', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 'isolated complete pure reader with all predicates')
    records, out = args.records.resolve(strict=True), args.output.absolute()
    binding.need(not out.is_relative_to(records) and not records.is_relative_to(out), 'independent pure output')
    out.mkdir(parents=True, exist_ok=False)
    attempts = []
    def audit(event, arguments):
        if event in {'subprocess.Popen', 'os.system', 'os.exec', 'os.posix_spawn', 'os.posix_spawnp', 'os.fork', 'os.forkpty'}:
            attempts.append(event)
            raise RuntimeError('no process during complete F64 AD pure replay')
        if event == 'import' and arguments and (arguments[0] == 'torch' or arguments[0].startswith('torch.')):
            raise RuntimeError('no Torch during complete F64 AD pure replay')
    sys.addaudithook(audit)
    result = dict(schema='heptatorch.f64-unary-autograd2474.complete-raw-replay.v1', status='FAIL_INCOMPLETE',
        native_executed=False, Torch_executed=False, original_records_modified=False,
        original_numerical_failure_reclassified=False, host_expected_values_computed=False)
    inputs = None
    try:
        initial = json.loads((records / 'report.json').read_bytes())
        inputs = binding.initialize(Path(initial['observer_source']))
        inventory = binding.census(records, inputs)
        native_raw = inputs.bind(records / 'report.json'); report = json.loads(native_raw)
        binding.need(report == initial, 'initial same whole original report')
        binding.need(report['schema'] == 'heptatorch.f64-unary-autograd2474.native.v1'
            and report['status'] in ('PASS_COMPLETE_ACTUAL_F64_AD597', 'FAIL')
            and report['cases'] == len(report['results']) == 597
            and report['source_sha256'] == binding.SOURCE and report['native_sha256'] == binding.IMAGE
            and report['all_inputs_unchanged'] is True and report['native_executed'] is True
            and report['Torch_executed'] is False and report['actual_Torch_reference_admitted'] is True,
            'whole original597 native report and complete execution')
        evidence.recorded_inputs(report, inputs)
        config = argparse.Namespace(**{name: Path(report[name]) for name in
            ('repository', 'observer_source', 'reference_source', 'build_report', 'source_package')})
        context = binding.configure(config, inputs)
        build, proof = context['build'], context['proof']
        binding.need(proof == json.loads(inputs.bind(records / 'complete-build-before.json', report['complete_build_before']['sha256']))
            == json.loads(inputs.bind(records / 'complete-build-after.json', report['complete_build_after']['sha256'])),
            'same complete build before and after native and fresh pure execution')
        binding.need(report['comparison_contract'] == context['contract'], 'same frozen numerical contract')
        reference = evidence.read_reference(Path(report['reference_suite']), context, inputs)
        binding.need(report['reference_report'] == reference['report_identity'] and report['population'] == reference['report']['population'],
                     'same complete actual Torch reference')
        original = context['original']; wire = original.load_wire(context['repository'], inputs.bind)
        _, Replay = context['sessions']
        totals = dict(frames=0, owner_reads=0, mapping_reads=0, checks=0)
        failures, numerical_failures, structural_failures, replayed = [], [], [], []
        logical_owner_bytes = owner_files = 0
        for row, saved in zip(reference['report']['rows'], report['results']):
            directory = records / ('case-%04d' % row['index'])
            binding.need(saved == json.loads(inputs.bind(directory / 'observation.json'))
                and saved['index'] == row['index'] and saved['name'] == directory.name, 'entire original per-case report')
            session = Replay(build / 'heptatorch', wire, directory, inputs.bind)
            observer = original.Observer(session, wire, reference)
            observed = dict(index=row['index'], name=directory.name, status='FAIL_INCOMPLETE')
            try:
                observed['result'] = engine.execute(observer, row, context['compare'])
                observed['status'] = 'PASS' if observed['result']['accepted'] else 'FAIL_NUMERICAL'
            except BaseException as error:
                observed.update(status='FAIL_STRUCTURAL', error=dict(type=type(error).__name__, message=str(error)))
            observed['finish'] = session.finish(); observed['frame_endpoints'] = session.frame_endpoints
            observed['checks'] = observer.checks
            expected = dict(saved)
            if 'error' in expected:
                expected['error'] = {key: expected['error'][key] for key in ('type', 'message')}
            binding.need(observed == expected, 'every numerical result, failure, frame and whole Owner endpoint reproduced')
            binding.need(len(observed['frame_endpoints']) == observed['finish']['frames'], 'both full Owner endpoints on every frame')
            owners = json.loads(inputs.bind(directory / 'owners.json'))
            names = {value['sha256'] + '.owner.xz' for value in owners}
            binding.need(names == {path.name for path in directory.glob('*.owner.xz')}, 'all and only whole recorded Owner archives')
            logical_owner_bytes += sum(value['length'] for value in owners); owner_files += len(names)
            for key in ('frames', 'owner_reads', 'mapping_reads'):
                totals[key] += observed['finish'][key]
            totals['checks'] += observer.checks
            if observed['status'] != 'PASS':
                failures.append(row['index'])
                (numerical_failures if observed['status'] == 'FAIL_NUMERICAL' else structural_failures).append(row['index'])
            replayed.append(observed)
            if row['index'] % 32 == 0:
                print(json.dumps(dict(replayed=row['index'] + 1, original_status=saved['status'])), flush=True)
        binding.need(all(report[key] == value for key, value in totals.items()) and failures == report['failures']
            and numerical_failures == report['numerical_failures'] and structural_failures == report['structural_failures']
            and engine.summarize(replayed) == report['summary'], 'whole original histogram, failure set and physical census')
        numerical_qualified = not failures
        binding.need((report['status'] == 'PASS_COMPLETE_ACTUAL_F64_AD597') == numerical_qualified,
                     'original numerical failure is never reclassified')
        _, after = binding.admit(config.build_report, config.source_package, context['reader'], inputs)
        binding.need(after == proof and binding.census(records, inputs) == inventory, 'all original build and physical evidence unchanged')
        inputs.recheck()
        binding.need(not attempts and 'torch' not in sys.modules, 'no native process or Torch during independent replay')
        result.update(status='PASS_COMPLETE_F64_AD597_RAW_REPLAY', original_native_status=report['status'],
            numerical_qualified=numerical_qualified, original_report=binding.identity(native_raw), cases=597,
            counts=totals, failures=failures, numerical_failures=numerical_failures, structural_failures=structural_failures,
            comparison_contract=context['contract'], summary=report['summary'], complete_native_inventory=inventory,
            complete_files_read=len(inventory), complete_file_bytes=sum(value['bytes'] for value in inventory.values()),
            complete_owner_archives=owner_files, complete_owner_observation_bytes=logical_owner_bytes,
            every_frame_has_both_complete_Owner_endpoints=True, all_inputs_unchanged=True, complete_build=proof,
            complete_actual_reference_inventory=reference['complete_reference_inventory'])
    except BaseException as error:
        result.update(status='FAIL', error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    result['inputs'] = inputs.records if inputs is not None else {}
    result['process_launch_attempts'] = attempts
    binding.save(out / 'report.json', result)
    print(json.dumps({key: result.get(key) for key in ('status', 'cases', 'numerical_qualified', 'counts', 'complete_files_read', 'error')}), flush=True)
    return 0 if result['status'] == 'PASS_COMPLETE_F64_AD597_RAW_REPLAY' else 1

if __name__ == '__main__':
    raise SystemExit(main())
