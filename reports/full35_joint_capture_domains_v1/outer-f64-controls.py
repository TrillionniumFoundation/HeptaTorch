#!/usr/bin/env python3
"""Source/input boundary controls; never execute or mock the F64 numerical reader."""
import argparse
import copy
import gzip
import hashlib
import inspect
import json
from pathlib import Path
import sys
import types


def load(path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def audit(event, args):
    if event.startswith(('subprocess.', 'os.exec', 'os.spawn')) or event in (
            'os.system', 'os.fork', 'os.posix_spawn', 'ctypes.dlopen'):
        raise RuntimeError('no native/process execution in source boundary controls')
    if event == 'import' and str(args[0]).split('.')[0] == 'torch':
        raise RuntimeError('no Torch in source boundary controls')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert not args.output.exists()
    args.output.mkdir(parents=True)
    sys.addaudithook(audit)
    join = load(args.source, 'actual_joint_F64_outer_source_boundary')
    original_path = args.source.parent / 'f64_process_family_binding.py'
    original_raw = original_path.read_bytes()
    assert len(original_raw) == 20815 and join.sha(original_raw) == join.ORIGINAL
    original = load(original_path, 'unchanged_original_F64_reader_for_input_types')
    assert inspect.signature(join.verify) == inspect.signature(original.verify)
    inputs = original.StreamingInputs()
    inputs.bind(args.source.resolve())
    inputs.bind(original_path, join.ORIGINAL)
    candidate = args.candidate.resolve(strict=True)
    sources_path = candidate / join.EXTRA / 'joint_standard_process_sources.py'
    inputs.bind(sources_path, join.SOURCES)
    sources = load(sources_path, 'actual_three_source_full_inverse_for_outer_controls')
    proof = sources.verify_sources(candidate, inputs.bind)
    actual_source_inputs = dict(inputs.records)
    # This synthetic gate tests only the additional input-binding function.
    # It is not supplied to either complete verify() or any numerical reader.
    gate = dict(status='PASS_SOURCE_ADMISSION_ONLY', failures=[],
        stages=[dict(status='PASS_SOURCE_ADMISSION_ONLY', name='synthetic-source-' + str(i))
                for i in range(33)], original_group_count=35, original_case_count=16365,
        mandatory_f64_cases=1124, mandatory_f64_sessions=1175,
        source_sha256=proof['policy']['source_sha256'], native_sha256=proof['policy']['native_sha256'],
        inputs=copy.deepcopy(inputs.records))
    positive, rejected = [], []
    check = join.gate_binding(candidate, gate, proof, inputs.bind)
    positive.append(dict(name='all actual source inputs in explicitly synthetic gate', proof=check))

    def reject(name, call):
        try:
            call()
        except (ValueError, KeyError, TypeError, FileNotFoundError, NotADirectoryError) as error:
            rejected.append(dict(name=name, exception=type(error).__name__, message=str(error)))
        else:
            raise AssertionError('accepted negative control: ' + name)

    for relative in (*join.TARGETS, *(join.EXTRA + n for n in join.HELPERS),
                     join.EXTRA + 'joint-capture-policy.json'):
        damaged = copy.deepcopy(gate)
        del damaged['inputs'][str(candidate / relative)]
        reject('missing actual source-gate input ' + relative,
               lambda d=damaged: join.gate_binding(candidate, d, proof, inputs.bind))
    for field, value in (('bytes', True), ('sha256', '0' * 64), ('mode', 0o600)):
        damaged = copy.deepcopy(gate)
        target = str(candidate / join.TARGETS[0])
        assert damaged['inputs'][target][field] != value
        damaged['inputs'][target][field] = value
        reject('whole source-gate row ' + field,
               lambda d=damaged: join.gate_binding(candidate, d, proof, inputs.bind))
    for field in ('original_group_count', 'original_case_count', 'mandatory_f64_cases',
                  'mandatory_f64_sessions'):
        damaged = copy.deepcopy(gate)
        damaged[field] = float(damaged[field])
        reject('exact denominator scalar type ' + field,
               lambda d=damaged: join.gate_binding(candidate, d, proof, inputs.bind))
    for name, mutate in (
            ('original stage omitted', lambda d: d['stages'].pop()),
            ('original stage failed', lambda d: d['stages'][5].update(status='FAIL')),
            ('different original image', lambda d: d.update(native_sha256='0' * 64)),
            ('failed original source gate', lambda d: d.update(failures=['observed failure']))):
        damaged = copy.deepcopy(gate)
        mutate(damaged)
        reject(name, lambda d=damaged: join.gate_binding(candidate, d, proof, inputs.bind))
    for name, mutate in (
            ('missing complete constructor proof', lambda d: d['sources'].pop(join.TARGETS[1])),
            ('mismatched actual full constructor', lambda d: d['sources'][join.TARGETS[0]].update(actual_sha256='0'*64)),
            ('mismatched whole policy', lambda d: d.update(policy_sha256='0'*64)),
            ('old source gate claimed reusable', lambda d: d.update(new_same_source_gate_required=False))):
        damaged = copy.deepcopy(proof)
        mutate(damaged)
        reject(name, lambda d=damaged: join.gate_binding(candidate, gate, d, inputs.bind))

    prepared = args.output / 'synthetic-prepared'
    prepared.mkdir()
    fake_candidate = prepared / 'candidate'
    fake_candidate.mkdir()
    execute = args.output / 'synthetic-F64-output'
    execute.mkdir()
    report = execute / 'report.json'
    report.write_text('{"synthetic_source_control_only": true}\n')
    capture = args.output / 'synthetic-F64-capture'
    capture.mkdir()
    argv = [sys.executable, '-I', '-S', '-B', '/original/run_f64.py',
        '--prepared', str(prepared), '--source-gate', '/original/source-gate.json',
        '--expected-source-gate-sha256', '0' * 64, '--torch-python', '/original/python',
        '--oracle-lock', '/original/oracle.lock', '--output', str(execute)]
    parsed = original.original_arguments(argv)
    synthetic_policy = copy.deepcopy(proof['policy'])
    synthetic_policy['candidate'] = str(fake_candidate)
    synthetic_policy['domains']['f64'] = dict(transport_root=str(execute/'native'), capture_root=str(capture))
    dproof = join.domain_arguments(synthetic_policy, parsed, fake_candidate, report, capture)
    positive.append(dict(name='original argument shape and actual synthetic domain directories', proof=dproof))
    for flag, value in (('--prepared', str(args.output)), ('--output', str(args.output))):
        damaged = dict(parsed)
        damaged[flag] = value
        reject('independent original argument ' + flag,
            lambda d=damaged: join.domain_arguments(synthetic_policy, d, fake_candidate, report, capture))
    for field in ('capture_root', 'transport_root'):
        damaged = copy.deepcopy(synthetic_policy)
        damaged['domains']['f64'][field] = synthetic_policy['domains']['full35'][field]
        reject('other domain cannot stand for F64 ' + field,
            lambda d=damaged: join.domain_arguments(d, parsed, fake_candidate, report, capture))
    alias = args.output / 'candidate-alias'
    alias.symlink_to(fake_candidate, target_is_directory=True)
    reject('candidate symlink passed to domain join',
        lambda: join.domain_arguments(synthetic_policy, parsed, alias, report, capture))
    positive.append(dict(name='whole original reader and complete verify API unchanged',
        original_reader_bytes=len(original_raw), original_reader_sha256=join.sha(original_raw),
        parameter_signature=str(inspect.signature(original.verify))))
    after = sources.verify_sources(candidate, inputs.bind)
    assert join.same(proof, after)
    inputs.recheck()
    result = dict(schema='heptatorch.full35.joint-F64-outer-source-boundary-controls.v1',
        status='PASS_JOINT_F64_SOURCE_BOUNDARY_CONTROLS_ONLY', positive=len(positive),
        rejected=len(rejected), positive_controls=positive, rejection_controls=rejected,
        original_F64_reader_bytes=len(original_raw), original_F64_reader_sha256=join.sha(original_raw),
        complete_actual_three_source_readback=proof, actual_source_input_records=actual_source_inputs,
        complete_inputs=inputs.records, full_original_verify_invoked=False,
        full_original_verify_mocked=False, synthetic_gate_and_execution_domains=True,
        source33_executed=False, F64_executed=False, native_executed=False, Torch_executed=False,
        original35_qualified=False)
    raw = join.encoded(result)
    (args.output/'report.json').write_bytes(raw)
    (args.output/'report.json.gz').write_bytes(gzip.compress(raw, compresslevel=6, mtime=0))
    assert gzip.decompress((args.output/'report.json.gz').read_bytes()) == raw
    print(json.dumps(dict(status=result['status'], positive=len(positive), rejected=len(rejected),
        bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())), flush=True)


if __name__ == '__main__':
    main()
