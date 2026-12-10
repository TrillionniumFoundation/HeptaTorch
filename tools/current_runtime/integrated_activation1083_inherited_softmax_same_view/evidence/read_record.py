#!/usr/bin/env python3
"""Replay all saved same-view predicates, preserving each actual failure and terminal audit."""
import argparse
from collections import OrderedDict
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parents[2]
FROZEN_REPLAY = 'fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea'
ORIGINAL_REPLAY_NATIVE = 'cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c'
CONFIGS = {
    'integrated_activation1083_inherited_same_view': {
        'gate': '04046915fe4d039b05a62e2baf8aef616a1ab6447161f1fa405eaf9ceeff0f0c',
        'cases': '098479a27a2993192c7f5067c43a740f437484fd165ac8c61ea71a388330916a',
        'count': 60,
    },
    'integrated_activation1083_inherited_softmax_same_view': {
        'gate': 'bc34ea07196b61d77d8c67300941d38e21ef68ffb3566e02513daf74a234830b',
        'cases': '872990f296e3c33b5e373b16f7aa1dd3c0c06dbe9de38d61823fa5bc64fde0c8',
        'count': 12,
    },
}

def need(value, message):
    if not value:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(path, name, expected):
    raw = Path(path).read_bytes()
    need(sha(raw) == expected, 'complete pinned replay module: ' + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module

def dump(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')

def normalize(value):
    return json.loads(json.dumps(value, sort_keys=True, allow_nan=False))

def census(directory):
    rows = set()
    for path in directory.rglob('*'):
        need(not path.is_symlink(), 'no execution-evidence symbolic link')
        if path.is_file():
            rows.add(str(path.relative_to(directory)))
        else:
            need(path.is_dir(), 'no special execution-evidence file')
    return rows

def pure_audit(event, arguments):
    if event in ('subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.posix_spawnp',
                 'os.fork', 'os.forkpty', 'resource.prlimit', 'resource.setrlimit'):
        raise RuntimeError('pure same-view reader refuses live execution or limit changes')
    if event == 'import' and arguments and (arguments[0] == 'torch' or arguments[0].startswith('torch.')):
        raise RuntimeError('pure same-view reader refuses Torch import')
    if event == 'open' and arguments and isinstance(arguments[0], (str, bytes)):
        spelling = arguments[0].decode() if isinstance(arguments[0], bytes) else arguments[0]
        if spelling == '/proc' or spelling.startswith('/proc/'):
            raise RuntimeError('pure same-view reader refuses live process observations')

def run(args):
    need(sys.implementation.name == 'cpython' and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and __debug__ and 'torch' not in sys.modules,
         'pure isolated unoptimized CPython3.12 -I -S -B')
    sys.addaudithook(pure_audit)
    directory = args.directory.resolve(strict=True)
    source_directory = args.source_directory.resolve(strict=True)
    need(source_directory.parent == ROOT / 'tools/current_runtime' and source_directory.name in CONFIGS,
         'one of the two exact unchanged expanded same-view fixture packages')
    selected = CONFIGS[source_directory.name]
    FROZEN_GATE = selected['gate']
    FROZEN_CASES = {'all': selected['cases']}
    expected_cases = selected['count']
    output = args.output.absolute()
    need(output.resolve() == output and output != directory and directory not in output.parents,
         'fresh reader output outside immutable actual execution')
    output.mkdir(parents=True, exist_ok=False)
    sys.pycache_prefix = str(output / 'NO_BYTECODE_CACHE')
    library_path = ROOT / 'tools/current_runtime/empty_saved_view_lifetime/validation/replay.py'
    lib = load(library_path, 'same_view_original_physical_replay', FROZEN_REPLAY)
    try:
        lib.read(library_path, FROZEN_REPLAY)
        this = lib.read(Path(__file__).resolve())
        report = lib.jsonfile(directory / 'report.json', args.expected_report_sha256)
        operator = report['operator']
        need(operator in FROZEN_CASES and report['schema'] == 'heptatorch.inherited-same-view-mutation-reforward.actual-diagnostic.v1'
             and report['cases'] == expected_cases and report['passed'] + report['failed'] == expected_cases
             and report['first_gate_failures_saved_before_terminal_audit'] is True
             and report['native_executed'] is report['Torch_executed'] is True
             and report['both_complete_cold_builds_and_source_inverse_checked'] is True
             and report['full_native_qualification_claimed'] is False
             and report['independent_readback_completed'] is False
             and report['prior_qualification_extended'] is False
             and report['full_pytorch_rewrite_complete'] is False,
             'complete bounded actual same-view diagnostic report')
        need(report['status'] == ('DIAGNOSTIC_COMPLETED' if report['passed'] == expected_cases
                                 else 'DIAGNOSTIC_COMPLETED_WITH_NATIVE_GATE_FAILURES'),
             'original diagnostic status retains native failures')
        own = lib.jsonfile(source_directory / 'source-contract.json', report['source_contract_sha256'])
        need(own['schema'] == 'heptatorch.inherited-same-view-mutation-reforward.source.v1'
             and own['cases_per_operator'] == 6 and own['total_cases'] == expected_cases
             and own['inputs']['gate.py'] == FROZEN_GATE
             and own['generated_cases_sha256'] == FROZEN_CASES,
             'complete unchanged gate and all original six-case fixture identities')
        need(own['inputs']['evidence/read_record.py'] == sha(this)
             and Path(__file__).resolve() == source_directory / 'evidence/read_record.py',
             'this complete pure reader was frozen into the actual producer source contract')
        custody_summary = report['reference_custody']
        need(custody_summary['installed_before_members'] == custody_summary['installed_after_members'] == 12567
             and len(custody_summary['original_eleven_checks']) == 11
             and all(value is True for value in custody_summary['original_eleven_checks'].values()),
             'all eleven actual reference checks and both complete installed-wheel inventories')

        actual_files = census(directory)
        evidence_manifest = {}
        for relative in sorted(actual_files):
            raw = lib.read(lib.inside(directory, relative))
            evidence_manifest[relative] = dict(bytes=len(raw), sha256=sha(raw))
        sources = lib.jsonfile(directory / 'source-input-manifest.json', report['source_input_manifest_sha256'])
        snapshots = set()
        for spelling, row in sources.items():
            need(set(row) == {'bytes', 'sha256', 'mode', 'snapshot'}
                 and row['snapshot'] == 'source-inputs/' + row['sha256'] + '.bin',
                 'complete producer source-snapshot record')
            frozen = lib.read(lib.inside(directory, row['snapshot']), row['sha256'])
            current = lib.read(Path(spelling), row['sha256'])
            need(frozen == current and len(current) == row['bytes']
                 and stat.S_IMODE(Path(spelling).stat().st_mode) == row['mode'],
                 'every actual source and build input still matches its captured complete bytes/mode')
            snapshots.add(row['snapshot'])
        need({name for name in actual_files if name.startswith('source-inputs/')} == snapshots,
             'all and only original source snapshots')

        def pinned(path, role, expected=None):
            path = Path(path).resolve(strict=True)
            need(str(path) in sources, 'loaded module belongs to the actual producer source closure')
            digest = sources[str(path)]['sha256']
            need(expected is None or digest == expected, 'predeclared complete source identity')
            lib.read(path, digest)
            return load(path, role, digest)

        need(sources[str(source_directory / 'source-contract.json')]['sha256'] == report['source_contract_sha256'],
             'actual source contract was captured before execution')
        for name, digest in own['inputs'].items():
            need(sources[str(source_directory / name)]['sha256'] == digest,
                 'all original same-view producer sources were captured')
            lib.read(source_directory / name, digest)
        gate = pinned(source_directory / 'gate.py', 'same_view_original_complete_gate', FROZEN_GATE)
        producer = pinned(source_directory / 'qualify.py', 'same_view_original_producer', own['inputs']['qualify.py'])
        registry = lib.jsonfile(source_directory / 'registry.json', own['inputs']['registry.json'])
        entry = registry['candidates'][operator]
        source, native_sha, functions = (entry[key] for key in ('source_sha256', 'native_sha256', 'functions'))
        need(all(report[key] == entry[key] for key in ('source_sha256', 'native_sha256', 'functions')),
             'actual report uses exactly the original registered native candidate')
        candidate = ROOT / entry['directory']
        lib.read(candidate / 'source-contract.json', entry['contract_sha256'])
        project = pinned(candidate / 'project.py', 'same_view_original_source_project', entry['project_sha256'])
        if 'admission_directory' in entry:
            admission = ROOT / entry['admission_directory']
            admission_contract = lib.jsonfile(admission / 'source-contract.json', entry['admission_contract_sha256'])
            need(sources[str(admission / 'source-contract.json')]['sha256'] == entry['admission_contract_sha256'],
                 'integrated admission contract captured by actual producer')
            main_gate = pinned(admission / 'qualify.py', 'same_view_original_integrated_admission', entry['qualifier_sha256'])
        else:
            main_gate = pinned(candidate / 'qualify_main.py', 'same_view_original_component_admission', entry['qualifier_sha256'])
        q = pinned(ROOT / 'tools/current_runtime/empty_saved_view_lifetime/qualify.py',
                   'same_view_original_capture_helpers', main_gate.HELPERS)
        ctx = q.helpers()
        strict = pinned(ROOT / 'tools/current_runtime/parameterized_elu_layout_f32/qualify.py',
                        'same_view_original_strict_reference', main_gate.STRICT)
        comparator_directory = ROOT / 'tools/current_runtime/tanhshrink_f32'
        lib.read(comparator_directory / 'source-contract.json', producer.COMPARATOR_CONTRACT)
        comparator = pinned(comparator_directory / 'qualify_main.py',
                            'same_view_original_numeric_comparator', producer.COMPARATOR)
        for helper in ctx['modules']:
            if getattr(helper, '__file__', None):
                path = Path(helper.__file__).resolve(strict=True)
                need(str(path) in sources, 'each loaded original wire/layout helper was captured')
                lib.read(path, sources[str(path)]['sha256'])
        profile_module = pinned(ROOT / 'tools/current_runtime/successor_admission/profile.py',
                                'same_view_original_two_cold', main_gate.PROFILE)
        profile = lib.jsonfile(directory / 'profile.json')
        physical = lib.jsonfile(directory / 'two-cold-admission.json')
        need(profile['source_sha256'] == source and profile['native_sha256'] == native_sha
             and profile['functions'] == functions and physical['profile'] == profile
             and profile['build_directory'] == entry['build']
             and profile['second_build_directory'] == entry['second_build']
             and profile['build_sha256'] == entry['first_build_sha256']
             and profile['second_build_sha256'] == entry['second_build_sha256']
             and physical['status'] == 'PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY'
             and physical['source_inverse']['whole_actual_to_original800_source_chain_verified'] is True
             and physical['compiler_executed'] is physical['native_execution_performed']
                 is physical['Torch_executed'] is False,
             'complete actual two-cold admission and full original800 source inverse')
        print(json.dumps(dict(stage='same-view-pure-two-cold-and-source-inverse', operator=operator)), flush=True)
        replay_profile, replay_physical = profile_module.admit_pair(
            Path(profile['build_directory']), Path(profile['second_build_directory']), project.verify_source,
            expected_build_sha256=(profile['build_sha256'], profile['second_build_sha256']), bind=lib.read)
        need(replay_profile == profile and replay_physical == physical,
             'independent complete replay of every physical cold-build and source-inverse predicate')

        case_bytes = lib.read(directory / 'same-view-cases.json', FROZEN_CASES[operator])
        cases = gate.cases(operator)
        need(case_bytes == gate.data(cases) and len(cases) == expected_cases and report['cases_sha256'] == FROZEN_CASES[operator],
             'all unchanged original fixture bytes and order')
        lib.read(directory / 'reference.jsonl', report['reference_rows_sha256'])
        lib.read(directory / 'outcomes.jsonl', report['outcomes_sha256'])
        references = lib.jsonlines(directory / 'reference.jsonl')
        outcomes = lib.jsonlines(directory / 'outcomes.jsonl')
        processes = lib.jsonfile(directory / 'native-processes.json', report['native_processes_sha256'])
        need(processes == report['native_processes'] and len(references) == len(outcomes) == len(processes) == expected_cases
             and len({row['pid'] for row in processes}) == expected_cases
             and all(type(row['pid']) is int and row['pid'] > 0 for row in processes),
             'all six distinct actual native children, reference rows and outcome rows')
        expected_directories = {'native-%02d' % index for index in range(expected_cases)}
        need({p.name for p in directory.iterdir() if p.is_dir() and p.name.startswith('native-')}
             == expected_directories, 'all and only original native process directories')
        stream_names = {'requests.frames.bin', 'responses.frames.bin', 'owner-events.jsonl',
                        'transport.json', 'native-terminal.json'}
        for name in expected_directories:
            need({p.name for p in (directory / name).iterdir()} == stream_names,
                 'five complete physical stream files per native process')

        class Owners(lib.OwnerReader):
            def __init__(self, root, rows):
                self.directory, self.rows = root, rows
                self.cache, self.observed = OrderedDict(), set()
                need(bool(rows), 'nonempty complete original Owner population')
                actual = {str(path.relative_to(root)) for path in (root / 'owners').iterdir()}
                need(actual == {row['path'] for row in rows.values()}, 'all and only declared complete Owner archives')

        owners = Owners(directory, report['owner_files'])
        need(lib.NATIVE == ORIGINAL_REPLAY_NATIVE, 'unchanged complete original physical replay library')
        lib.NATIVE = native_sha
        Replay = lib.replay_class(ctx['wire'])
        state = dict(ctx=ctx, project=project, strict=strict, q=q,
                     compare=comparator.compare, check_result=comparator.check_result)
        counters = producer.new_counters()
        rows = []
        wire_refusals = 0
        for index, (spec, reference, outcome, process) in enumerate(zip(cases, references, outcomes, processes)):
            need(set(reference) == {'spec', 'expected'} and reference['spec'] == spec,
                 'complete original reference row belongs to this unchanged fixture')
            need(process['exit_code'] == 0 and process['stdout_EOF'] is process['stderr_EOF'] is True
                 and process['family'] == 'same-view-' + operator
                 and process['path'] == 'native-%02d' % index and process['first_case'] == index,
                 'exact original process order, real exit and both EOFs')
            replay = Replay(lib.inside(directory, process['path']), process, owners)
            ctx['count'].initialize(ctx['prod'], ctx['wire'], replay, ctx['Memory'], ctx['life'])
            result = None
            error = None
            try:
                result = gate.execute(state, replay, spec, reference['expected'], counters)
            except BaseException as exc:
                error = type(exc).__name__ + ': ' + str(exc)
            phase = replay.phase
            preterminal = lib.jsonfile(directory / ('preterminal-result-%02d.json' % index))
            expected_preterminal = dict(index=index, operator=spec['operator'], spec=spec, gate_passed=error is None,
                error=error, phase_at_result=phase, result=normalize(result),
                frames_before_terminal_audit=replay.frames, pid=replay.pid)
            need(set(preterminal) == set(expected_preterminal) | {'traceback'}
                 and {key: value for key, value in preterminal.items() if key != 'traceback'} == expected_preterminal,
                 'exact original first exception type/message/phase/frame and complete result')
            need((preterminal['traceback'] is None) == (error is None), 'first-failure traceback presence')
            if error is not None:
                need(preterminal['traceback'].rstrip().endswith(error), 'saved first traceback ends with the exact original failure')
            replay.phase = 'terminal-owner-audit'
            audit_frame = replay.frames + 1
            audit_error = None
            try:
                # The independent audit is replayed even after the first gate failed.
                producer.need(replay.run([(53,)])[0]['value'] == 1, 'actual terminal owner audit')
            except BaseException as exc:
                audit_error = type(exc).__name__ + ': ' + str(exc)
            need(process['terminal_owner_audit_frame'] == audit_frame
                 and process['terminal_owner_audit_error'] == audit_error
                 and process['terminal_owner_audit_passed'] == (audit_error is None)
                 and (process['terminal_owner_audit_traceback'] is None) == (audit_error is None),
                 'separate original terminal audit result, failure and frame preserved exactly')
            if audit_error is not None:
                need(process['terminal_owner_audit_traceback'].rstrip().endswith(audit_error),
                     'saved terminal traceback ends with its own exact failure')
            replay.finish()
            need(replay.frames == process['frames'], 'every original physical frame consumed exactly once')
            passed = error is None and audit_error is None
            need(process['cases'] == int(passed), 'process success count preserves both original gate results')
            expected_outcome = dict(index=index, operator=spec['operator'], geometry=spec['geometry'], order=spec['order'],
                passed=passed, gate_passed=error is None, terminal_owner_audit_passed=audit_error is None,
                error=error, traceback=preterminal['traceback'], phase_at_result=phase, result=normalize(result),
                process=process, reference_backward_refusals=[dict(role=x['role'], refused=x['refused'])
                    for x in reference['expected']['attempts']])
            need(outcome == expected_outcome, 'entire original outcome row independently reproduced without changing its status')
            wire_refusals += replay.refusals
            rows.append(dict(index=index, path=process['path'], pid=replay.pid, frames=replay.frames,
                gate_passed=error is None, terminal_owner_audit_passed=audit_error is None, passed=passed,
                first_failure=error, first_failure_phase=phase,
                first_result_frame=preterminal['frames_before_terminal_audit'],
                terminal_owner_audit_error=audit_error,
                exact_complete_result_reproduced=True, complete_raw_owner_sequence=True))
            owners.cache.clear()
            print(json.dumps(dict(stage='same-view-complete-original-predicate-replay',
                operator=operator, completed=index + 1, passed=passed)), flush=True)
        need(owners.observed == set(owners.rows), 'every original complete Owner archive consumed by the actual event sequence')
        need(counters == report['numerical_checks'], 'every original numerical counter exactly reproduced')
        need(sum(row['passed'] for row in rows) == report['passed']
             and sum(not row['passed'] for row in rows) == report['failed']
             and sum(not row['terminal_owner_audit_passed'] for row in rows) == report['terminal_owner_audit_failures'],
             'all original native successes, failures and audit failures retained')

        custody = pinned(ROOT / 'tests/pinned_reference_custody.py', 'same_view_original_reference_custody', main_gate.CUSTODY)
        capsule = directory / 'reference-capsule'
        def custody_bind(path, expected=None):
            path = Path(path).absolute()
            shared = path == ROOT / custody.WHEEL_ARCHIVE_PATH or path.is_relative_to(ROOT / custody.INSTALLED_PATH)
            if not shared:
                return lib.read(path, expected)
            raw, record = custody.stable_bytes(path)
            need(expected is None or sha(raw) == expected, 'complete shared official wheel bytes')
            row = {key: record[key] for key in ('bytes', 'sha256', 'mode')}
            need(str(path) not in lib.FILES or lib.FILES[str(path)] == row, 'shared reference input remains stable')
            lib.FILES[str(path)] = row
            return raw
        def reference_bind(relative, expected=None):
            if relative.startswith('pytorch76/'):
                path = capsule / relative.removeprefix('pytorch76/')
            elif relative == 'inputs/runtime/python.bin':
                path = capsule / 'reference-inputs/python.bin'
            elif relative.startswith('inputs/repository/'):
                path = ROOT / relative.removeprefix('inputs/repository/')
            else:
                raise AssertionError('unknown original reference custody role: ' + relative)
            return custody_bind(path, expected)
        receipt = json.loads(custody_bind(capsule / 'reference-inputs.json'))
        provenance = lib.jsonfile(directory / 'oracle-provenance.json')
        reference_result = custody.read_reference(reference_bind,
            dict(oracle_provenance=provenance, allow_unverified_local=False),
            dict(local_observed_oracle=False, paths=dict(repository=str(ROOT))), receipt['actual_process'])
        wheel_result = custody.read_wheel_entities(ROOT, capsule, custody_bind, receipt['actual_process'])
        need(not any(name == 'torch' or name.startswith('torch.') for name in sys.modules), 'pure reader never imported Torch')
        need(not Path(sys.pycache_prefix).exists(), 'pure reader never used cached bytecode')
        for spelling, row in list(lib.FILES.items()):
            raw = custody_bind(Path(spelling), row['sha256'])
            need(len(raw) == row['bytes'] and stat.S_IMODE(Path(spelling).stat().st_mode) == row['mode'],
                 'every source, frame stream, complete Owner and reference entity remains unchanged')
        need(census(directory) == actual_files and lib.read(Path(__file__).resolve()) == this,
             'complete original execution census and reader source remain unchanged')
        dump(output / 'evidence-files.json', evidence_manifest)
        dump(output / 'read-files.json', lib.FILES)
        result = dict(schema='heptatorch.inherited-same-view-mutation-reforward.readback.v1',
            status='PASS_FAITHFUL_COMPLETE_SAME_VIEW_DIAGNOSTIC_REPLAY',
            operator=operator, source_sha256=source, native_sha256=native_sha, functions=functions,
            cases=expected_cases, original_native_passed=report['passed'], original_native_failed=report['failed'],
            original_terminal_owner_audit_failures=report['terminal_owner_audit_failures'],
            native_report_sha256=args.expected_report_sha256, reader_sha256=sha(this),
            original_source_contract_sha256=report['source_contract_sha256'],
            reader_added_after_original_execution=False, reader_was_in_original_producer_contract=True,
            frozen_gate_sha256=FROZEN_GATE, frozen_replay_sha256=FROZEN_REPLAY,
            only_original_replay_constant_adapted='NATIVE', original_failures_reclassified=False,
            native_processes=expected_cases, frames=sum(row['frames'] for row in rows), refusal_frames=wire_refusals,
            numerical_checks=counters, producer_numerical_counters_exactly_equal=True,
            physical_owner_files=len(owners.rows), physical_owner_bytes=sum(row['bytes'] for row in owners.rows.values()),
            every_first_exception_type_message_phase_frame_and_result_reproduced=True,
            independent_terminal_audit_after_every_original_gate_reproduced=True,
            every_original_numeric_alias_metadata_release_and_rollback_predicate_replayed=True,
            all_original_frames_and_full_raw_owner_bytes_consumed=True,
            complete_two_cold_and_actual_source_inverse_replayed=True,
            complete_execution_directory_verified=True,
            reference_custody=reference_result, installed_wheel_custody=wheel_result,
            evidence_files_manifest_sha256=sha((output / 'evidence-files.json').read_bytes()),
            read_files_manifest_sha256=sha((output / 'read-files.json').read_bytes()),
            native_executed_by_reader=False, Torch_executed_by_reader=False, compiler_executed_by_reader=False,
            live_process_state_observed_by_reader=False, full_native_qualification_claimed=False,
            prior_qualification_extended=False, full_pytorch_rewrite_complete=False, rows=rows)
        dump(output / 'report.json', result)
        print(json.dumps({key: result[key] for key in ('status', 'operator', 'cases', 'original_native_passed',
            'original_native_failed', 'frames', 'physical_owner_files')}, sort_keys=True), flush=True)
        return result
    except BaseException:
        dump(output / 'failure.json', dict(status='FAIL', traceback=traceback.format_exc(),
            completed_read_files=len(lib.FILES), no_original_native_result_reclassified=True))
        raise

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', required=True, type=Path)
    parser.add_argument('--expected-report-sha256', required=True)
    parser.add_argument('--source-directory', type=Path, default=HERE)
    parser.add_argument('--output', required=True, type=Path)
    run(parser.parse_args())

if __name__ == '__main__':
    main()
