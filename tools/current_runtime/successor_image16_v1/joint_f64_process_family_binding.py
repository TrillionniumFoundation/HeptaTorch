#!/usr/bin/env python3
"""Conjoin the unchanged complete F64 reader with both frozen capture domains.

The original 20,815-byte reader still performs every physical, numerical,
Owner, independent process and V5 journal assertion. This outer reader proves
the additional three complete constructor derivations and their actual source
gate inputs before and after invoking that unchanged reader. It starts no
process and does not transfer a source gate or qualification between trees.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
PREFIX = 'tools/current_runtime/successor_admission/'
EXTRA = 'tools/current_runtime/successor_image16_v1/'
ORIGINAL = '1f64dae91dae43cdb8d897fa62c7973f630671af662c1593e41140a04b63f8c7'
SOURCES = '1e55729d057cc666f14c99a0301ac856801bd50f7414bbc2960b5bb183c5a785'
DOMAINS = '75570f31070611d4f646e9277ee04e48f9b3371976257e3b6f7369aa0b6add5a'
TARGETS = ('tests/half_logical/native.py', 'tests/logical_reductions/native.py',
           'tests/public_f64_logical/native.py')
HELPERS = ('joint_standard_process_sources.py', 'joint_capture_domains.py',
           'full35_standard_process_sources.py', 'full35_standard_process_identity.py',
           'resource_process_identity.py')


def need(value, message):
    if not value:
        raise ValueError('complete joint F64 source and process join: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def strict(raw):
    def pairs(rows):
        need(len(rows) == len(dict(rows)), 'no duplicate complete JSON field')
        return dict(rows)
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def same(left, right):
    return encoded(left) == encoded(right)


def load(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def source_paths():
    return [Path(__file__).resolve(), HERE / 'f64_process_family_binding.py',
            HERE / 'joint_standard_process_sources.py', HERE / 'joint_capture_domains.py']


def domain_arguments(policy, arguments, candidate, execution_report, capture_root):
    """Bind independently supplied original argv to its sole observation domain."""
    candidate, execution_report, capture_root = map(Path,
        (candidate, execution_report, capture_root))
    for path in (candidate, execution_report, capture_root):
        need(path.is_absolute() and path.resolve(strict=True) == path
             and not path.is_symlink(), 'canonical existing actual execution path')
    need(candidate.is_dir() and execution_report.is_file() and capture_root.is_dir(),
         'the complete actual repository, original report and capture directory')
    need(policy['candidate'] == str(candidate), 'same frozen candidate in both domains')
    need(arguments['--output'] == str(execution_report.parent)
         and str(Path(arguments['--prepared']) / 'candidate') == str(candidate),
         'the exact original coordinator output and prepared repository')
    row = policy['domains']['f64']
    need(row['transport_root'] == str(execution_report.parent / 'native')
         and row['capture_root'] == str(capture_root),
         'the F64 coordinator uses only its predeclared native and capture roots')
    return dict(prepared=arguments['--prepared'], output=arguments['--output'],
        capture_root=str(capture_root), transport_root=row['transport_root'],
        source_gate=arguments['--source-gate'],
        source_gate_sha256=arguments['--expected-source-gate-sha256'])


def gate_binding(candidate, gate, source_proof, bind):
    """Require the original source gate to have bound every added source input."""
    candidate = Path(candidate)
    need(type(gate) is dict and gate['status'] == 'PASS_SOURCE_ADMISSION_ONLY'
         and gate['failures'] == [] and type(gate['stages']) is list and len(gate['stages']) == 33
         and all(type(row) is dict and row['status'] == 'PASS_SOURCE_ADMISSION_ONLY'
                 for row in gate['stages']), 'all complete original33 stages passed')
    for name, expected in (('original_group_count', 35), ('original_case_count', 16365),
                           ('mandatory_f64_cases', 1124), ('mandatory_f64_sessions', 1175)):
        need(type(gate[name]) is int and gate[name] == expected,
             'every original source gate denominator, including scalar type')
    need(source_proof['status'] == 'PASS_ALL_THREE_JOINT_STANDARD_SOURCE_INVERSES_ONLY'
         and set(source_proof['sources']) == set(TARGETS)
         and source_proof['new_same_source_gate_required'] is True,
         'the complete three-source reconstruction is independently available')
    policy = source_proof['policy']
    need(gate['source_sha256'] == policy['source_sha256']
         and gate['native_sha256'] == policy['native_sha256'],
         'the source gate and both observation domains use the same complete image')
    wanted = [*TARGETS, *(EXTRA + name for name in HELPERS),
        EXTRA + 'joint-capture-policy.json', PREFIX + 'run-config.json',
        PREFIX + 'derivations.json', PREFIX + 'actual-profile.json',
        PREFIX + 'original-inputs.json',
        'tools/current_runtime/canonical972_admission/metadata/rewrite.py']
    rows = {}
    for relative in wanted:
        path = candidate / relative
        raw = bind(path)
        observed = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(path.stat().st_mode))
        need(str(path) in gate['inputs'] and same(gate['inputs'][str(path)], observed),
             'the same new original source gate read this entire input and mode: ' + relative)
        rows[relative] = observed
    for relative in TARGETS:
        need(rows[relative]['sha256'] == source_proof['sources'][relative]['actual_sha256'],
             'actual complete constructor source agrees with its recomputed inverse')
    need(rows[EXTRA + 'joint-capture-policy.json']['sha256'] == source_proof['policy_sha256']
         and rows[EXTRA + 'joint_standard_process_sources.py']['sha256'] == SOURCES
         and rows[EXTRA + 'joint_capture_domains.py']['sha256'] == DOMAINS,
         'all frozen policy and source-checker bytes belong to this exact source gate')
    return dict(status='PASS_COMPLETE_JOINT_INPUTS_IN_SAME_ORIGINAL33_GATE',
        source_inputs=rows, original_group_count=35, original_case_count=16365,
        mandatory_f64_cases=1124, mandatory_f64_sessions=1175,
        source_gate_transferred=False)


def verify(candidate, execution_report, capture_root, trace_directory, *,
           profile_path, observer_source_path, consumer_source_path,
           expected_root_argv, expected_root_cwd):
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated original Python3.12 predicates')
    original_path = HERE / 'f64_process_family_binding.py'
    original_raw = original_path.read_bytes()
    need(len(original_raw) == 20815 and sha(original_raw) == ORIGINAL,
         'the complete original F64 final reader is byte-identical, not adapted')
    original = load(original_path, original_raw, 'joint_unchanged_complete_F64_reader')
    inputs = original.StreamingInputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(original_path, ORIGINAL)
    candidate = Path(candidate).resolve(strict=True)
    execution_report = Path(execution_report).resolve(strict=True)
    capture_root = Path(capture_root).resolve(strict=True)
    args = original.original_arguments(expected_root_argv)
    source_path = candidate / EXTRA / 'joint_standard_process_sources.py'
    domains_path = candidate / EXTRA / 'joint_capture_domains.py'
    sources = load(source_path, inputs.bind(source_path, SOURCES),
                   'joint_actual_three_complete_source_reader')
    domains = load(domains_path, inputs.bind(domains_path, DOMAINS),
                   'joint_actual_complete_capture_policy')
    before = sources.verify_sources(candidate, inputs.bind)
    policy_path = candidate / EXTRA / 'joint-capture-policy.json'
    policy = domains.read_policy(policy_path, before['policy_sha256'], inputs.bind)
    args_proof = domain_arguments(policy, args, candidate, execution_report, capture_root)
    gate_path = Path(args['--source-gate']).resolve(strict=True)
    gate = strict(inputs.bind(gate_path, args['--expected-source-gate-sha256']))
    gate_proof = gate_binding(candidate, gate, before, inputs.bind)
    # The unchanged reader repeats all original physical/numerical/Owner,
    # process-birth/wire and hardware-journal predicates on the same originals.
    complete = original.verify(candidate, execution_report, capture_root, trace_directory,
        profile_path=profile_path, observer_source_path=observer_source_path,
        consumer_source_path=consumer_source_path, expected_root_argv=expected_root_argv,
        expected_root_cwd=expected_root_cwd)
    need(complete['status'] == 'PASS_COMPLETE_F64_ORIGINAL_PHYSICAL_AND1175_FAMILY_PROCESS_JOIN'
         and type(complete['cases']) is int and complete['cases'] == 1124
         and type(complete['native_sessions']) is int and complete['native_sessions'] == 1175
         and complete['source_gate_sha256'] == args['--expected-source-gate-sha256']
         and complete['original35_qualified'] is False,
         'the entire unchanged reader passed for the same mandatory original population')
    population = complete['complete_original_process_population']
    domain_proof = domains.verify_population(policy_path, before['policy_sha256'], 'f64',
        population['original_transports'], population, inputs.bind)
    after = sources.verify_sources(candidate, inputs.bind)
    need(same(before, after), 'all three full source proofs remain identical after every original reader')
    need(same(gate_proof, gate_binding(candidate,
        strict(inputs.bind(gate_path, args['--expected-source-gate-sha256'])), after, inputs.bind)),
        'same source gate and all complete bound input records after the original reader')
    inputs.bind(original_path, ORIGINAL)
    inputs.recheck()
    return dict(schema='heptatorch.full35.joint-complete-F64-process-family-join.v1',
        status='PASS_JOINT_F64_COMPLETE_ORIGINAL_REPLAY_AND_FROZEN_DOMAINS',
        cases=1124, native_sessions=1175, source_sha256=complete['source_sha256'],
        native_sha256=complete['native_sha256'], actual_build_sha256=complete['actual_build_sha256'],
        source_gate_sha256=complete['source_gate_sha256'], original_reader_sha256=ORIGINAL,
        original_reader_bytes=20815, original_reader_unchanged=True,
        complete_joint_source_readback=after, complete_new_source_gate_binding=gate_proof,
        complete_original_argument_domain=args_proof, complete_domain_population=domain_proof,
        complete_original_F64_result=complete, all_inputs_unchanged=True,
        inputs=inputs.records, physical_input_identities=inputs.identities,
        complete_input_reads=inputs.complete_reads, input_payloads_retained_in_reader_cache=False,
        native_executed_by_this_reader=False, Torch_executed_by_this_reader=False,
        prior_source_gate_transferred=False, original35_qualified=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ('candidate', 'execution-report', 'capture-root', 'trace-directory', 'profile-path',
                 'observer-source-path', 'consumer-source-path', 'original-argv', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--original-cwd')
    args = parser.parse_args()
    need(not args.output.exists(), 'one new complete gzip result path')
    original_path = HERE / 'f64_process_family_binding.py'
    original_raw = original_path.read_bytes()
    need(sha(original_raw) == ORIGINAL, 'whole unchanged original reader before audit installation')
    original = load(original_path, original_raw, 'joint_F64_original_audit_policy')
    sys.addaudithook(original.audit)
    argv = strict(args.original_argv.read_bytes())
    result = verify(args.candidate, args.execution_report, args.capture_root, args.trace_directory,
        profile_path=args.profile_path, observer_source_path=args.observer_source_path,
        consumer_source_path=args.consumer_source_path, expected_root_argv=argv,
        expected_root_cwd=args.original_cwd)
    raw = encoded(result)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('xb') as file:
        file.write(gzip.compress(raw, compresslevel=6, mtime=0))
    need(gzip.decompress(args.output.read_bytes()) == raw, 'complete result gzip CRC and EOF readback')
    print(json.dumps(dict(status=result['status'], cases=1124, native_sessions=1175,
        complete_report_bytes=len(raw), complete_report_sha256=sha(raw))), flush=True)


if __name__ == '__main__':
    main()
