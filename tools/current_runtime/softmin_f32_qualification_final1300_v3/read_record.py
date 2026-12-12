#!/usr/bin/env python3
"""Pure replay of every Softmin request, response, Owner and original numeric predicate."""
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
ORIGINAL = ROOT / "tools/current_runtime/softmin_f32_qualification_exact1247_v1"
FROZEN_REPLAY = 'fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea'
ORIGINAL_REPLAY_NATIVE = 'cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c'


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
        raise RuntimeError('pure Softmin reader refuses live execution or limit changes')
    if event == 'import' and arguments and (arguments[0] == 'torch' or arguments[0].startswith('torch.')):
        raise RuntimeError('pure Softmin reader refuses Torch import')
    if event == 'open' and arguments and isinstance(arguments[0], (str, bytes)):
        spelling = arguments[0].decode() if isinstance(arguments[0], bytes) else arguments[0]
        if spelling == '/proc' or spelling.startswith('/proc/'):
            raise RuntimeError('pure Softmin reader refuses live process observations')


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
    lib = load(library_path, 'softmin1247_frozen_physical_replay', FROZEN_REPLAY)
    try:
        lib.read(library_path, FROZEN_REPLAY)
        this = lib.read(Path(__file__).resolve(), args.expected_reader_sha256)
        report = lib.jsonfile(directory / 'report.json', args.expected_report_sha256)
        need(report['schema'] == 'heptatorch.softmin-final1300.strict-native.v1'
             and report['status'] == 'PASS_COMPLETE1576_40_110_NATIVE_PREDICATES'
             and report['cases'] == 1576 and report['successful_forwards'] == 1440
             and report['forward_dimension_refusals'] == 136 and report['no_autograd_cases'] == 144
             and report['first_leaf_backwards'] == report['repeat_leaf_backwards'] == 1296
             and report['main_backward_transactions'] == 2592 and report['alias_cases'] == 40
             and report['lifecycle_cases'] == 110 and report['targeted_return_lifetime_cases'] == 5
             and report['all_original_reference_fields_unchanged'] is True
             and report['raw_F32_words_exact'] is report['physical_metadata_exact'] is True
             and report['whole_Owner_refusal_rollback'] is report['direct_gradient_words_compared'] is True
             and report['direct_gradient_return_metadata_independently_observed'] is False
             and report['same_edge_protocol_used_for_cross_edge_gradient'] is False
             and report['all_source_inputs_unchanged'] is True and report['two_cold_builds_checked'] is False
             and type(report['independent_cold_builds_checked']) is int
             and report['independent_cold_builds_checked'] == 1
             and report['native_executed'] is report['Torch_executed'] is True
             and report['pure_readback_completed'] is report['allocation_resource_qualification'] is False
             and report['qualification_of_other_candidates_transferred'] is False
             and report['full_pytorch_rewrite_complete'] is False,
             'entire actual fixed1576/40/110 report and precise observed scope')
        need(report['source_contract_sha256'] == args.expected_source_contract_sha256
             and report['native_sha256'] == args.expected_native_sha256,
             'external exact executed source contract and native image')
        actual_files = census(directory)
        evidence_manifest = {}
        for relative in sorted(actual_files):
            raw = lib.read(lib.inside(directory, relative))
            evidence_manifest[relative] = dict(bytes=len(raw), sha256=sha(raw))
        sources = lib.jsonfile(directory / 'source-input-manifest.json', report['source_input_manifest_sha256'])
        need(sources == report['source_inputs'], 'entire report input map equals executed source manifest')
        for spelling, row in sources.items():
            frozen = lib.read(lib.inside(directory, row['snapshot']), row['sha256'])
            current = lib.read(Path(spelling), row['sha256'])
            need(current == frozen and len(current) == row['bytes']
                 and stat.S_IMODE(Path(spelling).stat().st_mode) == row['mode'],
                 'every actual source/build input equals its complete executed snapshot')
        contract = lib.jsonfile(HERE / 'source-contract.json', args.expected_source_contract_sha256)
        need(contract['schema'] == 'heptatorch.softmin-final1300.native-and-pure-inputs.v1'
             and contract['candidate_functions'] == 1300 and contract['native_sha256'] is None
             and contract['external_native_sha256_required'] is True, 'one fixed source-only declaration')
        for name, pin in contract['local_inputs'].items():
            need(sources[str(HERE / name)]['sha256'] == pin, 'all local inputs in actual producer capture')
            lib.read(HERE / name, pin)
        producer = load(HERE / 'qualify.py', 'softmin1247_replayed_producer', contract['local_inputs']['qualify.py'])
        common = producer.common
        admission = load(HERE / 'admission.py', 'softmin_final1300_replayed_admission',
                         contract['local_inputs']['admission.py'])
        original_qualification_contract = admission.verify(contract, common, lib.read)
        def local(name):
            return load(ORIGINAL / (name + '.py'), 'softmin1247_replayed_' + name,
                        original_qualification_contract['local_inputs'][name + '.py'])
        input_protocol = local('source_protocol')
        input_protocol.verify(original_qualification_contract, lambda name: lib.read(ORIGINAL / name), common.FIXED)
        gate, session, controls, frozen_module = (local(name) for name in
                                                ('gate', 'native_session', 'native_lifecycle', 'frozen_reference'))
        helper = load(ROOT / 'tools/current_runtime/empty_saved_view_lifetime/qualify.py',
                      'softmin1247_replayed_helpers', common.HELPERS)
        ctx = helper.helpers()
        strict = load(ROOT / 'tools/current_runtime/parameterized_elu_layout_f32/qualify.py',
                      'softmin1247_replayed_strict', common.STRICT)
        original = ROOT / 'tools/current_runtime/softmin_f32'
        reference_contract = lib.jsonfile(original / 'reference-input-contract.json',
                              'a1b46ebc06482ccf874422cc8463f0b4aeb05e08a9c09234cd3196ba70a82f18')
        cases_module = load(original / 'reference_cases.py', 'softmin1247_replayed_original_cases',
                            reference_contract['local_inputs']['reference_cases.py'])
        protocol = load(original / 'reference_protocol.py', 'softmin1247_replayed_original_protocol',
                        reference_contract['local_inputs']['reference_protocol.py'])
        protocol.verify(reference_contract, lambda name: lib.read(original / name), common.FIXED,
                        cases_module.summary(), cases_module.digest(cases_module.specifications()),
                        cases_module.digest(cases_module.lifecycle_specifications()))
        fixed_reference = frozen_module.read(lib.read, cases_module)
        input_protocol.verify_cases(original_qualification_contract, cases_module, fixed_reference["aliases"])
        frozen_module.custody(report['reference_custody'])
        project = admission.load_profile(contract, common, lib.read)
        profile = lib.jsonfile(directory / 'profile.json')
        physical = lib.jsonfile(directory / 'single-cold-admission.json')
        need(report['source_sha256'] == contract['candidate_source_sha256'] == profile['source_sha256']
             == '3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79'
             and report['native_sha256'] == profile['native_sha256']
             and report['functions'] == profile['functions'] == contract['candidate_functions'] == 1300,
             'one exact final HIA, actual image and function count')
        replay_profile, replay_physical = project.admit(
            Path(profile['build_directory']), expected_build_sha256=profile['build_sha256'],
            expected_native_sha256=args.expected_native_sha256, bind=lib.read)
        admission.check_profile(replay_profile, replay_physical, contract, Path(profile['build_directory']),
                                profile['build_sha256'], args.expected_native_sha256)
        need(replay_profile == profile and replay_physical == physical,
             'entire actual independent cold build and full800 inverse revalidated without execution')
        cases = lib.jsonfile(directory / 'cases-input.json')
        lifecycle = lib.jsonfile(directory / 'lifecycle-input.json')
        aliases = lib.jsonfile(directory / 'alias-input.json')
        need(cases == cases_module.specifications() == [r['specification'] for r in fixed_reference['main']]
             and lifecycle == cases_module.lifecycle_specifications()
                == [r['specification'] for r in fixed_reference['lifecycle']]
             and aliases == [r['specification'] for r in fixed_reference['aliases']]
             and (len(cases), len(aliases), len(lifecycle)) == (1576, 40, 110),
             'complete frozen case order, parameters, raw words and all denominators')
        actual_rows = lib.jsonlines(directory / 'actual-cases.jsonl')
        need(len(actual_rows) == 1576, 'all complete actual main result dictionaries')
        processes = lib.jsonfile(directory / 'native-processes.json', report['native_processes_sha256'])
        main_processes = math.ceil(len(cases) / producer.BATCH)
        need(producer.BATCH == report['maximum_cases_per_main_process'] == 16
             and report['native_processes'] == len(processes) == main_processes + 2 == 101
             and len({row['pid'] for row in processes}) == len(processes), 'all101 distinct bounded native children')
        class Owners(lib.OwnerReader):
            def __init__(self, root, rows):
                self.directory = root
                self.rows = rows
                self.cache = OrderedDict()
                self.observed = set()
                actual = {str(path.relative_to(root)) for path in (root / 'owners').iterdir()}
                need(actual == {row['path'] for row in rows.values()}, 'all and only declared physical Owner archives')
        owner_manifest = lib.jsonfile(directory / 'owner-manifest.json')
        need(owner_manifest == report['owner_files'], 'whole physical Owner index equals actual report')
        owners = Owners(directory, report['owner_files'])
        need(lib.NATIVE == ORIGINAL_REPLAY_NATIVE, 'unchanged original physical replay library identity')
        lib.NATIVE = report['native_sha256']
        Replay = lib.replay_class(ctx['wire'])
        state = dict(ctx=ctx, project=project, strict=strict, gate=gate, native_session=session,
                     controls=controls, fixed_reference=fixed_reference)
        counters = session.counter()
        seen = refusals = 0
        replay_rows = []
        for ordinal, process in enumerate(processes):
            need(process['exit_code'] == 0 and process['stdout_EOF'] is process['stderr_EOF'] is True,
                 'actual native child completed normally with both original EOFs')
            replay = Replay(lib.inside(directory, process['path']), process, owners)
            ctx['count'].initialize(ctx['prod'], ctx['wire'], replay, ctx['Memory'], ctx['life'])
            family, first, count = process['family'], process['first_case'], process['cases']
            if family == 'softmin-main':
                need(ordinal < main_processes and first == seen
                     and count == min(producer.BATCH, 1576 - first)
                     and process['path'] == 'native-%03d' % ordinal, 'exact original bounded main session order')
                for index in range(first, first + count):
                    expected = lib.jsonfile(directory / 'expected' / ('case-%04d.json' % index))
                    need(cases[index]['index'] == index and expected == fixed_reference['main'][index],
                         'every complete original reference observation unchanged')
                    actual = gate.execute_main(state, replay, cases[index], expected, counters)
                    need(actual == actual_rows[index], 'all actual main words, metadata, Owner and release predicates')
                    seen += 1
            elif family == 'softmin-alias':
                need((ordinal, process['path'], count, first) == (main_processes, 'alias-native', 40, 0),
                     'one original complete40 Saved process')
                expected = lib.jsonfile(directory / 'alias-reference.json')
                need(expected == fixed_reference['aliases'], 'all original40 and five returned-object lifetimes unchanged')
                actual = controls.execute_aliases(state, replay, expected, counters)
                need(actual == lib.jsonfile(directory / 'alias-actual.json'), 'all40 complete numerical and physical results')
            elif family == 'softmin-lifecycle':
                need((ordinal, process['path'], count, first) == (main_processes + 1, 'lifecycle-native', 110, 0),
                     'one original complete110 lifecycle process')
                expected = lib.jsonfile(directory / 'lifecycle-reference.json')
                need(expected == fixed_reference['lifecycle'], 'all110 original reference observations unchanged')
                actual = controls.execute_lifecycle(state, replay, expected, counters)
                need(actual == lib.jsonfile(directory / 'lifecycle-actual.json'), 'all110 complete numerical and physical results')
            else:
                raise AssertionError('undeclared native process family')
            replay.phase = 'terminal-owner-audit'
            need(replay.run([(53,)])[0]['value'] == 1, 'original independent terminal Owner audit')
            replay.finish()
            need(replay.frames == process['frames'], 'every physical frame consumed exactly once')
            refusals += replay.refusals
            replay_rows.append(dict(path=process['path'], pid=replay.pid, frames=replay.frames, family=family,
                complete_physical_owner_sequence=True, numerical_predicates_replayed=True))
            owners.cache.clear()
            if (ordinal + 1) % 16 == 0:
                print(json.dumps(dict(stage='pure-softmin-physical-replay', sessions=ordinal + 1,
                                      total=len(processes))), flush=True)
        need(seen == 1576 and owners.observed == set(owners.rows), 'all original cases and every complete Owner consumed')
        need(counters == report['numerical_checks'] and counters['identity_returns'] == 35,
             'entire numeric counter dictionary and all35 returned references exactly replay')
        need(sum(row['frames'] for row in replay_rows) == report['frames'], 'complete actual frame census')
        custody = load(ROOT / 'tests/pinned_reference_custody.py', 'gelu_replayed_official_custody', common.CUSTODY)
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
        result = dict(schema='heptatorch.softmin-final1300.complete-pure-readback.v1',
            status='PASS_COMPLETE1576_40_110_NUMERICAL_AND_PHYSICAL_REPLAY',
            source_sha256=report['source_sha256'], native_sha256=report['native_sha256'],
            functions=report['functions'], native_report_sha256=args.expected_report_sha256,
            source_contract_sha256=args.expected_source_contract_sha256,
            independent_cold_builds_checked=1, two_cold_builds_checked=False,
            reader_sha256=sha(this), frozen_replay_source_sha256=FROZEN_REPLAY,
            only_replay_constant_adapted='NATIVE', cases=1576, successful_forwards=1440,
            forward_dimension_refusals=136, no_autograd_cases=144, first_leaf_backwards=1296,
            repeat_leaf_backwards=1296, main_backward_transactions=2592,
            alias_cases=40, lifecycle_cases=110, targeted_return_lifetime_cases=5,
            raw_F32_words_exact=True, all_original_reference_fields_unchanged=True,
            direct_gradient_words_compared=True, direct_gradient_return_metadata_independently_observed=False,
            same_edge_protocol_used_for_cross_edge_gradient=False, allocation_resource_qualification=False,
            native_processes=len(processes), frames=sum(row['frames'] for row in replay_rows),
            refusal_frames=refusals, complete_numerical_checks=counters,
            physical_owner_files=len(owners.rows),
            physical_owner_bytes=sum(row['bytes'] for row in owners.rows.values()),
            original_numeric_predicates_reused=True, independently_reimplemented_all_predicates=False,
            complete_execution_directory_verified=True,
            all_original_requests_responses_and_owner_bytes_consumed=True,
            reference_custody=reference_result, installed_wheel_custody=wheel_result,
            native_executed_by_reader=False, Torch_executed_by_reader=False,
            process_execution_and_proc_access_refused_by_audit_hook=True,
            qualification_of_other_candidates_transferred=False,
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
    for name in ('expected-report-sha256', 'expected-reader-sha256',
                 'expected-source-contract-sha256', 'expected-native-sha256'):
        parser.add_argument('--' + name, required=True)
    run(parser.parse_args())
