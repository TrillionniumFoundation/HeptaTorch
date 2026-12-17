"""Exact unchanged reference mapping with actual full official-wheel readback."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAPSULE = ROOT / 'artifacts/current_runtime/common2699_gate_inputs_v1'
OLD_CI = ROOT / 'tools/ci/common2671_full_gates_v1'
CI_FILES = ('run.py', 'input-lock.json', 'reference_portable.py', 'wheel_readback.py', 'driver.py',
            'logical_native.py', 'logical_replay.py', 'typed_native.py', 'typed_replay.py',
            'retained_adapter.py', 'retained_native.py', 'retained_replay.py',
            'layout_native.py', 'layout_replay.py', 'source_preflight.py', 'donor.py', 'README.md')
CONFIGURATION = {}
CURRENT_WHEEL_PROOF = None


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def identity(path):
    p = Path(path)
    need(p.is_file() and not p.is_symlink(), 'complete ordinary mapping input')
    a = p.stat()
    with p.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    b = p.stat()
    fields = ('st_dev', 'st_ino', 'st_size', 'st_mode', 'st_mtime_ns', 'st_ctime_ns')
    need(all(getattr(a, k) == getattr(b, k) for k in fields), 'mapping input stable during complete read')
    return dict(bytes=a.st_size, sha256=digest)


def source_paths():
    previous = load(OLD_CI / 'reference_portable.py', 'common2699_complete_old_mapping_paths')
    return sorted(set(previous.source_paths() + [HERE / name for name in CI_FILES]
        + [CAPSULE / name for name in ('capture.py', 'restore.py', 'capsule-manifest.json', 'capture-readback.json', 'README.md')]
        + [ROOT / '.github/workflows/hia-common2699-full-gates.yml']))


def configure_reference(wheel, reference_inputs):
    global CURRENT_WHEEL_PROOF
    desired = dict(wheel=str(Path(wheel).resolve(strict=True)),
                   reference_inputs=str(Path(reference_inputs).resolve(strict=True)))
    need(not CONFIGURATION or CONFIGURATION == desired, 'explicit reference paths cannot change within one gate')
    CONFIGURATION.update(desired)
    CURRENT_WHEEL_PROOF = None


def capsule():
    need(set(CONFIGURATION) == {'wheel', 'reference_inputs'}, 'both explicit hosted reference paths required')
    reader = load(CAPSULE / 'restore.py', 'common2699_complete94_physical_mapping')
    custody = reader.verify_restored(CONFIGURATION['reference_inputs'])
    raw, manifest = reader.read_manifest()
    return manifest, custody


def begin_reference(directory):
    global CURRENT_WHEEL_PROOF
    capsule()
    reader = load(HERE / 'wheel_readback.py', 'common2699_actual_complete_official_wheel_reader')
    CURRENT_WHEEL_PROOF = reader.verify(CONFIGURATION['wheel'], CONFIGURATION['reference_inputs'])
    return CURRENT_WHEEL_PROOF


def wheel_proof():
    need(CURRENT_WHEEL_PROOF is not None, 'complete official wheel was physically read for this reference admission')
    need(identity(CONFIGURATION['wheel']) == {k: CURRENT_WHEEL_PROOF['wheel'][k] for k in ('bytes', 'sha256')},
         'entire official wheel remains identical during mapped reference reads')
    return CURRENT_WHEEL_PROOF


def loaded_member(name, original_record, directory):
    manifest, unused = capsule()
    prefix = Path(directory).name
    need(prefix in ('retained_reference', 'layout_reference'), 'explicit retained/layout member map')
    historical = manifest['invocations'][prefix]
    original_report = json.loads((Path(directory) / 'report.json').read_bytes())
    need(original_report['loaded_members_before'][name] == original_record,
         'complete original loaded-member record remains unchanged')
    expected = historical['loaded_members_physically_rehashed'][name]
    actual = wheel_proof()['selected_members'][name]
    need({k: actual[k] for k in ('bytes', 'sha256')} == {k: expected[k] for k in ('bytes', 'sha256')}
         == {k: original_record[k] for k in ('bytes', 'sha256')},
         'entire actual official-wheel bytes equal the original physically loaded member')
    return {k: actual[k] for k in ('bytes', 'sha256')}


def verify_original_invocation(kind, process, report, directory, current_here, current_root, extra=()):
    manifest, custody = capsule()
    directory = Path(directory).absolute()
    need(directory.resolve(strict=True) == directory and Path(current_root).resolve() == ROOT,
         'literal current checkout and reference directory')
    if kind == 'logical':
        previous = load(OLD_CI / 'reference_portable.py', 'common2699_complete_original731_reference_map')
        prior = previous.verify_original_invocation(process, report, directory, current_here, current_root)
        begin_reference(directory)
        historical = prior['historical']
    else:
        prefix = {'typed': 'typed_reference', 'retained': 'retained_reference', 'layout': 'layout_reference'}[kind]
        need(directory == Path(CONFIGURATION['reference_inputs']) / prefix, 'the entire named restored original capture')
        historical = manifest['invocations'][prefix]
        need(historical['original_path_relation_physically_rechecked'] is True
             and process['argv'] == historical['argv']
             and process['argv'][1:] == ['-I', '-B', historical['original_collector'], '--output',
                                         historical['original_reference_directory'], *historical['actual_additional_arguments']]
             and list(extra) == historical['actual_additional_arguments']
             and report['interpreter'] == historical['resolved_interpreter'],
             'entire unchanged historical invocation and actual resolved interpreter relation')
        need(Path(current_here).resolve() == ROOT / historical['original_package'],
             'current exact frozen original reference package')
        for name, key in (('process.json', 'process'), ('report.json', 'report')):
            need(identity(directory / name) == {k: historical[key][k] for k in ('bytes', 'sha256')},
                 'whole unchanged original process/report mapping')
        expected = {k: historical['collector'][k] for k in ('bytes', 'sha256')}
        need(identity(Path(current_here) / 'reference.py') == expected
             == identity(directory / 'producer' / historical['original_package'] / 'reference.py'),
             'all original current/captured collector bytes equal')
        prior = None
        if kind == 'typed': begin_reference(directory)
    wheel = wheel_proof()
    return dict(schema='heptatorch.common2699.complete-reference-host-mapping.v1',
        status='PASS_UNCHANGED_CAPTURE_AND_COMPLETE_OFFICIAL_WHEEL_MAPPING',
        population=kind, historical=historical, current_reference_directory=str(directory),
        current_repository=str(ROOT), complete_original731_mapping=prior, complete94_capsule=custody,
        official_wheel=wheel,
        source_producers={str(path.relative_to(ROOT)): identity(path) for path in source_paths()},
        original_process_report_and_warning_bytes_rewritten=False,
        historical_absolute_paths_explicitly_mapped=True, fresh_Torch_reference_claimed=False,
        new_host_full12567_installation_measured=False, original_captured12567_installation_reader_preserved=True,
        all_original_numeric_graph_Owner_EOF_predicates_retained=True,
        actual_Torch_reexecuted=False, native_executed_by_mapping=False)


def warning_source(name, pin):
    manifest, unused = capsule()
    relative = 'warning_sources/torch/' + name
    expected = manifest['members'][relative]
    need(expected['original_path'] == pin['path'], 'exact historical warning source path')
    path = Path(CONFIGURATION['reference_inputs']) / relative
    actual = identity(path)
    wheel = wheel_proof()['selected_members']['torch/' + name]
    need(actual == {k: pin[k] for k in ('bytes', 'sha256')}
         == {k: expected[k] for k in ('bytes', 'sha256')}
         == {k: wheel[k] for k in ('bytes', 'sha256')},
         'entire restored actual warning source also equals full-read official-wheel member')
    return actual


def failure_path(pin):
    manifest, unused = capsule()
    relative = 'strict_layout_capture/process.json'
    expected = manifest['members'][relative]
    path = Path(CONFIGURATION['reference_inputs']) / relative
    need(expected['original_path'] == pin['path']
         and identity(path) == {k: pin[k] for k in ('bytes', 'sha256')},
         'complete original strict failure maps to all four preserved stage files')
    return path
