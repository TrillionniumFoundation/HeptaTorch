#!/usr/bin/env python3
"""Strict40 Torch alias cases plus96 owner faults and4 complete rollback controls."""
import argparse
import ast
import contextlib
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent.parent / 'half_view_owner_audit'
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tests'))
from numeric_predicates.run import Inputs
from current_runtime_process import execute as execute_process

ROLE = 'tools/current_runtime/half_view_owner_audit/reference.py'
sha = lambda raw: hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def derive(raw, substitutions, changed):
    result = raw
    for before, after in substitutions:
        before, after = before.encode(), after.encode()
        need(result.count(before) == 1, 'unique explicit admission substitution')
        result = result.replace(before, after, 1)
    inverse = result
    for before, after in reversed(substitutions):
        before, after = before.encode(), after.encode()
        need(inverse.count(after) == 1, 'unique explicit admission inverse')
        inverse = inverse.replace(after, before, 1)
    need(inverse == raw, 'whole original admission file inverse')
    def functions(source):
        lines = source.decode().splitlines(keepends=True)
        return {n.name: ''.join(lines[n.lineno - 1:n.end_lineno]).encode() for n in ast.parse(source).body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    old, new = functions(raw), functions(result)
    need(old.keys() == new.keys() and {n for n in old if old[n] != new[n]} == set(changed),
         'all original non-admission function bodies preserved')
    return result, dict(original_sha256=sha(raw), derived_sha256=sha(result),
        whole_file_inverse_exact=True, changed_functions=sorted(changed),
        unchanged_function_sha256={n: sha(old[n]) for n in old if n not in changed},
        substitutions=[dict(before=a, after=b) for a, b in substitutions], native_execution_performed=False)


def readers(inputs, out, args):
    contract = json.loads(inputs.bind(HERE / 'reader-contract.json'))
    need(contract['schema'] == 'heptatorch.half-view-owner-reader-contract.v1', 'fixed original reader contract')
    originals = {relative: inputs.bind(ROOT / relative, pin) for relative, pin in contract['original_inputs'].items()}
    custody_raw, custody_proof = derive(originals['tests/pinned_reference_custody.py'], [
        ("require(script_relative.startswith('tests/') and script_relative.endswith('/reference.py')\n            and '..' not in PurePosixPath(script_relative).parts,'fixed reference script role')",
         "require(((script_relative.startswith('tests/') and script_relative.endswith('/reference.py'))\n             or script_relative == _owner_reference_role)\n            and '..' not in PurePosixPath(script_relative).parts,'fixed reference script role')"),
        ("parent_script==bind(repo/PurePosixPath(script_relative).with_name('run.py'))",
         "parent_script==bind(_owner_runner_path)"),
        ("parent['script']['path']==paths['repository']+'/'+str(PurePosixPath(script_relative).with_name('run.py'))",
         "parent['script']['path']==str(_owner_runner_path)"),
    ], {'read'})
    build_raw, build_proof = derive(originals['tools/current_runtime/qualification.py'], [
        ('PROFILE_PATH = ROOT / "tools/current_runtime/source/manifest.json"', 'PROFILE_PATH = _owner_manifest_path'),
        ('IMAGE = PROFILE["expected_native_sha256"]', 'IMAGE = _owner_expected_image'),
        ('unit["object_sha256"] == entry["expected_object_sha256"]', 'unit["object_sha256"] == _owner_expected_objects[name]'),
    ], {'admit_build'})
    derived = out / 'derived'
    derived.mkdir()
    for name, raw in (('custody.py', custody_raw), ('qualification.py', build_raw)):
        (derived / name).write_bytes(raw)
        inputs.bind(derived / name, sha(raw))
    save(out / 'reader-transition.json', dict(custody=custody_proof, build=build_proof))
    inputs.bind(out / 'reader-transition.json')
    custody = types.ModuleType('pinned_reference_custody')
    custody.__dict__.update(__file__=str(ROOT / 'tests/pinned_reference_custody.py'),
        _owner_reference_role=ROLE, _owner_runner_path=Path(__file__).resolve())
    exec(compile(custody_raw, str(derived / 'custody.py'), 'exec'), custody.__dict__)
    sys.modules['pinned_reference_custody'] = custody
    built = json.loads(inputs.bind(args.build_directory / 'build.json', args.expected_build_sha256))
    manifest_paths = [Path(path) for path, row in built['inputs'].items()
                      if Path(path).name == 'manifest.json' and row['sha256'] == built['manifest_sha256']]
    if args.source_root is not None:
        profile_path = args.source_root.resolve(strict=True) / 'manifest.json'
        need(profile_path in manifest_paths, 'actual source manifest is a bound build input')
    else:
        need(len(manifest_paths) == 1, 'one actual source manifest in the pinned build receipt')
        profile_path = manifest_paths[0]
    admission = types.ModuleType('half_owner_actual_cold_build_admission')
    admission.__dict__.update(__file__=str(ROOT / 'tools/current_runtime/qualification.py'),
        _owner_manifest_path=profile_path, _owner_expected_image=args.expected_native_sha256,
        _owner_expected_objects={row['name']: row['object_sha256'] for row in built['units']})
    exec(compile(build_raw, str(derived / 'qualification.py'), 'exec'), admission.__dict__)
    admitted = admission.admit_build(args.build_directory, inputs.bind, args.expected_build_sha256)
    need(admitted == built and admitted['source_sha256'] == args.expected_source_sha256
        and admitted['native_sha256'] == args.expected_native_sha256
        and admitted['functions'] == 1009 and len(admitted['units']) == 21,
        'same explicitly pinned complete current build, all21 objects and native tools')
    return custody, admitted


def read_reference(directory, execution, inputs, custody, cases):
    raw = inputs.bind(directory / 'report.json')
    report = json.loads(raw)
    need(report['schema'] == 'heptatorch.half-view-owner.reference.v1'
        and report['status'] == 'OBSERVED_HALF_VIEW_OWNER40'
        and report['expected_cases'] == report['cases'] == len(report['rows']) == 40
        and report['case_sha256'] == cases.CASE_SHA256 and report['failures'] == []
        and report['Torch_executed'] is report['production_oracle_qualified'] is report['inputs_unchanged'] is True
        and report['rng_unchanged'] is True and report['allow_unverified_local'] is False
        and report['native_executed'] is report['compiler_executed'] is report['host_expected_values_computed'] is False
        and report['requested_cpu_capability'] == report['cpu_environment'] == 'avx2'
        and report['cpu_capability'] == 'AVX2' and report['torch_threads'] == 1
        and report['full_project_status'] == 'HOLD' and report['full_pytorch_rewrite_complete'] is False,
        'complete fresh strict40 Torch observations')
    provenance = custody.read(ROOT, directory, execution, report, inputs.bind, ROLE, allow=False)
    need(provenance['original_eleven_checks_recomputed_from_raw_inputs'] is True,
         'original eleven wheel provenance checks remain mandatory')
    for spelling, record in report['inputs'].items():
        path = Path(spelling)
        value = inputs.bind(path, record['sha256'])
        need(record == dict(path=str(path), bytes=len(value), sha256=sha(value), mode=stat.S_IMODE(path.stat().st_mode)),
             'complete unchanged actual reference input and mode')
    def blob(item):
        need(set(item) == {'path', 'bytes', 'sha256'} and item['path'] == 'blobs/' + item['sha256'] + '.bin',
             'one content-addressed complete Torch observation')
        value = inputs.bind(directory / item['path'], item['sha256'])
        need(len(value) == item['bytes'], 'complete actual Torch storage or logical bytes')
        return value
    for index, (spec, row) in enumerate(zip(cases.LEGAL, report['rows'])):
        need(row == json.loads(inputs.bind(directory / ('case-%03d.json' % index)))
            and row['spec'] == spec and row['operations'] == cases.operations(spec)
            and row['Torch_accepted'] is row['all_Torch_Tensors_released'] is True
            and row['host_expected_values_computed'] is False
            and len(row['stages']) == len(row['operations']) + 1,
            'all frozen geometry, mutation and release operations observed in exact order')
        known, public = {'root'}, {'root'}
        labels = ['base'] + ['%02d-%s-%s' % (i, op['kind'], op['name']) for i, op in enumerate(row['operations'])]
        for at, stage in enumerate(row['stages']):
            if at:
                op = row['operations'][at - 1]
                if op['kind'] == 'view':
                    known.add(op['name']); public.add(op['name'])
                elif op['kind'] == 'release':
                    public.remove(op['name'])
            alive = set(public)
            if public:
                alive.add('root')
            need(stage['label'] == labels[at] and set(stage['tensors']) == set(stage['aliases']) == public
                and stage['actual_Torch_Tensor_liveness'] == {name: name in alive for name in known},
                'independent weak references constrain every public and retained true-root lifetime')
            for name, value in stage['tensors'].items():
                need(value['dtype'] == 'torch.' + cases.DTYPES[spec['dtype']]
                    and value['element_size'] == cases.WIDTHS[spec['dtype']]
                    and value['requires_grad'] is value['history_present'] is value['retains_grad'] is False
                    and value['is_leaf'] is True and value['is_view'] is (name != 'root')
                    and stage['aliases'][name] == dict(shared_original_storage=True, original_root_base=True),
                    'exact independently observed no-AD aliases and dtype')
                blob(value['logical']); blob(value['storage'])
        base = row['stages'][0]['tensors']['root']
        need(blob(base['logical']) == blob(base['storage']) == cases.raw_input(spec['dtype'], spec['base']),
             'independent actual Torch input equals the declared literal native input')
    return dict(report=report, report_sha256=sha(raw), blob=blob, custody=provenance)


def execute_plan(native, binary, output, plan, wire, reference, inputs, replay=False):
    name, function, parameters = plan
    result = dict(name=name, status='FAIL', original_native_process_observed=False)
    session = observer = None
    try:
        session = (native.Replay if replay else native.Live)(binary, wire, output / name, inputs.bind)
        need(type(session.pid) is int and session.pid > 0, 'actual native process identity')
        result['original_native_process_observed'] = True
        observer = native.Observer(session, wire, reference)
        result.update(result=function(observer, *parameters), status='PASS')
    except BaseException:
        result['error'] = traceback.format_exc()
    finally:
        if session is not None:
            try:
                result['finish'] = session.finish()
            except BaseException:
                result.update(status='FAIL', finish_error=traceback.format_exc())
        result['checks'] = observer.checks if observer is not None else 0
    if not replay:
        save(output / name / 'observation.json', result)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build-directory', type=Path, required=True)
    p.add_argument('--expected-build-sha256', required=True)
    p.add_argument('--source-root', type=Path)
    p.add_argument('--expected-source-sha256', required=True)
    p.add_argument('--expected-native-sha256', required=True)
    p.add_argument('--parent-source', type=Path, required=True)
    p.add_argument('--expected-parent-sha256', required=True)
    p.add_argument('--torch-python', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--oracle-lock', type=Path)
    args = p.parse_args()
    need(not sys.flags.optimize and sys.flags.isolated, 'isolated Python with all original assertions')
    args.build_directory = args.build_directory.resolve(strict=True)
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    inputs = Inputs()
    project = load(Path(__file__).resolve().with_name('owner_admission.py'), 'half_owner_narrow_native_projection')
    cases = load(HERE / 'cases.py', 'half_owner_frozen_cases')
    for path in sorted(HERE.iterdir()):
        if path.is_file() and path.suffix in ('.py', '.json', '.hepta'):
            inputs.bind(path)
    for path in project.verify_inputs(ROOT):
        inputs.bind(path)
    inputs.bind(Path(__file__).resolve())
    inputs.bind(Path(__file__).with_name('runner-derivation.json'))
    parent = inputs.bind(args.parent_source.resolve(strict=True), args.expected_parent_sha256)
    source = inputs.bind(args.build_directory / 'runtime.hepta', args.expected_source_sha256)
    proof = project.verify(parent, source)
    custody, built = readers(inputs, out, args)
    native = load(HERE / 'native.py', 'half_owner_actual_native_comparisons')
    save(out / 'owner-source-transition.json', native.owner_proof())
    save(out / 'frozen-plan.json', dict(counts=cases.COUNTS, case_sha256=cases.CASE_SHA256,
        legal=cases.LEGAL, fault_controls=cases.FAULTS, declared_before_native_execution=True))
    report = dict(schema='heptatorch.half-view-owner.native.v1', status='FAIL', **cases.COUNTS,
        source_sha256=args.expected_source_sha256, native_sha256=args.expected_native_sha256,
        actual_build_sha256=args.expected_build_sha256, functions=built['functions'], native_objects=21,
        case_sha256=cases.CASE_SHA256, source_proof=proof, results=[], failures=[], checks=0,
        frames=0, owner_reads=0, mapping_reads=0, native_executed=False, Torch_executed=False,
        complete_raw_physical_replay=False, original927_failed_run_rewritten=False,
        canonical35_plus1124_credit=False, full_project_status='HOLD', full_pytorch_rewrite_complete=False)
    lock_context = args.oracle_lock.open('a+b') if args.oracle_lock else contextlib.nullcontext()
    try:
        with lock_context as lock:
            if lock is not None:
                fcntl.flock(lock, fcntl.LOCK_EX)
            reference_directory, execution = out / 'reference', out / 'reference-execution'
            execution.mkdir()
            supervisor = load(ROOT / 'tests/current_runtime_process.py', 'half_owner_reference_supervisor')
            argv = [str(args.torch_python.absolute()), '-B', str(HERE / 'reference.py'), '--output', str(reference_directory)]
            process = custody.supervise(supervisor, argv, execution, 300, ROOT, inputs.bind)
            save(execution / 'process.json', process)
            reference = read_reference(reference_directory, execution, inputs, custody, cases)
            report.update(Torch_executed=True, reference_sha256=reference['report_sha256'], strict_reference_qualified=True)
            wire = native.load_wire(ROOT, inputs.bind)
            plans = native.recipes(reference)
            for at, plan in enumerate(plans):
                result = execute_plan(native, args.build_directory / 'heptatorch', out, plan, wire, reference, inputs)
                report['results'].append(result)
                report['native_executed'] |= result['original_native_process_observed']
                report['checks'] += result['checks']
                for field in ('frames', 'owner_reads', 'mapping_reads'):
                    report[field] += result.get('finish', {}).get(field, 0)
                if result['status'] != 'PASS':
                    report['failures'].append(result['name'])
                if (at + 1) % 20 == 0 or result['status'] != 'PASS':
                    print(json.dumps(result if result['status'] != 'PASS' else {k: result[k] for k in ('name', 'status', 'checks')}), flush=True)
            if len(report['results']) == 140 and not report['failures']:
                for plan, result in zip(plans, report['results']):
                    saved = json.loads(inputs.bind(out / plan[0] / 'observation.json'))
                    replay = execute_plan(native, args.build_directory / 'heptatorch', out, plan, wire, reference, inputs, True)
                    need(saved == result == replay, 'every complete native frame/owner/mapping/EOF predicate replayed: ' + plan[0])
                report['complete_raw_physical_replay'] = True
                report['status'] = 'PASS_HALF_VIEW_OWNER_FIX_ONLY'
            inputs.recheck()
            report['all_inputs_unchanged'] = True
    except BaseException:
        report['error'] = traceback.format_exc()
    report.update(inputs=inputs.records, elapsed_seconds=time.monotonic() - started)
    save(out / 'report.json', report)
    print(json.dumps({k: report.get(k) for k in ('status', 'legal_cases', 'fault_controls', 'rollback_controls', 'native_sessions', 'frames', 'checks', 'failures', 'error')}), flush=True)
    return 0 if report['status'] == 'PASS_HALF_VIEW_OWNER_FIX_ONLY' else 1


if __name__ == '__main__':
    raise SystemExit(main())
