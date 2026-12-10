#!/usr/bin/env python3
"""Pure replay of every GLU request, response, Owner and original numeric predicate."""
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
FROZEN_CASES = '36e3685e1969dbd005e3dfc283f3637e7e00bd8fd14c77537506d89fb8d97575'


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
        raise RuntimeError('pure GLU reader refuses live execution or limit changes')
    if event == 'import' and arguments and (arguments[0] == 'torch' or arguments[0].startswith('torch.')):
        raise RuntimeError('pure GLU reader refuses Torch import')
    if event == 'open' and arguments and isinstance(arguments[0], (str, bytes)):
        spelling = arguments[0].decode() if isinstance(arguments[0], bytes) else arguments[0]
        if spelling == '/proc' or spelling.startswith('/proc/'):
            raise RuntimeError('pure GLU reader refuses live process observations')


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
    lib = load(library_path, 'glu_frozen_physical_replay', FROZEN_REPLAY)
    try:
        lib.read(library_path, FROZEN_REPLAY)
        this = lib.read(Path(__file__).resolve(), args.expected_reader_sha256)
        report = lib.jsonfile(directory / 'report.json', args.expected_report_sha256)
        need(report['schema'] == 'heptatorch.glu-f32.strict-qualification.v1'
             and report['status'] == 'PASS_STRICT_MATRIX_REJECTIONS_LIFECYCLE_AND_RESOURCE'
             and report['cases'] == 6346 and report['first_backwards'] == 3389
             and report['original_main_cases'] == 5914 and report['original_first_backwards'] == 2957
             and report['additional_seed_cases'] == 432
             and report['lifecycle_cases'] == 35 and report['rejection_cases'] == 55
             and report['two_cold_builds_checked'] is report['native_executed'] is report['Torch_executed'] is True
             and report['all_inputs_unchanged'] is report['frozen_input_matrix_unchanged'] is True
             and report['whole_Owner_audits_at_all_matrix_phases'] is True
             and report['qualification_of_other_candidates_transferred'] is False
             and report['reference_custody']['installed_before_members'] ==
                 report['reference_custody']['installed_after_members'] == 12567
             and len(report['reference_custody']['original_eleven_checks']) == 11
             and all(value is True for value in report['reference_custody']['original_eleven_checks'].values()),
             'complete actual GLU numeric/native/provenance report')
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
        supplement = lib.jsonfile(HERE / 'supplement-contract.json', report['supplement_contract_sha256'])
        producer_path = HERE / 'qualify.py'
        producer = load(producer_path, 'glu_replayed_original_producer', sources[str(producer_path)]['sha256'])
        common = producer.common
        gate = load(HERE / 'gate.py', 'glu_replayed_original_gate', contract['local_inputs']['gate.py'])
        helper = load(ROOT / 'tools/current_runtime/empty_saved_view_lifetime/qualify.py',
                      'glu_replayed_dependencies', common.HELPERS)
        ctx = helper.helpers()
        project = load(HERE / 'project.py', 'glu_replayed_final_source', contract['local_inputs']['project.py'])
        strict = load(ROOT / 'tools/current_runtime/parameterized_elu_layout_f32/qualify.py',
                      'glu_replayed_strict_reference', common.STRICT)
        cases_module = load(HERE / 'cases.py', 'glu_replayed_frozen_inputs', contract['local_inputs']['cases.py'])
        controls = load(HERE / 'controls.py', 'glu_replayed_original_controls', contract['local_inputs']['controls.py'])
        extra = load(HERE / 'extra_gates.py', 'glu_replayed_additional_seed_resource', contract['local_inputs']['extra_gates.py'])
        profile = lib.jsonfile(directory / 'profile.json')
        need(report['source_sha256'] == contract['candidate_source_sha256'] == profile['source_sha256']
             and report['native_sha256'] == profile['native_sha256']
             and report['functions'] == profile['functions'] == contract['candidate_functions'],
             'one exact final HIA source, image and actual function count')
        physical = lib.jsonfile(directory / 'two-cold-admission.json')
        profile_module = load(ROOT / 'tools/current_runtime/successor_admission/profile.py',
                              'glu_replayed_complete_source_cold_admission', common.PROFILE)
        replay_profile, replay_physical = profile_module.admit_pair(
            Path(profile['build_directory']), Path(profile['second_build_directory']), project.verify_source,
            expected_build_sha256=(profile['build_sha256'], profile['second_build_sha256']), bind=lib.read)
        need(replay_profile == profile and replay_physical == physical,
             'pure complete two-cold and whole actual native source inverse replay')
        cases = lib.jsonfile(directory / 'cases-input.json')
        rejections = lib.jsonfile(directory / 'rejection-input.json')
        original_cases = cases_module.cases()
        additional = extra.seed_cases(cases_module)
        need(cases == original_cases + additional and len(cases) == 6346 and len(additional) == 432
             and cases_module.summary(original_cases) == frozen['matrix']
             and cases_module.summary(cases) == supplement['combined_matrix'] == report['matrix']
             and cases_module.digest(original_cases) == frozen['cases_sha256'] == FROZEN_CASES
             and cases_module.digest(additional) == supplement['additional_cases_sha256']
             and cases_module.digest(cases) == supplement['combined_cases_sha256']
             and rejections == cases_module.rejection_cases() and len(rejections) == 55
             and cases_module.digest(rejections) == frozen['rejections_sha256']
             and cases_module.digest(controls.specifications()) == frozen['lifecycle_specifications_sha256'],
             'all fixed input, rejection and lifetime bytes with original complete order')
        actual_rows = lib.jsonlines(directory / 'actual-cases.jsonl')
        need(len(actual_rows) == 6346, 'all original and supplemental actual matrix comparison results')
        processes = lib.jsonfile(directory / 'native-processes.json', report['native_processes_sha256'])
        main_processes = math.ceil(len(cases) / producer.BATCH)
        need(report['native_processes'] == len(processes) == main_processes + 4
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
                     compare=gate.compare, check_result=gate.check_result)
        counters = gate.counter()
        seen = refusals = 0
        replay_rows = []
        for ordinal, process in enumerate(processes):
            need(process['exit_code'] == 0 and process['stdout_EOF'] is process['stderr_EOF'] is True,
                 'actual native child exited normally after both complete EOF observations')
            replay = Replay(lib.inside(directory, process['path']), process, owners)
            ctx['count'].initialize(ctx['prod'], ctx['wire'], replay, ctx['Memory'], ctx['life'])
            family, first, count = process['family'], process['first_case'], process['cases']
            if family == 'glu-main':
                need(ordinal < main_processes and first == seen and 0 < count <= producer.BATCH
                     and process['path'] == 'native-%03d' % ordinal, 'complete bounded matrix session order')
                for index in range(first, first + count):
                    expected = lib.jsonfile(directory / 'expected' / ('case-%04d.json' % index))
                    need(cases[index]['index'] == expected['index'] == index, 'input and real reference index')
                    actual = gate.execute(state, replay, cases[index], expected, counters)
                    need(actual == actual_rows[index], 'all original numeric, metadata, Owner and release predicates')
                    seen += 1
            elif family == 'glu-rejections':
                need((ordinal, process['path'], count, first) == (main_processes, 'rejection-native', 55, 0),
                     'one exact complete rejection process')
                expected = lib.jsonfile(directory / 'rejection-reference.json')
                actual = gate.execute_rejections(state, replay, expected, rejections)
                need(actual == lib.jsonfile(directory / 'rejection.json'), 'all55 original complete Owner rollback predicates')
            elif family == 'glu-lifecycle':
                need((ordinal, process['path'], count, first) == (main_processes + 1, 'lifecycle-native', 35, 0),
                     'one exact complete lifecycle process')
                expected = lib.jsonfile(directory / 'lifecycle-reference.json')
                actual = controls.execute_lifecycle(state, replay, expected, counters)
                need(actual == lib.jsonfile(directory / 'lifecycle.json'), 'all35 numeric, alias, Version and release predicates')
            elif family == 'glu-resource':
                need((ordinal, family, process['path'], count, first) ==
                     (main_processes + 2, 'glu-resource', 'resource-native', 1, 0), 'one actual resource process')
                need(lib.read(directory / 'resource-limits-before.txt') == lib.read(directory / 'resource-limits-after.txt'),
                     'real native resource limit restored byte-exactly')
                expected = lib.jsonfile(directory / 'resource-reference.json')
                result = lib.jsonfile(directory / 'resource.json')
                need(result['native_limit_bytes'] > 0 and result['status'] == 3, 'actual allocation refusal at a finite OS limit')
                verify_resource_limits(lib, directory, 'resource', result, process['pid'])
                controls.replay_resource(state, replay, expected, result, counters)
                gate.audit(state, replay, 'real allocation refusal, recovery and final release')
            else:
                need((ordinal, family, process['path'], count, first) ==
                     (main_processes + 3, 'glu-backward-resource', 'backward-resource-native', 1, 0),
                     'one exact actual backward allocation refusal process')
                need(lib.read(directory / 'backward-resource-limits-before.txt') ==
                     lib.read(directory / 'backward-resource-limits-after.txt'),
                     'actual backward OS allocation limit restored byte-exactly')
                expected = lib.jsonfile(directory / 'backward-resource-reference.json')
                result = lib.jsonfile(directory / 'backward-resource.json')
                need(result['native_limit_bytes'] > 0 and result['status'] == 3,
                     'actual finite-OS-limit backward allocation refusal')
                verify_resource_limits(lib, directory, 'backward-resource', result, process['pid'])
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
                print(json.dumps(dict(stage='pure-glu-physical-replay', sessions=ordinal + 1, total=len(processes))), flush=True)
        need(seen == 6346 and owners.observed == set(owners.rows), 'all matrix predicates and all physical Owner files consumed')
        need(counters == report['numerical_checks'], 'the entire original numeric counter dictionary replays exactly')
        custody = load(ROOT / 'tests/pinned_reference_custody.py', 'glu_replayed_official_custody', common.CUSTODY)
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
        result = dict(schema='heptatorch.glu-f32.complete-pure-readback.v1',
            status='PASS_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY',
            source_sha256=report['source_sha256'], native_sha256=report['native_sha256'],
            functions=report['functions'], native_report_sha256=args.expected_report_sha256,
            reader_sha256=sha(this), frozen_replay_source_sha256=FROZEN_REPLAY,
            only_replay_constant_adapted='NATIVE', cases=6346, first_backwards=3389,
            original_main_cases=5914, original_first_backwards=2957, additional_seed_cases=432,
            lifecycle_cases=35, rejection_cases=55, native_processes=len(processes),
            frames=sum(row['frames'] for row in replay_rows), refusal_frames=refusals,
            complete_numerical_checks=counters, physical_owner_files=len(owners.rows),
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
