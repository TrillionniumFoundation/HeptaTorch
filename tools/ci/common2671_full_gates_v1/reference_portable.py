"""Admit unchanged historical collector receipts through an exact restored capsule."""
from pathlib import Path
import hashlib
import importlib.util
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAPSULE = ROOT / 'artifacts/current_runtime/common2671_gate_inputs_v1'
CI_FILES = ('reference_portable.py', 'logical_native.py', 'logical_replay.py', 'run.py', 'input-lock.json')


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def source_paths():
    return [*(HERE / n for n in CI_FILES), *(CAPSULE / n for n in ('capture.py', 'restore.py', 'capsule-manifest.json')),
            ROOT / '.github/workflows/hia-common2671-full-gates.yml']


def verify_original_invocation(process, report, directory, current_here, current_root):
    lock_raw = (HERE / 'input-lock.json').read_bytes()
    lock = json.loads(lock_raw)
    need(lock['schema'] == 'heptatorch.common2671.hosted-input-lock.v1', 'explicit common2671 CI input lock')
    manifest_path = CAPSULE / 'capsule-manifest.json'
    need(identity(manifest_path) == lock['supplemental_manifest'], 'entire frozen supplemental manifest')
    verifier = load(CAPSULE / 'restore.py', 'common2671_complete_restored_reference_reader')
    directory = Path(directory).absolute()
    need(directory.resolve(strict=True) == directory and directory.name == 'logical_not_reference',
         'literal declared restored logical reference root without aliases')
    custody = verifier.verify_restored(directory.parent)
    manifest = json.loads(manifest_path.read_bytes())
    historical = manifest['original_logical_reference_invocation']
    need(historical['current_capture_rechecked_original_path_relation'] is True,
         'original argv/interpreter relation was physically rechecked during capture')
    need(process['argv'] == historical['argv']
         and process['argv'][1:] == ['-I', '-B', historical['original_collector'], '--output', historical['original_reference_directory']]
         and report['interpreter'] == historical['resolved_interpreter'],
         'unchanged entire original argv and interpreter identity')
    for name, field in [('process.json', 'original_process_identity'), ('report.json', 'original_report_identity')]:
        need(identity(directory / name) == {k: historical[field][k] for k in ('bytes', 'sha256')},
             'whole unchanged actual collector receipt: ' + name)
    need(Path(current_root).resolve() == ROOT and Path(current_here).resolve() == ROOT / 'tests/rankn_logical_not_v2',
         'current frozen original731 code resolves to this checkout')
    expected = {k: historical['original_collector_identity'][k] for k in ('bytes', 'sha256')}
    need(identity(Path(current_here) / 'reference.py') == expected
         == identity(directory / 'producer/tests/rankn_logical_not_v2/reference.py'),
         'same complete actual collector source at restored and current paths')
    need((HERE / 'input-lock.json').read_bytes() == lock_raw, 'entire CI input lock unchanged')
    return dict(schema='heptatorch.common2671.original-reference-path-mapping.v1',
                status='PASS_UNCHANGED_ORIGINAL_INVOCATION_AND_COMPLETE_CAPSULE_MAPPING',
                historical=historical, current_reference_directory=str(directory), current_repository=str(ROOT),
                complete_capsule=custody,
                source_producers={str(p.relative_to(ROOT)): identity(p) for p in source_paths()},
                old_process_or_report_bytes_rewritten=False,
                original_current_host_absolute_path_predicate_replaced_explicitly=True,
                all_original_source_population_numerical_Owner_process_EOF_predicates_retained=True,
                actual_Torch_reexecuted=False, native_executed_by_mapping=False)
