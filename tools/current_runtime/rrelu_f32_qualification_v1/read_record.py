#!/usr/bin/env python3
"""Pure replay of every RReLU request, response, Owner and original numeric predicate."""
import argparse
from collections import OrderedDict
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FROZEN_REPLAY = 'fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea'
ORIGINAL_REPLAY_NATIVE = 'cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c'
FROZEN_CASES = '931f2e6fd8624b145a6a822a94639778d8e3fe22b39099a8ed59084e02e20c87'


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name, expected):
    raw = Path(path).read_bytes()
    need(sha(raw) == expected, 'complete source pin: ' + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def dump(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def census(directory):
    rows = set()
    for path in directory.rglob('*'):
        need(not path.is_symlink(), 'no symbolic link in original evidence')
        if path.is_file():
            rows.add(str(path.relative_to(directory)))
        else:
            need(path.is_dir(), 'no special file in original evidence')
    return rows


def pure_audit(event, arguments):
    if event in ('subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.posix_spawnp',
                 'os.fork', 'os.forkpty', 'resource.prlimit', 'resource.setrlimit'):
        raise RuntimeError('pure RReLU reader refuses live execution or limit changes')
    if event == 'import' and arguments and (arguments[0] == 'torch' or arguments[0].startswith('torch.')):
        raise RuntimeError('pure RReLU reader refuses Torch import')
    if event == 'open' and arguments and isinstance(arguments[0], (str, bytes)):
        spelling = arguments[0].decode() if isinstance(arguments[0], bytes) else arguments[0]
        if spelling == '/proc' or spelling.startswith('/proc/'):
            raise RuntimeError('pure RReLU reader refuses live process observations')


def verify_resource_limits(lib, directory, prefix, result, pid):
    records = {label: lib.read(directory / (prefix + '-limits-' + label + '.txt'))
               for label in ('before', 'restricted', 'after')}
    def limits(raw):
        rows = [line.split() for line in raw.decode().splitlines() if line.startswith('Max address space')]
        need(len(rows) == 1 and len(rows[0]) == 6 and rows[0][-1] == 'bytes',
             'complete actual Linux address-space limit row')
        return tuple(-1 if field == 'unlimited' else int(field) for field in rows[0][3:5])
    status = lib.read(directory / (prefix + '-status-before.txt')).decode().splitlines()
    actual_pid = [line.split()[1:] for line in status if line.startswith('Pid:')]
    vm = [line.split()[1:] for line in status if line.startswith('VmSize:')]
    need(actual_pid == [[str(pid)]] and len(vm) == 1 and len(vm[0]) == 2 and vm[0][1] == 'kB',
         'saved resource observation belongs to this exact native process')
    before, restricted, after = (limits(records[key]) for key in ('before', 'restricted', 'after'))
    need(restricted == (int(vm[0][0]) * 1024 + 65536, before[1])
         and result['native_limit_bytes'] == restricted[0]
         and after == before and records['after'] == records['before'],
         'actual fixed resource headroom and exact restored original OS limit')


def run(args):
    need(sys.version_info[:2] == (3, 12) and __debug__ and not sys.flags.optimize
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and 'torch' not in sys.modules, 'pure isolated unoptimized CPython3.12 -I -S -B')
    need(sha(Path(__file__).read_bytes()) == args.expected_reader_sha256, 'entire reader externally pinned')
    sys.addaudithook(pure_audit)
    directory = args.directory.resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and output != directory and directory not in output.parents,
         'fresh pure-reader output outside immutable native execution')
    output.mkdir(parents=True, exist_ok=False)
    sys.pycache_prefix = str(output / 'NO_BYTECODE_CACHE')
    library_path = ROOT / 'tools/current_runtime/empty_saved_view_lifetime/validation/replay.py'
    lib = load(library_path, 'rrelu_frozen_physical_replay', FROZEN_REPLAY)
    try:
        lib.read(library_path, FROZEN_REPLAY)
        this = lib.read(Path(__file__).resolve(), args.expected_reader_sha256)
        report = lib.jsonfile(directory / 'report.json', args.expected_report_sha256)
        need(report['schema'] == 'heptatorch.rrelu-f32.strict-qualification.v1'
             and report['status'] == 'PASS_STRICT_MATRIX_REJECTIONS_LIFECYCLE_AND_RESOURCE'
             and report['cases'] == 1754 and report['first_backwards'] == 1754
             and report['lifecycle_cases'] == 116 and report['rejection_cases'] == 100
             and report['repeat_backwards'] == 1754 and report['actual_matrix_backward_transactions'] == 3508
             and report['raw_F32_words_exact'] is report['NaN_payload_bitwise_identity_claimed'] is True
             and report['NaN_sign_and_quiet_bit_exact'] is report['zero_classification_and_sign_exact'] is True
             and report['finite_relative_tolerance'] == report['finite_absolute_tolerance'] == 0
             and report['original_frozen_reference_cases'] == 1826
             and report['original_full_reference_observations_unchanged'] is True
             and report['mkldnn_enabled'] is False
             and report['two_cold_builds_checked'] is report['native_executed'] is report['Torch_executed'] is True
             and report['all_inputs_unchanged'] is report['frozen_input_matrix_unchanged'] is True
             and report['whole_Owner_audits_at_all_matrix_phases'] is True
             and report['complete_5056_byte_rng_states'] is report['exact_saved_training_noise_words'] is report['inference_uninitialized_noise_words_not_compared'] is True
             and report['qualification_of_other_candidates_transferred'] is False
             and report['reference_custody']['installed_before_members'] ==
                 report['reference_custody']['installed_after_members'] == 12567
             and len(report['reference_custody']['original_eleven_checks']) == 11
             and all(value is True for value in report['reference_custody']['original_eleven_checks'].values()),
             'complete actual RReLU numeric/native/provenance report')
        actual_files = census(directory)
        evidence_manifest = {}
        for relative in sorted(actual_files):
            raw = lib.read(lib.inside(directory, relative))
            evidence_manifest[relative] = dict(bytes=len(raw), sha256=sha(raw))
        sources = lib.jsonfile(directory / 'source-input-manifest.json', report['source_input_manifest_sha256'])
        for spelling, row in sources.items():
            frozen = lib.read(lib.inside(directory, row['snapshot']), row['sha256'])
            current = lib.read(Path(spelling), row['sha256'])
            need(current == frozen and len(current) == row['bytes']
                 and stat.S_IMODE(Path(spelling).stat().st_mode) == row['mode'],
                 'every actual source/build input equals its complete executed snapshot')
        contract = lib.jsonfile(HERE / 'source-contract.json', report['source_contract_sha256'])
        frozen = lib.jsonfile(HERE / 'input-contract.json', report['input_contract_sha256'])
        producer_path = HERE / 'qualify.py'
        producer = load(producer_path, 'rrelu_replayed_original_producer', sources[str(producer_path)]['sha256'])
        common = producer.common
        gate = load(HERE / 'gate.py', 'rrelu_replayed_original_gate', contract['local_inputs']['gate.py'])
        reference_gate = load(HERE / 'reference_gate.py', 'rrelu_replayed_reference_gate', contract['local_inputs']['reference_gate.py'])
        reference_controls = load(HERE / 'reference_controls.py', 'rrelu_replayed_reference_controls', contract['local_inputs']['reference_controls.py'])
        generator = load(HERE / 'generator.py', 'rrelu_replayed_generator', contract['local_inputs']['generator.py'])
        helper = load(ROOT / 'tools/current_runtime/empty_saved_view_lifetime/qualify.py',
                      'rrelu_replayed_dependencies', common.HELPERS)
        ctx = helper.helpers()
        project = load(HERE / 'project.py', 'rrelu_replayed_final_source', contract['local_inputs']['project.py'])
        strict = load(ROOT / 'tools/current_runtime/parameterized_elu_layout_f32/qualify.py',
                      'rrelu_replayed_strict_reference', common.STRICT)
        cases_module = load(HERE / 'cases.py', 'rrelu_replayed_frozen_inputs', contract['local_inputs']['cases.py'])
        controls = load(HERE / 'native_controls.py', 'rrelu_replayed_original_controls', contract['local_inputs']['native_controls.py'])
        extra = load(HERE / 'native_resources.py', 'rrelu_replayed_backward_resource', contract['local_inputs']['native_resources.py'])
        reference_module = load(HERE / 'frozen_reference.py', 'rrelu_replayed_full_frozen_reference',
                                contract['local_inputs']['frozen_reference.py'])
        fixed_reference = reference_module.read(lib.read, report['frozen_reference_directories']['original'],
            report['frozen_reference_directories']['complete'], cases_module, reference_gate, frozen)
        profile = lib.jsonfile(directory / 'profile.json')
        need(report['source_sha256'] == contract['candidate_source_sha256'] == profile['source_sha256']
             and report['native_sha256'] == profile['native_sha256']
             and report['functions'] == profile['functions'] == contract['candidate_functions'],
             'one exact final HIA source, image and actual function count')
        physical = lib.jsonfile(directory / 'two-cold-admission.json')
        profile_module = load(ROOT / 'tools/current_runtime/successor_admission/profile.py',
                              'rrelu_replayed_complete_source_cold_admission', common.PROFILE)
        replay_profile, replay_physical = profile_module.admit_pair(
            Path(profile['build_directory']), Path(profile['second_build_directory']), project.verify_source,
            expected_build_sha256=(profile['build_sha256'], profile['second_build_sha256']), bind=lib.read)
        need(replay_profile == profile and replay_physical == physical,
             'pure complete two-cold and whole actual native source inverse replay')
        cases = lib.jsonfile(directory / 'cases-input.json')
        rejections = lib.jsonfile(directory / 'rejection-input.json')
        need(cases == cases_module.cases() and len(cases) == 1754
             and cases_module.summary() == frozen['matrix'] == report['matrix']
             and cases_module.digest(cases) == frozen['cases_sha256'] == FROZEN_CASES
             and rejections == cases_module.rejection_cases() and len(rejections) == 100
             and cases_module.digest(rejections) == frozen['rejections_sha256']
             and cases_module.digest(reference_controls.specifications()) == frozen['lifecycle_specifications_sha256'],
             'all complete premeasurement input, wire refusal and lifecycle bytes in original order')
        actual_rows = lib.jsonlines(directory / 'actual-cases.jsonl')
        need(len(actual_rows) == 1754, 'all frozen RReLU actual matrix comparison results')
        processes = lib.jsonfile(directory / 'native-processes.json', report['native_processes_sha256'])
        main_processes = math.ceil(len(cases) / producer.BATCH)
        need(report['native_processes'] == len(processes) == main_processes + 6
             and len({row['pid'] for row in processes}) == len(processes), 'all distinct actual native children')

        class Owners(lib.OwnerReader):
            def __init__(self, root, rows):
                self.directory = root
                self.rows = rows
                self.cache = OrderedDict()
                self.observed = set()
                actual = {str(path.relative_to(root)) for path in (root / 'owners').iterdir()}
                need(actual == {row['path'] for row in rows.values()}, 'all and only declared physical Owner archives')

        owners = Owners(directory, report['owner_files'])
        need(lib.NATIVE == ORIGINAL_REPLAY_NATIVE, 'unchanged original physical replay library identity')
        lib.NATIVE = report['native_sha256']
        Replay = lib.replay_class(ctx['wire'])
        state = dict(ctx=ctx, project=project, strict=strict, gate=gate,
                     compare=gate.compare, check_result=gate.check_result, generator=generator, reference_gate=reference_gate, reference_controls=reference_controls, fixed_reference=fixed_reference)
        counters = gate.counter()
        controls.configure(state, counters)
        seen = refusals = 0
        replay_rows = []
        for ordinal, process in enumerate(processes):
            need(process['exit_code'] == 0 and process['stdout_EOF'] is process['stderr_EOF'] is True,
                 'actual native child exited normally after both complete EOF observations')
            replay = Replay(lib.inside(directory, process['path']), process, owners)
            ctx['count'].initialize(ctx['prod'], ctx['wire'], replay, ctx['Memory'], ctx['life'])
            family, first, count = process['family'], process['first_case'], process['cases']
            if family == 'rrelu-main':
                need(ordinal < main_processes and first == seen and 0 < count <= producer.BATCH
                     and process['path'] == 'native-%03d' % ordinal, 'complete bounded matrix session order')
                for index in range(first, first + count):
                    expected = lib.jsonfile(directory / 'expected' / ('case-%04d.json' % index))
                    need(cases[index]['index'] == expected['index'] == index, 'input and real reference index')
                    need(expected == fixed_reference['complete']['expected-main.jsonl'][index],
                         'every full frozen premeasurement physical and logical reference field unchanged')
                    reference_gate.verify_frozen_reference(expected, cases[index],
                        fixed_reference['original']['observations.json'][cases[index]['original_index']])
                    actual = gate.execute(state, replay, cases[index], expected, counters)
                    need(actual == actual_rows[index], 'all original numeric, metadata, Owner and release predicates')
                    seen += 1
            elif family == 'rrelu-rejections':
                need((ordinal, process['path'], count, first) == (main_processes, 'rejection-native', 100, 0),
                     'one exact complete rejection process')
                expected = lib.jsonfile(directory / 'rejection-reference.json')
                need(expected == fixed_reference['complete']['rejection-reference.json'],
                     'all original invalid modes and explicit dtype boundaries unchanged')
                actual = gate.execute_rejections(state, replay, expected, rejections)
                need(actual == lib.jsonfile(directory / 'rejection.json'), 'all100 original complete Owner rollback predicates')
            elif family == 'rrelu-lifecycle':
                need((ordinal, process['path'], count, first) == (main_processes + 1, 'lifecycle-native', 116, 0),
                     'one exact complete lifecycle process')
                expected = lib.jsonfile(directory / 'lifecycle-reference.json')
                need(expected == fixed_reference['complete']['lifecycle-reference.json'],
                     'all116 complete original lifecycle references unchanged')
                actual = controls.execute_lifecycle(state, replay, expected, counters)
                need(actual == lib.jsonfile(directory / 'lifecycle.json'), 'all116 numeric, alias, Version and release predicates')
            else:
                roles = {
                    'rrelu-resource-inference': (main_processes + 2, 'resource-inference-native', 'inference', 'resource', 'forward'),
                    'rrelu-backward-resource-inference': (main_processes + 3, 'backward-resource-inference-native', 'inference', 'backward-resource', 'backward'),
                    'rrelu-resource-training': (main_processes + 4, 'resource-training-native', 'training', 'resource', 'forward'),
                    'rrelu-backward-resource-training': (main_processes + 5, 'backward-resource-training-native', 'training', 'backward-resource', 'backward'),
                }
                need(family in roles, 'all and only declared resource roles')
                expected_ordinal, expected_path, mode, prefix, direction = roles[family]
                need((ordinal, process['path'], count, first) == (expected_ordinal, expected_path, 1, 0),
                     'one exact actual allocation refusal and recovery process for each mode and direction')
                resource_directory = directory / ('resource-' + mode)
                expected = lib.jsonfile(resource_directory / (prefix + '-reference.json'))
                need(expected == fixed_reference['complete']['resource-references.json'][mode][direction],
                     'complete actual resource reference matches immutable premeasurement observation')
                result = lib.jsonfile(resource_directory / (prefix + '.json'))
                need(result['native_limit_bytes'] > 0 and result['status'] == 3
                     and result['training'] is (mode == 'training')
                     and result == report['actual_' + direction + '_allocation_refusal'][mode],
                     'actual finite-OS-limit allocation refusal belongs to this exact RReLU mode')
                verify_resource_limits(lib, resource_directory, prefix, result, process['pid'])
                if direction == 'forward':
                    need(result['successful_pressure_allocations'] > 0, 'successful pressure precedes real OOM')
                    controls.replay_resource(state, replay, expected, result, counters)
                    gate.audit(state, replay, 'real allocation refusal, recovery and final release')
                else:
                    extra.replay_backward_resource(state, replay, expected, result, counters)
            replay.phase = 'terminal-owner-audit'
            need(replay.run([(53,)])[0]['value'] == 1, 'original independent terminal Owner audit')
            replay.finish()
            need(replay.frames == process['frames'], 'every recorded frame consumed exactly once')
            refusals += replay.refusals
            replay_rows.append(dict(path=process['path'], pid=replay.pid, frames=replay.frames, family=family,
                complete_physical_owner_sequence=True, numerical_predicates_replayed=True))
            owners.cache.clear()
            if (ordinal + 1) % 16 == 0:
                print(json.dumps(dict(stage='pure-rrelu-physical-replay', sessions=ordinal + 1, total=len(processes))), flush=True)
        need(seen == 1754 and owners.observed == set(owners.rows), 'all matrix predicates and all physical Owner files consumed')
        need(state['rng_checks'] == report['complete_rng_checks'], 'all complete Generator states and initial seed checks replay exactly')
        need(counters == report['numerical_checks'], 'the entire original numeric counter dictionary replays exactly')
        custody = load(ROOT / 'tests/pinned_reference_custody.py', 'rrelu_replayed_official_custody', common.CUSTODY)
        capsule = directory / 'reference-capsule'

        def custody_bind(path, expected=None):
            path = Path(path).absolute()
            shared = path == ROOT / custody.WHEEL_ARCHIVE_PATH or path.is_relative_to(ROOT / custody.INSTALLED_PATH)
            if not shared:
                return lib.read(path, expected)
            raw, record = custody.stable_bytes(path)
            need(expected is None or sha(raw) == expected, 'complete shared custody entity identity')
            row = {key: record[key] for key in ('bytes', 'sha256', 'mode')}
            need(str(path) not in lib.FILES or lib.FILES[str(path)] == row, 'shared original wheel entity unchanged')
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
                raise AssertionError('unknown original reference input role: ' + relative)
            return custody_bind(path, expected)

        receipt = json.loads(custody_bind(capsule / 'reference-inputs.json'))
        provenance = lib.jsonfile(directory / 'oracle-provenance.json')
        reference_result = custody.read_reference(reference_bind,
            dict(oracle_provenance=provenance, allow_unverified_local=False),
            dict(local_observed_oracle=False, paths=dict(repository=str(ROOT))), receipt['actual_process'])
        wheel_result = custody.read_wheel_entities(ROOT, capsule, custody_bind, receipt['actual_process'])
        need(not any(name == 'torch' or name.startswith('torch.') for name in sys.modules), 'reader never imported Torch')
        need(not Path(sys.pycache_prefix).exists(), 'reader used no bytecode cache')
        for spelling, row in list(lib.FILES.items()):
            raw = custody_bind(Path(spelling), row['sha256'])
            need(len(raw) == row['bytes'] and stat.S_IMODE(Path(spelling).stat().st_mode) == row['mode'],
                 'every complete source, evidence and wheel entity unchanged after replay')
        need(census(directory) == actual_files and lib.read(Path(__file__).resolve()) == this,
             'complete original evidence census and reader source unchanged')
        dump(output / 'evidence-files.json', evidence_manifest)
        dump(output / 'read-files.json', lib.FILES)
        result = dict(schema='heptatorch.rrelu-f32.complete-pure-readback.v1',
            status='PASS_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY',
            source_sha256=report['source_sha256'], native_sha256=report['native_sha256'],
            functions=report['functions'], native_report_sha256=args.expected_report_sha256,
            reader_sha256=sha(this), frozen_replay_source_sha256=FROZEN_REPLAY,
            only_replay_constant_adapted='NATIVE', cases=1754, first_backwards=1754,
            repeat_backwards=1754, actual_matrix_backward_transactions=3508,
            raw_F32_words_exact=True, original_frozen_reference_cases=1826,
            original_full_reference_observations_unchanged=True, resource_cases=4,
            lifecycle_cases=116, rejection_cases=100, native_processes=len(processes),
            frames=sum(row['frames'] for row in replay_rows), refusal_frames=refusals,
            complete_numerical_checks=counters, complete_rng_checks=state['rng_checks'], physical_owner_files=len(owners.rows),
            physical_owner_bytes=sum(row['bytes'] for row in owners.rows.values()),
            original_numeric_predicates_reused=True, independently_reimplemented_all_predicates=False,
            complete_execution_directory_verified=True,
            all_original_requests_responses_and_owner_bytes_consumed=True,
            reference_custody=reference_result, installed_wheel_custody=wheel_result,
            native_executed_by_reader=False, Torch_executed_by_reader=False,
            process_execution_and_proc_access_refused_by_audit_hook=True,
            all_lifecycle_rejection_and_resource_predicates_replayed=True,
            full_pytorch_rewrite_complete=False, rows=replay_rows,
            read_files_manifest_sha256=sha((output / 'read-files.json').read_bytes()),
            evidence_files_manifest_sha256=sha((output / 'evidence-files.json').read_bytes()))
        dump(output / 'report.json', result)
        print(json.dumps({key: result[key] for key in
              ('status', 'cases', 'frames', 'native_processes', 'physical_owner_files')}, sort_keys=True), flush=True)
        return result
    except BaseException:
        dump(output / 'failure.json', dict(status='FAIL', traceback=traceback.format_exc(),
             completed_read_files=len(lib.FILES), no_numeric_results_reclassified=True))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('directory', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    for name in ('expected-report-sha256', 'expected-reader-sha256'):
        parser.add_argument('--' + name, required=True)
    run(parser.parse_args())
