#!/usr/bin/env python3
"""Run the original native255 batch4080..4095 using every frozen Expm gate predicate."""
import argparse
import fcntl
import gc
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
FULL = HERE.parent / 'integrated_activation1247_expm1_qualification_v2'
ROOT = HERE.parents[2]
FIRST, STOP = 4080, 4096
PRODUCER = 'e09b665d23fe3cfe27321acf38c2786a1c4db7432228e2d09eeed3376c113168'
FULL_CONTRACT = '830798cabf52c4e374409e7c905e41d218814630eecc0b4b48d4df182c7f60a7'
SOURCE = '241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise AssertionError(message)


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, 'complete single-link target source')
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(after) and (expected is None or sha(raw) == expected),
         'stable complete target source identity')
    return raw


def load(path, expected, name):
    raw = read(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def capture_extra(state, output, path, expected):
    raw = read(path, expected)
    digest = sha(raw)
    row = dict(bytes=len(raw), sha256=digest, snapshot='source-inputs/' + digest + '.bin',
               mode=path.stat().st_mode & 0o777)
    sources = state['sources']
    need(str(path) not in sources or sources[str(path)] == row, 'one whole target input role')
    dest = output / row['snapshot']
    if dest.exists():
        need(read(dest) == raw, 'complete repeated target snapshot')
    else:
        with dest.open('xb') as stream:
            stream.write(raw)
        dest.chmod(0o400)
    sources[str(path)] = row


def run(args):
    state = native = None
    completed, processes = [], []
    common = None
    try:
        need(sys.version_info[:2] == (3, 12) and sys.flags.isolated
             and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,
             'original isolated unoptimized CPython3.12')
        read(Path(__file__).resolve(), args.expected_target_sha256)
        target_raw = read(HERE / 'source-contract.json', args.expected_target_contract_sha256)
        target = json.loads(target_raw)
        need(target['schema'] == 'heptatorch.expm1-preserve.original-native255-target.v1'
             and target['candidate_source_sha256'] == SOURCE
             and target['original_full_qualification_contract_sha256'] == FULL_CONTRACT
             and target['original_qualifier_sha256'] == PRODUCER
             and target['indices'] == list(range(FIRST, STOP))
             and target['first_case'] == FIRST and target['cases'] == STOP - FIRST == 16
             and target['native_processes'] == 1 and target['lifecycle_cases'] == 0
             and target['local_inputs']['qualify.py'] == args.expected_target_sha256,
             'exact independent original16-case batch scope')
        need(args.expected_qualifier_sha256 == PRODUCER
             and args.expected_source_contract_sha256 == FULL_CONTRACT,
             'entire original full producer identity')
        full = load(FULL / 'qualify.py', PRODUCER, 'expm1_preserve_complete_original_qualifier')
        common = full.common
        state = full.admit(args)
        strict, q, ctx, gate = (state[key] for key in ('strict', 'q', 'ctx', 'gate'))
        need(state['profile']['source_sha256'] == SOURCE, 'only the repaired actual source')
        rows = state['cases'][FIRST:STOP]
        need([row['index'] for row in rows] == target['indices']
             and state['cases_module'].digest(rows) == target['selected_cases_sha256']
             and sum(row['requires_grad'] for row in rows) == target['gradient_cases'],
             'entire exact original case positions and bytes')
        for name, expected in target['local_inputs'].items():
            capture_extra(state, args.output, HERE / name, expected)
        capture_extra(state, args.output, HERE / 'source-contract.json',
                      args.expected_target_contract_sha256)
        strict.dump(args.output / 'source-input-manifest.json', state['sources'])
        strict.progress(args.output, 'waiting-original-oracle-lock', cases=16, first_case=FIRST)
        with args.oracle_lock.open('a+b') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            torch = strict.start_oracle(state, args.output)
            owners = q.Owners(args.output)
            Capture = q.capture_session_class(ctx['wire'])
            counters = gate.counter()
            (args.output / 'expected').mkdir()
            native = Capture(args.build / 'heptatorch', args.output / 'native-255', owners)
            ctx['count'].initialize(ctx['prod'], ctx['wire'], native, ctx['Memory'], ctx['life'])
            with (args.output / 'actual-cases.jsonl').open('x') as stream:
                for position in range(FIRST, STOP):
                    case = state['cases'][position]
                    strict.dump(args.output / 'current-case.json', case)
                    expected = gate.observe(torch, strict, case, state['reference'],
                                            state['fixed_reference']['matrix'][position])
                    strict.dump(args.output / 'expected' / ('case-%04d.json' % position), expected)
                    actual = gate.execute(state, native, case, expected, counters)
                    stream.write(json.dumps(actual, sort_keys=True, allow_nan=False) + '\n')
                    stream.flush()
                    completed.append(position)
            need(completed == list(range(FIRST, STOP)), 'all original16 cases in the same child and order')
            strict.finish_session(native, ctx, args.output, processes, 'expm1-main', FIRST, 16)
            native = None
            receipt = strict.finish_oracle(state, args.output)
            need(len(processes) == 1 and processes[0]['first_case'] == FIRST
                 and processes[0]['cases'] == 16 and processes[0]['path'] == 'native-255',
                 'one original complete native255 batch')
            need(common.input_contract() == state['input_contract'],
                 'entire frozen6394 and42 input declarations unchanged')
            for name, expected in target['local_inputs'].items():
                read(HERE / name, expected)
            read(HERE / 'source-contract.json', args.expected_target_contract_sha256)
            gradients = target['gradient_cases']
            report = dict(
                schema='heptatorch.expm1-preserve.original-native255-target-report.v1',
                status='PASS_ORIGINAL_NATIVE255_CASES4080_TO4095',
                source_sha256=state['profile']['source_sha256'],
                native_sha256=state['profile']['native_sha256'], functions=state['profile']['functions'],
                source_contract_sha256=FULL_CONTRACT,
                target_source_contract_sha256=args.expected_target_contract_sha256,
                target_driver_sha256=args.expected_target_sha256,
                target_reader_sha256=target['local_inputs']['read_record.py'],
                input_contract_sha256=sha(read(FULL / 'input-contract.json')),
                indices=target['indices'], selected_cases_sha256=target['selected_cases_sha256'],
                first_case=FIRST, cases=16, gradient_cases=gradients, no_gradient_cases=16 - gradients,
                first_backwards=gradients, repeat_backwards=gradients,
                lifecycle_cases=0, lifecycle_successful_backwards=0, lifecycle_backward_refusals=0,
                extra_freed_saved_engine_diagnostics=0, stale_handle_refusals=0,
                matrix_and_lifecycle_backward_commands=2 * gradients, native_processes=1,
                matrix=state['input_contract']['matrix'], numerical_checks=counters,
                native_processes_sha256=sha(read(args.output / 'native-processes.json')),
                source_input_manifest_sha256=sha(read(args.output / 'source-input-manifest.json')),
                raw_F32_words_exact=True, finite_relative_tolerance=0, finite_absolute_tolerance=0,
                NaN_payload_bitwise_identity_claimed=True, NaN_sign_and_quiet_bit_exact=True,
                zero_classification_and_sign_exact=True, original_full_reference_observations_unchanged=True,
                frozen_reference_directory=state['fixed_reference']['directory'],
                native_direct_gradient_metadata_or_object_alias_observed=False,
                first_leaf_words_compared_to_independent_direct_reference=True,
                input_seed_output_leaf_aliases_observed=True,
                actual_first_and_repeated_leaf_metadata_observed=True,
                two_cold_builds_checked=True, frozen_input_matrix_unchanged=True,
                all_inputs_unchanged=True, reference_custody=receipt, owner_files=owners.records,
                native_executed=True, Torch_executed=True,
                whole_Owner_audits_at_all_matrix_phases=True,
                all_failed_outer_packets_preserve_entire_Owner=True,
                lifecycle_refusals_preserve_all_public_physical_storage_and_version=False,
                extra_engine_diagnostics_preserve_all_public_physical_state=False,
                independent_physical_readback_completed=False,
                qualification_of_other_candidates_transferred=False,
                full6394_and42_native_qualification_claimed=False, full_pytorch_rewrite_complete=False)
            strict.dump(args.output / 'report.json', report)
            print(json.dumps({key: report[key] for key in
                  ('status', 'source_sha256', 'native_sha256', 'first_case',
                   'cases', 'first_backwards', 'repeat_backwards', 'native_processes')},
                  sort_keys=True), flush=True)
    except BaseException:
        original = traceback.format_exc()
        cleanup = {}
        if native is not None:
            try:
                native.finish()
                cleanup['native_finish'] = 'COMPLETE_NORMAL_EXIT_AND_EOF'
            except BaseException:
                cleanup['native_finish_error'] = traceback.format_exc()
        if state is not None and 'wheel' in state:
            try:
                cleanup['strict_reference_finalization'] = state['strict'].finish_oracle(state, args.output)
            except BaseException:
                cleanup['strict_reference_finalization_error'] = traceback.format_exc()
        if args.output.is_dir() and common is not None:
            common.dump(args.output / 'failure.json',
                        dict(status='FAIL', traceback=original, completed_cases=len(completed),
                             completed_indices=completed, cleanup=cleanup, partial_run_qualified=False))
        raise


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ('build', 'second-build', 'output', 'oracle-lock', 'reference-directory'):
        ap.add_argument('--' + name, type=lambda s: Path(s).resolve(), required=True)
    for name in ('expected-first-build-sha256', 'expected-second-build-sha256',
                 'expected-qualifier-sha256', 'expected-source-contract-sha256',
                 'expected-target-sha256', 'expected-target-contract-sha256'):
        ap.add_argument('--' + name, required=True)
    run(ap.parse_args())
