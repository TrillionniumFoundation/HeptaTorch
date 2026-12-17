#!/usr/bin/env python3
"""Freeze actual original-group input censuses without executing a tensor program.

Each source family is imported in a fresh isolated child. Children prohibit
subprocess/native/Torch execution, preserve full-source derivations, and record
every existing repository file opened while producing their declared census.
The parent also binds the original immutable fixture archives and manifests.
"""
import argparse
import ast
import hashlib
import importlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED = ROOT / 'tools/ci/common2699_full_gates_v1/run.py'
SHARED_SHA = '6872156e91e4e0532e11cdb082ae1f13d0f9b4405399b8142c55a644d621b34e'
SCHEMA = 'heptatorch.common2699.original-groups.frozen-inputs.v1'
FAMILIES = ('historical', 'f32', 'original76', 'sum32')
PACKAGES = {
    'historical': 'tests/common2699_original35_v1',
    'f32': 'tests/common2699_original_f32_v1',
    'original76': 'tests/common2699_original76_v1',
    'sum32': 'tests/common2699_original_sum32_v1',
}
FIXTURE_SOURCE_SHA = 'a8c00f1958bf9166d1e36c012bec95b29333a6cd434a19b2296c5ce4434c175b'
FINAL_SOURCE_SHA = 'ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618'
EXPLICIT_ORIGINAL_FILES = (
    'tests/current_runtime_historical/profile.py',
    'tests/current_runtime_historical/run.py',
    'tests/current_runtime_admission.py',
    'tests/current_runtime_torch.py',
    'tests/current_runtime_legacy/run.py',
    'tests/current_runtime_legacy/sum32.py',
    'tests/current_runtime_legacy/identity-proof.json',
    'tests/qualify_current_runtime.py',
    'tests/current_runtime_fixtures.py',
    'tests/current_runtime_process.py',
    'tests/sum_f32_review/fusion.py',
    'tests/sum_f32_review/fusion_support.py',
    'tests/sum_f32_review/fusion-source.json',
    'tools/current_runtime/qualification.py',
    'tools/current_runtime/integrated_activation1177_gradfn_mode/observer_adapter.py',
    'tools/current_runtime/source/runtime.hepta',
    'continuation/20261117/evidence/root-sum-integral-original76-reviewed-intent-v1.json',
    'continuation/20261117/evidence/root-sum-integral-native24-reviewed-intent-v2.json',
    'tests/differentiable_view_native_review/replay_direct_view14.py',
    'tests/differentiable_view_shape_review/identity_epochs.py',
    'tests/differentiable_view_shape_review/native_observer_shape02.py',
    'tests/differentiable_view_shape_review/replay_shape26_r3.py',
)


def need(value, message):
    if not value:
        raise ValueError(message)


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def save(path, value):
    path = Path(path)
    with path.open('xb') as stream:
        stream.write(json_bytes(value))


def whole(path, expected=None):
    path = Path(path).absolute()
    need(path.is_relative_to(ROOT), 'repository input stays within the selected checkout')
    need(not path.is_symlink() and path.resolve(strict=True) == path,
         'ordinary input path without symlink relocation')
    before = path.stat()
    need(stat.S_ISREG(before.st_mode), 'complete regular source or fixture')
    raw = path.read_bytes()
    after = path.stat()
    fields = lambda row: (row.st_dev, row.st_ino, row.st_mode, row.st_size,
                          row.st_mtime_ns, row.st_ctime_ns)
    need(fields(before) == fields(after), 'stable whole-file source input: ' + str(path))
    pin = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    need(expected is None or pin['sha256'] == expected, 'whole source SHA: ' + str(path))
    return raw, pin, stat.S_IMODE(before.st_mode)


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def snapshot(paths):
    rows = {}
    for path in sorted(set(Path(path).absolute() for path in paths)):
        unused, pin, mode = whole(path)
        rows[str(path.relative_to(ROOT))] = dict(**pin, mode=mode)
    return rows


def constants(raw, names):
    wanted = set(names)
    values = {}
    for node in ast.parse(raw).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in wanted:
                values[node.targets[0].id] = ast.literal_eval(node.value)
    need(set(values) == wanted, 'all exact original fixture constants')
    return values


def late_integral_reader(output):
    """Execute the unchanged late source recovery; never execute its tensors."""
    output = output.absolute()
    need(not output.is_relative_to(ROOT) and not output.exists(),
         'fresh retained late-reader source evidence outside repository inputs')
    output.mkdir(parents=True, exist_ok=False)
    path = ROOT / 'tests/current_runtime_legacy/sum32.py'
    unused, source_pin, unused_mode = whole(
        path, '7cec93c961401e5013ea4e2b1b2cf227ba18a91bf5ae06d4fd75e15520ecabca')
    original = load(path, 'original_groups_complete_late_integral_source_recovery')
    need(original.INTEGRAL_INTENT == ROOT / (
        'continuation/20261117/evidence/root-sum-integral-native24-reviewed-intent-v2.json')
         and original.INTEGRAL_INTENT_SHA ==
         '4050bf41236f33080d590d0b65bbf1359f9834d4001eb64883a62cbef2153efc',
         'exact late source payload required by Integral, F32, original76 and Sum32')
    inputs = original.Inputs()
    recovered = original.recover_integral(output, inputs)
    need(not inputs.recheck(), 'every complete recovered source and original intent unchanged')
    manifest = json.loads(inputs.bind(recovered / 'source-manifest.json', original.INTEGRAL_SHA))
    need(manifest['file_count'] == len(manifest['files']) == 19,
         'entire nineteen-member original Integral source package recovered')
    return dict(complete_original_source=source_pin,
                original_recovery_function_executed_without_modification=True,
                complete_original_inputs=inputs.rows,
                recovered_source_manifest=dict(path=str(recovered / 'source-manifest.json'),
                                               **identity(recovered / 'source-manifest.json')),
                recovered_source_files=19, original_package_predicates_unchanged=True,
                native_executed=False, Torch_executed=False)


def family_census(family, census_output):
    """Import one canonical family only; no image admission or program executes."""
    need(family in FAMILIES, 'one explicit isolated source census')
    opened = set()

    def source_only(event, args):
        if event.startswith('subprocess.') or event in (
                'os.system', 'os.fork', 'os.forkpty', 'os.posix_spawn', 'os.exec'):
            raise RuntimeError('source census cannot execute a child: ' + event)
        if event == 'import' and args and (
                str(args[0]) in ('torch', 'numpy') or str(args[0]).startswith(('torch.', 'numpy.'))):
            raise RuntimeError('source census cannot import a numerical oracle: ' + str(args[0]))
        if event != 'open' or not args or not isinstance(args[0], (str, bytes, os.PathLike)):
            return
        path = Path(os.fsdecode(args[0])).absolute()
        if not path.is_relative_to(ROOT) or '.git' in path.relative_to(ROOT).parts:
            return
        mode = args[1] if len(args) > 1 else None
        flags = args[2] if len(args) > 2 else 0
        writes = isinstance(mode, str) and any(letter in mode for letter in 'wax+')
        writes |= isinstance(flags, int) and bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_TRUNC))
        need(not writes, 'source census cannot mutate an input: ' + str(path))
        if path.is_file():
            need(path.suffix != '.pyc', 'canonical census cannot execute a stale bytecode cache')
            opened.add(path)

    sys.addaudithook(source_only)
    late_reader = late_integral_reader(census_output)
    folder = ROOT / PACKAGES[family]
    sys.path.insert(0, str(folder))
    if family == 'historical':
        image = importlib.import_module('image')
        entry = importlib.import_module('entry')
        paths = set(image.producer_paths())
        planned = entry.planned(ROOT)
    elif family == 'f32':
        derive = importlib.import_module('derive')
        entry = importlib.import_module('entry')
        paths = set(derive.source_paths())
        planned = entry.planned()
    else:
        binding = importlib.import_module('binding')
        paths = set(binding.source_paths())
        planned = binding.planned()
    need(planned and all(isinstance(name, str) and isinstance(raw, bytes)
                        for name, raw in planned.items()), 'complete source-only derived files')
    derivations = {}
    for name, raw in sorted(planned.items()):
        if name.endswith('.py'):
            compile(raw, '<source-only-census>/' + name, 'exec', dont_inherit=True, optimize=0)
        elif name.endswith('.json'):
            json.loads(raw)
        derivations[name] = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    declared = sorted(str(Path(path).absolute().relative_to(ROOT)) for path in paths)
    # Finish the import-read closure before taking the complete before snapshot.
    paths.update(opened)
    before = snapshot(paths)
    paths.update(opened)
    before = snapshot(paths)
    after = snapshot(paths)
    need(before == after, 'every complete canonical source input unchanged')
    need(opened <= paths, 'every actual repository input opened by census is included')
    result = dict(schema='heptatorch.common2699.original-groups.isolated-source-census.v1',
                  status='PASS_COMPLETE_CANONICAL_SOURCE_CENSUS_ONLY', family=family,
                  package=PACKAGES[family], canonical_module_names=sorted(
                      name for name in ('image', 'entry', 'derive', 'binding', 'admission')
                      if name in sys.modules),
                  declared_source_paths=declared,
                  actual_repository_open_paths=sorted(str(path.relative_to(ROOT)) for path in opened),
                  full_source_files_before=before, full_source_files_after=after,
                  complete_derived_files=derivations, shared_inputs_collected_separately_by_parent=True,
                  complete_late_original_source_recovery=late_reader,
                  all_source_inputs_unchanged=True, child_execution_prohibited=True,
                  native_executed=False, Torch_executed=False, numerical_qualification_granted=False,
                  interpreter=dict(executable=sys.executable, version=sys.version,
                                   isolated=bool(sys.flags.isolated), no_site=bool(sys.flags.no_site),
                                   dont_write_bytecode=bool(sys.flags.dont_write_bytecode)))
    sys.stdout.buffer.write(json_bytes(result))
    sys.stdout.buffer.flush()


def explicit_original_inputs():
    paths = {ROOT / name for name in EXPLICIT_ORIGINAL_FILES}
    source, source_pin, unused = whole(ROOT / 'tests/current_runtime_fixtures.py', FIXTURE_SOURCE_SHA)
    final, final_pin, unused = whole(ROOT / 'tests/qualify_current_runtime.py', FINAL_SOURCE_SHA)
    fc = constants(source, (
        'BASELINE_ARCHIVE_SHA', 'BASELINE_MANIFEST_SHA',
        'ORIGINAL76_ARCHIVE_SHA', 'ORIGINAL76_MANIFEST_SHA',
        'F32_REFERENCE_ARCHIVE_SHA', 'F32_REFERENCE_MANIFEST_SHA', 'F32_READER_MANIFEST_SHA'))
    qc = constants(final, ('BOOL_ARCHIVE', 'BOOL_REFERENCE', 'SHARED_ARCHIVE',
                           'SHARED_ARCHIVE_SHA', 'SHARED_MANIFEST_SHA'))
    specifications = (
        ('validation/current-runtime-baseline', fc['BASELINE_ARCHIVE_SHA'], fc['BASELINE_MANIFEST_SHA']),
        ('validation/current-runtime76-reference', fc['ORIGINAL76_ARCHIVE_SHA'], fc['ORIGINAL76_MANIFEST_SHA']),
        ('validation/sum-f32-reference17', fc['F32_REFERENCE_ARCHIVE_SHA'], fc['F32_REFERENCE_MANIFEST_SHA']),
        (str(Path(qc['SHARED_ARCHIVE']).parent), qc['SHARED_ARCHIVE_SHA'], qc['SHARED_MANIFEST_SHA']),
    )
    fixtures = {}
    for relative, archive_sha, manifest_sha in specifications:
        archive, manifest = ROOT / relative / 'complete.tar.xz', ROOT / relative / 'manifest.json'
        unused, archive_pin, archive_mode = whole(archive, archive_sha)
        manifest_raw, manifest_pin, manifest_mode = whole(manifest, manifest_sha)
        parsed = json.loads(manifest_raw)
        if 'archive' in parsed:
            need(parsed['archive']['path'] == 'complete.tar.xz'
                 and parsed['archive']['bytes'] == archive_pin['bytes']
                 and parsed['archive']['sha256'] == archive_sha, 'whole original archive declaration')
        paths.update((archive, manifest))
        fixtures[relative] = dict(archive=dict(**archive_pin, mode=archive_mode),
                                 manifest=dict(**manifest_pin, mode=manifest_mode),
                                 original_schema=parsed['schema'],
                                 fixed_reference_reused=True, numerical_execution=False)
    bool_pins = {
        'report.json.xz': qc['BOOL_ARCHIVE'],
        'manifest.json': '243b78143a0e008355ee3e31c77ac3713765e0b51af6463cef665c5b79ba90ba',
        'execution.json': '40ec5a8f5762e7aa5d2164e5eba5c41d09f6197e55fecceead78e20476ee36df',
    }
    bool_rows = {}
    for name, pin in bool_pins.items():
        path = ROOT / 'validation/sum-bool27-reference' / name
        unused, actual, mode = whole(path, pin)
        paths.add(path)
        bool_rows[name] = dict(**actual, mode=mode)
    need(bool_rows['report.json.xz']['bytes'] == 16332, 'entire original Bool archive')
    reader_manifest = ROOT / 'tests/sum_f32_review/source-manifest.json'
    raw, manifest_pin, unused = whole(reader_manifest, fc['F32_READER_MANIFEST_SHA'])
    reader = json.loads(raw)
    need(reader['file_count'] == len(reader['files']) == 12, 'complete twelve-file original F32 reader')
    total = 0
    paths.add(reader_manifest)
    for relative, expected in reader['files'].items():
        need(Path(relative).name == relative, 'fixed reader member is one ordinary relative file')
        path = reader_manifest.parent / relative
        unused, actual, mode = whole(path, expected['sha256'])
        need(actual['bytes'] == expected['bytes'] and mode == expected['mode'],
             'whole exact original reader bytes and mode')
        paths.add(path)
        total += actual['bytes']
    need(total == reader['payload_bytes'] == 143365, 'all original F32 reader payload bytes')
    # The native readers execute the unchanged current800 -> historical700
    # transition chain inside their whole source inverse. Include the fixed
    # top-level transition producers and data as a deliberate source superset.
    transition_root = ROOT / 'tools/current_runtime'
    transition_paths = {path for pattern in ('*source_transition*.py', '*source_transition*.json')
                        for path in transition_root.glob(pattern) if path.is_file()}
    # Some transitions keep their bound deltas under a different JSON suffix.
    transition_paths.update(path for path in transition_root.glob('*.json') if path.is_file())
    need(transition_root / 'fusion_source_transition.py' in transition_paths
         and transition_root / 'cat_source_transition.py' in transition_paths,
         'complete legacy transition entry sources are present')
    paths.update(transition_paths)
    return paths, dict(original_fixture_producer=source_pin, original_final_qualifier=final_pin,
                       fixture_archives=fixtures, original_bool_reference=bool_rows,
                       original_bool_recovered_report_sha256=qc['BOOL_REFERENCE'],
                       f32_reader_manifest=manifest_pin, f32_reader_files=12,
                       f32_reader_payload_bytes=total,
                       explicit_original_paths=list(EXPLICIT_ORIGINAL_FILES),
                       legacy_transition_source_superset=sorted(
                           str(path.relative_to(ROOT)) for path in transition_paths))


def parent(output):
    output = output.absolute()
    need(not output.is_relative_to(ROOT) and not output.exists(),
         'fresh preparation evidence outside all repository inputs')
    output.mkdir(parents=True, exist_ok=False)
    (output / 'prepare_inputs.py').write_bytes(Path(__file__).read_bytes())
    result = dict(schema='heptatorch.common2699.original-groups.input-preparation.v1',
                  status='RUNNING', native_executed=False, Torch_executed=False,
                  compiler_executed=False, prior_source_report_counts_inherited=False,
                  numerical_qualification_granted=False, processes=[])
    lock_path = HERE / 'input-lock.json'
    try:
        need(not lock_path.exists(), 'never overwrite an earlier generated input lock')
        git_argv = ['git', 'rev-parse', '--verify', 'HEAD']
        with (output / 'git-head.stdout').open('xb') as out, (output / 'git-head.stderr').open('xb') as err:
            git = subprocess.run(git_argv, cwd=ROOT, stdin=subprocess.DEVNULL,
                                 stdout=out, stderr=err, timeout=30)
        need(git.returncode == 0 and (output / 'git-head.stderr').stat().st_size == 0,
             'actual checkout commit captured with complete streams')
        commit = (output / 'git-head.stdout').read_text().strip()
        need(len(commit) == 40 and all(c in '0123456789abcdef' for c in commit), 'complete actual Git commit')
        result.update(repository=str(ROOT), repository_commit=commit,
                      interpreter=dict(executable=sys.executable, version=sys.version,
                                       isolated=bool(sys.flags.isolated), no_site=bool(sys.flags.no_site),
                                       dont_write_bytecode=bool(sys.flags.dont_write_bytecode)))
        paths, proof = explicit_original_inputs()
        result['original_inputs'] = proof
        unused, shared_pin, unused_mode = whole(SHARED, SHARED_SHA)
        shared = load(SHARED, 'original_groups_separate_shared_census')
        shared_lock, shared_before = shared.fixed_inputs()
        paths.update(ROOT / name for name in shared_before)
        need(all(identity(ROOT / name) == pin for name, pin in shared_before.items()),
             'every shared declared complete input is actual')
        result['shared_source_census'] = dict(coordinator=shared_pin,
            complete_original_lock=shared_lock, complete_files_before=shared_before)
        expected_sources = {}
        census_pins = {}
        shared_count = len(shared_before)
        for family in FAMILIES:
            argv = [sys.executable, '-I', '-S', '-B', str(Path(__file__).resolve()), '--census', family,
                    '--census-output', str(output / (family + '-late-source'))]
            stdout, stderr = output / (family + '.stdout'), output / (family + '.stderr')
            save(output / (family + '-request.json'), dict(argv=argv, cwd=str(ROOT), timeout_seconds=240))
            started = time.monotonic()
            with stdout.open('xb') as out, stderr.open('xb') as err:
                process = subprocess.run(argv, cwd=ROOT, stdin=subprocess.DEVNULL,
                    stdout=out, stderr=err, timeout=240,
                    env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'})
            row = dict(family=family, argv=argv, cwd=str(ROOT), exit_code=process.returncode,
                       stdout_EOF=True, stderr_EOF=True, elapsed_seconds=time.monotonic()-started,
                       stdout=identity(stdout), stderr=identity(stderr))
            result['processes'].append(row)
            save(output / (family + '-process.json'), row)
            need(process.returncode == 0 and row['stderr']['bytes'] == 0,
                 'complete fresh canonical import and actual census: ' + family)
            data = json.loads(stdout.read_bytes())
            need(data['schema'] == 'heptatorch.common2699.original-groups.isolated-source-census.v1'
                 and data['status'] == 'PASS_COMPLETE_CANONICAL_SOURCE_CENSUS_ONLY'
                 and data['family'] == family
                 and data['native_executed'] is data['Torch_executed'] is False
                 and data['all_source_inputs_unchanged'] is True
                 and data['full_source_files_before'] == data['full_source_files_after'],
                 'complete unchanged source-only child result')
            for name, pin in data['full_source_files_before'].items():
                need(expected_sources.setdefault(name, pin) == pin,
                     'families agree on every shared whole-file identity')
                paths.add(ROOT / name)
            census_pins[family] = dict(report=row['stdout'],
                                      source_files=len(data['full_source_files_before']),
                                      complete_derived_files=len(data['complete_derived_files']))
        before = snapshot(paths)
        for name, pin in expected_sources.items():
            need(before[name] == pin, 'all isolated source inputs still match their full census')
        after = snapshot(paths)
        need(before == after, 'all original fixtures and actual producer inputs unchanged')
        # Directory-level source superset is also checked; a newly appearing
        # transition input cannot silently escape the preparation inventory.
        again_paths, again_proof = explicit_original_inputs()
        need(again_proof == proof and again_paths <= paths, 'original explicit inventory unchanged')
        again_shared_lock, shared_after = shared.fixed_inputs()
        need(again_shared_lock == shared_lock and shared_after == shared_before,
             'the whole original shared source set and lock remain unchanged')
        result['shared_source_census']['complete_files_after'] = shared_after
        frozen = {name: {key: pin[key] for key in ('bytes', 'sha256')}
                  for name, pin in sorted(before.items())}
        lock = dict(schema=SCHEMA, shared_coordinator_sha256=SHARED_SHA,
                    frozen_original_inputs=frozen,
                    prepared_from_repository_commit=commit,
                    actual_shared_input_count=shared_count,
                    isolated_census_families=list(FAMILIES),
                    fixed_original_fixtures_reused=True,
                    original_numeric_owner_error_or_rollback_predicates_modified=False,
                    prior_native_or_reference_qualification_transferred=False)
        save(lock_path, lock)
        saved = json.loads(lock_path.read_bytes())
        need(saved == lock and snapshot(paths) == before, 'complete written lock and all source bytes unchanged')
        result.update(status='PASS_FOUR_FRESH_CANONICAL_CENSUSES_AND_ALL_FIXED_ORIGINAL_INPUTS',
                      source_count=len(before), total_input_bytes=sum(p['bytes'] for p in before.values()),
                      actual_shared_input_count=shared_count, isolated_censuses=census_pins,
                      complete_inputs_before=before, complete_inputs_after=after,
                      all_inputs_unchanged=True, input_lock=dict(path=str(lock_path), **identity(lock_path)),
                      source_preparation_only=True, interpreter_numerical_qualification_transferred=False)
    except BaseException:
        result.update(status='FAIL_INPUT_PREPARATION_PRESERVED', traceback=traceback.format_exc(),
                      earlier_outputs_deleted=False)
        raise
    finally:
        save(output / 'report.json', result)
    print(json.dumps({name: result[name] for name in (
        'status', 'repository_commit', 'source_count', 'actual_shared_input_count',
        'total_input_bytes', 'input_lock')}, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--output', type=Path)
    modes.add_argument('--census', choices=FAMILIES)
    parser.add_argument('--census-output', type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated unoptimized source preparation without site or bytecode writes')
    if args.census is not None:
        need(args.census_output is not None, 'explicit retained late-reader evidence for each source census')
        family_census(args.census, args.census_output)
    else:
        need(args.census_output is None, 'late-reader output is set by each isolated child request')
        parent(args.output)


if __name__ == '__main__':
    main()
