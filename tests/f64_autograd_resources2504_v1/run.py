#!/usr/bin/env python3
"""Actual F64 AD2504 allocation boundaries and full raw replay of unchanged predicates."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
import resources

HERE = Path(__file__).resolve().parent
NUMERICAL = Path('/data/heptatorch-26f138-f64ad597-retained2504-v1/source/tests/f64_autograd_retained_numerical_v1')
REPOSITORY = Path('/data/heptatorch-26f138-f64trans2448-relu776-v1/repository')
OBSERVER = Path('/data/heptatorch-26f138-f64math2448-wide-v2/source/tests/f64_transcendental_wide_v1')
REFERENCE_SOURCE = Path('/data/heptatorch-26f138-f64ad597-reference-v3/source/tests/f64_unary_autograd_qualification_v1')
REFERENCE = Path('/data/heptatorch-26f138-f64ad597-reference-v3/actual-v1')
CANDIDATE = Path('/data/heptatorch-26f138-f64-autograd-retained2504-candidate01')
FIXED_BINDING = 'a4359a6d55d2f888b8dad59e8736bb78fb25e0357df1a65abf76258cd8beb490'
FIXED_ENGINE = '390ca85b3bbe77d7a57d560b222681a17f1ea5e774e704232163694741ef8d3b'
FIXED_EVIDENCE = '296209c21cb6c75043b367ab4e06b47e6093eca2f858e8c10a3a6ce0de8d37ff'
POPULATION = '0465dbd76b18ffdf5daa22afcf86d937a4b6951931e8b6f355dadb703601d2f3'


def need(value, rule):
    if not value:
        raise ValueError(rule)


def load(path, name, expected):
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == expected, 'complete frozen ordinary F64 module')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec'), module.__dict__)
    need(path.read_bytes() == raw, 'entire imported original source unchanged')
    return module


def select(plan, context, reference):
    need(plan['schema'] == 'heptatorch.f64-autograd2504.resource-population.v1'
         and plan['actual_reference_population_sha256'] == POPULATION
         and plan['selected_before_native_resource_execution'] is True,
         'complete population fixed before actual resource execution')
    chosen = []
    for operation in (12, 13, 14, 15):
        candidates = [row for row in context['fixed']['cases']
            if row['operations'] == [operation] and 0 < len(row['logical_words']) <= 8
            and all(((word >> 52) & 2047) not in (0, 2047) for word in row['logical_words'])
            and all(((word >> 52) & 2047) not in (0, 2047)
                    for seed in row['gradient_seeds'][:2] for word in seed)]
        need(candidates, 'each declared finite literal fixture exists in the original population')
        chosen.append(min(candidates, key=lambda row: (len(row['logical_words']), row['index'])))
    need(chosen == plan['selected'] and [row['index'] for row in chosen] == [25, 150, 236, 348],
         'independent entire literal recipe selection; no observed native result participates')
    need(len(plan['cases']) == 9, 'one transaction-entry plus four first and four held-gradient boundaries')
    wanted = [dict(kind='transaction-entry', reference_index=25, target_backward=0, free_storage=None)]
    wanted += [dict(kind=kind, reference_index=row['index'], target_backward=index, free_storage=0)
               for kind, index in [('first-backward', 0), ('replace-held-gradients', 1)] for row in chosen]
    need(plan['cases'] == wanted, 'complete fixed nine-case resource plan')
    result = []
    for case in wanted:
        row = reference['report']['rows'][case['reference_index']]
        need(row['spec'] == context['fixed']['cases'][case['reference_index']], 'entire original actual recipe')
        result.append((dict(case, operation=row['spec']['operations'][0]), row))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--mode', choices=('native', 'replay'), required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--native', type=Path)
    parser.add_argument('--numerical-source', type=Path, default=NUMERICAL)
    parser.add_argument('--repository', type=Path, default=REPOSITORY)
    parser.add_argument('--observer-source', type=Path, default=OBSERVER)
    parser.add_argument('--reference-source', type=Path, default=REFERENCE_SOURCE)
    parser.add_argument('--reference', type=Path, default=REFERENCE)
    parser.add_argument('--build-report', type=Path, default=CANDIDATE / 'paired-v1/report.json')
    parser.add_argument('--source-package', type=Path, default=CANDIDATE / 'source/tools/current_runtime/f64_autograd_retained_v1')
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'unoptimized isolated resource execution and complete physical replay')
    need((args.native is not None) == (args.mode == 'replay'), 'pure reader selects one existing native root')
    args.output.mkdir(parents=True, exist_ok=False)
    binding = load(args.numerical_source / 'binding.py', 'binding', FIXED_BINDING)
    inputs = binding.initialize(args.observer_source)
    context = binding.configure(args, inputs)
    engine = binding.module(args.numerical_source / 'engine.py', 'f64_resource2504_unchanged_math_engine', inputs, FIXED_ENGINE)
    evidence = binding.module(args.numerical_source / 'evidence.py', 'f64_resource2504_complete_original_reference', inputs, FIXED_EVIDENCE)
    reference = evidence.read_reference(args.reference, context, inputs)
    original = context['original']
    wire = original.load_wire(context['repository'], inputs.bind)
    helpers = resources.configure(original, wire, inputs)
    allocation_contract = helpers['error_contract'].verify(args.build_report)
    for path in sorted(HERE.iterdir()):
        need(path.is_file() and not path.is_symlink(), 'complete flat fixed resource package')
        inputs.bind(path)
    plan = json.loads(inputs.bind(HERE / 'plan.json'))
    cases = select(plan, context, reference)
    binary = context['build'] / 'heptatorch'
    before = context['proof']
    binding.save(args.output / 'build-before.json', before)
    source_proof = dict(helpers=helpers['proofs'], unchanged_original_engine_sha256=FIXED_ENGINE,
        unchanged_original_reference_reader_sha256=FIXED_EVIDENCE,
        complete_original_numerical_predicates_unchanged=True,
        allocation_contract=allocation_contract, plan=binding.identity(inputs.bind(HERE / 'plan.json')))
    binding.save(args.output / 'source-proof.json', source_proof)
    prior = inventory = None
    if args.mode == 'replay':
        args.native = args.native.resolve(strict=True)
        need(not args.output.resolve().is_relative_to(args.native), 'independent output outside every original record')
        inventory = binding.census(args.native, inputs)
        prior = json.loads(inputs.bind(args.native / 'report.json'))
        need(prior['plan'] == plan and prior['source_proof'] == source_proof
             and prior['build_before'] == prior['build_after'] == before,
             'the same complete original population/source/products precede pure replay')
    Live, Replay = context['sessions']

    class ResourceLive(Live):
        def poll(self):
            return self.s.poll()

    results, sessions, errors, numeric_failures = [], [], [], []
    for index, (case, row) in enumerate(cases):
        relative = 'case-%02d' % index
        directory = (args.output if args.mode == 'native' else args.native) / relative
        session = (ResourceLive if args.mode == 'native' else Replay)(binary, wire, directory, inputs.bind)
        n = resources.hook_observer(original, session, wire, reference, helpers, case)
        if args.mode == 'native':
            run = helpers['Runner'](session, n, directory)
            expected = None
        else:
            expected = json.loads(inputs.bind(directory / 'observation.json'))
            run = helpers['replay_class'](session, n)(directory, before)
        n.run = run
        saved = dict(index=index, case=case, status='FAIL_INCOMPLETE')
        try:
            # Prime the persistent descriptor page before measuring the exact
            # retained baseline. These literal bytes are no numerical oracle.
            primer = n.create(0, [], struct.pack('<I', 0x3f800000), False)
            n.one(41, primer)
            baseline = run.memory('before-original-engine')
            reserved = {str(kind): baseline.live_rows(kind) for kind in range(1, 9)}
            need(not reserved['1'] and not reserved['7'], 'no starting public Tensor or Generator')
            actual = engine.execute(n, row, context['compare'])
            after = run.memory('after-complete-original-engine')
            final = {str(kind): after.live_rows(kind) for kind in range(1, 9)}
            need(final == reserved, 'every live row in all eight Owner tables reclaimed to the exact reserved baseline')
            need(len(run.resource_records) == 1 and n.backward_index == 3,
                 'one actual allocation refusal and all three original successful backward operations')
            saved.update(status='PASS' if actual['accepted'] else 'FAIL_NUMERICAL', result=actual,
                         resources=run.resource_records, all_eight_tables_before=reserved,
                         all_eight_tables_after=final, all_graph_and_held_gradients_reclaimed=True)
            if not actual['accepted']:
                numeric_failures.append(index)
        except BaseException as error:
            saved.update(status='FAIL_INCOMPLETE', error=dict(type=type(error).__name__, message=str(error),
                                                            traceback=traceback.format_exc()))
            errors.append(index)
        finally:
            if args.mode == 'native':
                run.finish()
                ended = dict(finish=run.finished, frame_endpoints=session.frame_endpoints,
                             resource_rollbacks=run.rollback_frames, address_space_events=run.limit_events,
                             mapping_points=run.mapping_points)
            else:
                recovered = run.finish(expected['session'])
                ended = dict(finish=run.finished, frame_endpoints=session.frame_endpoints,
                             resource_rollbacks=run.rollback_frames, address_space_events=run.limit_events,
                             mapping_points=run.mapping_points)
            saved['session'] = ended
            saved['checks'] = n.checks
            if args.mode == 'native':
                binding.save(directory / 'observation.json', saved)
            else:
                need(saved == expected, 'whole unchanged numerical and resource observation reproduced from original raw bytes')
            sessions.append(dict(directory=relative, **ended,
                                 complete_owner_bytes=sum(value['length'] for value in session.owners)))
        results.append(saved)
        print(json.dumps(dict(index=index, case=case, status=saved['status'], error=saved.get('error'))), flush=True)
    _, after = binding.admit(args.build_report, args.source_package, context['reader'], inputs)
    need(after == before, 'all source inverses and both full cold products unchanged')
    inputs.recheck()
    binding.save(args.output / 'build-after.json', after)
    totals = dict(cases=len(results), actual_allocation_refusals=sum(len(row.get('resources', [])) for row in results),
        complete_backwards=sum(row.get('result', {}).get('backward_calls', 0) for row in results),
        frames=sum(row['finish']['frames'] for row in sessions),
        owner_reads=sum(row['finish']['owner_reads'] for row in sessions),
        resource_rollbacks=sum(row['resource_rollbacks'] for row in sessions),
        complete_owner_bytes=sum(row['complete_owner_bytes'] for row in sessions))
    if not errors:
        need(totals['cases'] == totals['actual_allocation_refusals'] == totals['resource_rollbacks'] == 9
             and totals['complete_backwards'] == 27, 'complete fixed actual OOM/recovery/backward census')
    report = dict(schema='heptatorch.f64-autograd2504.resource-nine.v1',
        status=('PASS_NATIVE_F64_AD2504_NINE_RESOURCE_RECOVERIES' if not errors and not numeric_failures
                else 'FAIL_NUMERICAL' if not errors else 'FAIL_INCOMPLETE'),
        mode=args.mode, plan=plan, source_proof=source_proof, build_before=before, build_after=after,
        reference_report=reference['report_identity'], complete_reference_inventory=reference['complete_reference_inventory'],
        results=results, sessions=sessions, counts=totals, failures=errors, numerical_failures=numeric_failures,
        numerical_summary=engine.summarize(results), inputs=inputs.records,
        native_executed=args.mode == 'native', Torch_executed=False, host_expected_values_computed=False,
        complete_original_numerical_predicates_unchanged=True, internal_specific_allocation_instruction_qualified=False,
        failed_PyTorch_backward_atomicity_qualified=False, original_evidence_modified=False,
        complete_source_and_products_unchanged=True, full_pytorch_rewrite_complete=False)
    if args.mode == 'replay':
        need(report['counts'] == prior['counts'] and results == prior['results']
             and report['numerical_summary'] == prior['numerical_summary'], 'entire original result and all counts reconstructed')
        need(binding.census(args.native, inputs) == inventory, 'every original native file remains unchanged')
        report.update(status='PASS_COMPLETE_F64_AD2504_RESOURCE_RAW_READBACK',
                      original_native_status=prior['status'], original_inventory=inventory,
                      complete_original_files=len(inventory), complete_original_physical_bytes=sum(row['bytes'] for row in inventory.values()),
                      original_numerical_failures_preserved=True, prlimit_executed_by_reader=False)
    binding.save(args.output / 'report.json', report)
    print(json.dumps(dict(status=report['status'], counts=totals, failures=errors,
                          numerical_failures=numeric_failures)), flush=True)
    return 0 if args.mode == 'replay' or not errors and not numeric_failures else 1


if __name__ == '__main__':
    raise SystemExit(main())
