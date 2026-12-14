"""Complete record reader for the official four-case reference.

Offline recovery revision 2. The earlier unpersisted reader body is not claimed
as an ancestor with a byte inverse. This module does not execute Torch.
"""
from pathlib import Path
import json

from reader_support import need, sha

SOURCES = {
    'collect.py': (8202, '4a165e62153a09b28b17f697aedd39f3007d99784dc17f266bdd15ba5b4c5669'),
    'fixed-four-plan.json': (24470, '3a6744e20407b6e9b3fd05d073a9a06e7bb5929b15216412b581d87182bc6173'),
    'reference-observer.py': (12583, '496bfcb4bea108c4694be7b0ee4c4ea40390bb41ccd581e33e4f0036b2e6e3d8'),
    'reference.py': (4570, 'c33be2569256c4c057e0a78f5b585a187b66809b490586e268e23caeafb8b038'),
    'reference_support.py': (5224, '5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f'),
}
COORDINATORS = {
    'tests/current_runtime_process.py': (9586, '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),
    'tests/rankn_float_copysign_v1/reference_environment.py': (7644, '04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1'),
    'tests/pinned_reference_custody.py': (52536, 'fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e'),
}
WHEEL_SHA = '0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3'
ANCHOR_SHA = '0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0'
PRIVATE_CODE = ("import pathlib,sys; p=pathlib.Path(sys.argv[1]); "
    "assert pathlib.Path(sys.executable)==p/'bin/python3.12'; "
    "assert pathlib.Path(sys.prefix)==p and pathlib.Path(sys.base_prefix)==p; "
    "assert all(not pathlib.Path(x).exists() or pathlib.Path(x).resolve().is_relative_to(p) for x in sys.path); "
    "print(sys.version)")
STAGES = ('installation-before', 'private-interpreter',
          'fixed4-automatic-backward', 'installation-after')
FIELDS = ('shape', 'strides', 'numel', 'storage_offset', 'storage_bytes', 'version',
          'requires_grad', 'is_leaf', 'grad_fn', 'physical_hex', 'logical_hex',
          'contiguous', 'channels_last', 'dtype', 'element_width', 'is_view', 'base_is_none')


def record(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def ordinary_absolute(value):
    need(isinstance(value, str), 'original absolute path string')
    path = Path(value)
    need(path.is_absolute() and '..' not in path.parts and str(path) == value,
         'canonical original path syntax')
    return path


def process(root, label, inputs):
    folder = root / 'processes' / label
    receipt = inputs.json(folder / 'runner.json')
    streams = {name: inputs.read(folder / ('runner.' + name)) for name in ('stdout', 'stderr')}
    need(receipt['started'] is True and receipt['exit_code'] == 0
         and receipt['timeout_seconds'] == 900
         and receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True
         and receipt['forced_cleanup'] is False
         and not receipt.get('timed_out') and not receipt.get('execution_error')
         and receipt['cleanup_errors'] == [] and receipt['running_descendants_after_cleanup'] == []
         and receipt['terminated_process_groups'] == []
         and receipt['termination_method'] == 'exact-PID-starttime-and-pidfd-signals',
         ('complete original clean custody process', label))
    need(type(receipt['pid']) is int and receipt['pid'] > 0
         and any(row['pid'] == receipt['pid'] for row in receipt['tracked_processes']),
         'original child PID is represented in its original process tree')
    for name, raw in streams.items():
        need(len(raw) == receipt[name + '_bytes'] and sha(raw) == receipt[name + '_sha256'],
             ('whole original process stream through EOF', label, name))
    need(set(p.name for p in folder.iterdir()) == {'runner.json', 'runner.stdout', 'runner.stderr'},
         'complete exact three-file original child record directory')
    return receipt, streams


def read_all(root, repository, inputs):
    root = Path(root).resolve(strict=True)
    repository = Path(repository).resolve(strict=True)
    here = Path(__file__).resolve().parent
    custody = inputs.json(root / 'report.json')
    need(custody['schema'] == 'heptatorch.typed-autograd217.reference-custody.v1'
         and custody['status'] == 'PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION'
         and custody['native_executed'] is False
         and custody['full_pytorch_rewrite_complete'] is False
         and custody['wheel_members'] == 12567
         and custody['complete_installation_verified_before_and_after'] is True
         and custody['fresh_staged_reference_sources_executed'] is True
         and custody['private_interpreter_executed'] is True,
         'complete successful original custody collection, not a numerical comparison')
    source_inventory = {}
    for name, (size, digest) in SOURCES.items():
        wanted = dict(bytes=size, sha256=digest)
        current = inputs.read(here / name, wanted)
        staged = inputs.read(root / 'producer' / name, wanted)
        need(current == staged, 'whole frozen and actually staged reference source')
        source_inventory[name] = record(staged)
    need(custody['source_files'] == source_inventory
         and set(p.name for p in (root / 'producer').iterdir()) == set(SOURCES),
         'complete original five-source inventory and staged directory')
    coordinator_inventory = {}
    for name, (size, digest) in COORDINATORS.items():
        path = repository / name
        raw = inputs.read(path, dict(bytes=size, sha256=digest))
        coordinator_inventory[str(path)] = record(raw)
    need(custody['coordinator_files'] == coordinator_inventory,
         'whole exact original three custody and process coordinator sources')
    prefix = ordinary_absolute(custody['private_prefix'])
    python = prefix / 'bin/python3.12'
    rows = custody['processes']
    need(len(rows) == 4 and [row['stage'] for row in rows] == list(STAGES),
         'all four original custody processes in order')
    receipts, streams = {}, {}
    for row, label in zip(rows, STAGES):
        need(set(row) == {'stage', 'receipt'}
             and row['receipt'] == str(root / 'processes' / label / 'runner.json'),
             'original process receipt path, not a synthesized process identity')
        receipts[label], streams[label] = process(root, label, inputs)
    first_argv = receipts['installation-before']['argv']
    need(type(first_argv) is list and len(first_argv) == 17, 'whole original installation argv')
    copied_path = ordinary_absolute(first_argv[14])
    copied = inputs.read(copied_path, custody['copied_manifest'])
    head = ['/usr/bin/env', 'ATEN_CPU_CAPABILITY=avx2', 'OMP_NUM_THREADS=1',
            'MKL_NUM_THREADS=1', 'OPENBLAS_NUM_THREADS=1', str(python), '-I', '-B']
    verifier = repository / 'tests/rankn_float_copysign_v1/reference_environment.py'
    commands = {
        label: head + [str(verifier), '--prefix', str(prefix),
            '--wheel', str(prefix / 'pytorch-reference-wheel.whl'),
            '--copied-manifest', str(copied_path), '--output', str(root / (label + '.json'))]
        for label in ('installation-before', 'installation-after')}
    commands['private-interpreter'] = head + ['-c', PRIVATE_CODE, str(prefix)]
    commands['fixed4-automatic-backward'] = head + [
        str(root / 'producer/reference.py'), '--output', str(root / 'reference')]
    for label in STAGES:
        need(receipts[label]['argv'] == commands[label], ('entire actual unmodified argv', label))
    version_raw = streams['private-interpreter']['stdout']
    need(version_raw.startswith(b'3.12.') and version_raw.endswith(b'\n')
         and len(version_raw.splitlines()) == 1, 'actual isolated private CPython3.12 startup output')
    before = inputs.json(root / 'installation-before.json')
    after = inputs.json(root / 'installation-after.json')
    need(before == after and json.loads(streams['installation-before']['stdout']) == before
         and json.loads(streams['installation-after']['stdout']) == after,
         'both whole original installation reports agree with their own entire stdout')
    need(before['status'] == 'PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION'
         and before['prefix'] == str(prefix) and before['python'] == str(python)
         and before['wheel'] == dict(path=str(prefix / 'pytorch-reference-wheel.whl'),
                                    bytes=209530490, sha256=WHEEL_SHA)
         and before['wheel_members'] == 12567 and before['wheel_member_bytes'] == 751277549
         and before['copied_manifest_sha256'] == sha(copied)
         and before['original_custodian_sha256'] == COORDINATORS['tests/pinned_reference_custody.py'][1]
         and before['original_wheel_anchor_sha256'] == ANCHOR_SHA
         and before['native_executed'] is False and before['torch_executed'] is False,
         'entire fixed official wheel, anchor and actual copied Python/support manifest')
    for flag in ('complete_wheel_member_bytes_and_modes_verified',
                 'original_immutable_member_and_installed_mode_predicates_used',
                 'pip_rewritten_RECORD_checked_as_copied_installation_metadata',
                 'all_regular_files', 'all_single_link', 'all_private_inodes_unique',
                 'public_installation_not_reused'):
        need(before[flag] is True, ('original full installation predicate', flag))
    need(custody['wheel'] == before['wheel']
         and custody['installation_files'] == before['installation_files'],
         'custody summary equals its complete installation reports')
    reference_root = root / 'reference'
    report = inputs.json(reference_root / 'report.json')
    observer_raw = inputs.read(reference_root / 'observer-report.json')
    observations_raw = inputs.read(reference_root / 'observations.jsonl')
    observer = json.loads(observer_raw)
    need(report == custody['reference']
         and report['schema'] == 'heptatorch.typed-autograd217.reference-capture.v1'
         and report['status'] == 'PASS_REFERENCE_CAPTURE_COMPLETE4'
         and report['source_inventory'] == source_inventory
         and report['observations'] == record(observations_raw)
         and report['observer_report'] == record(observer_raw)
         and report['torch_version'] == '2.15.0+cpu' and report['python'] == str(python),
         'whole original worker report, producer identities and both full outputs')
    for flag in ('no_candidate_executed', 'integer_model_not_used_as_reference',
                 'all_errors_preserved', 'observation_equality_not_yet_established',
                 'original_denominator_preserved', 'current_private_custody_provided_by_collector'):
        need(report[flag] is True, ('original worker declaration', flag))
    need(observer['schema'] == 'heptatorch.typed-autograd217.reference4-observer.v1'
         and observer['fixed_recipe_sha256'] == SOURCES['fixed-four-plan.json'][1]
         and observer['original_recipes'] == observer['lifetime_instances'] == 4
         and observer['torch_runtime_custody'] == 'EXTERNAL_SUPERVISOR_REQUIRED'
         and observer['candidate_executed'] is False
         and observer['automatic_backward_observed'] is True
         and observer['general_DAG_qualified'] is False
         and observer['native_wire_controls_not_emulated'] ==
             ['native-late-multi-command-rollback', 'old-public-handle-refused'],
         'original direct automatic-backward observer and explicit native-only boundary')
    plan = inputs.json(here / 'fixed-four-plan.json')
    need(plan['declared_cases'] == 4 and plan['compared_snapshot_fields'] == list(FIELDS),
         'frozen full four-case and complete17-field contract')
    lines = observations_raw.splitlines(keepends=True)
    rows = observer['rows']
    need(len(lines) == len(rows) == len(plan['cases']) == 4, 'all four original observation lines')
    counts = dict(cases=4, lifetimes=4, success=0, errors=0, checkpoints=0, snapshots=0, fields=0)
    actual = []
    for index, (line, row, recipe) in enumerate(zip(lines, rows, plan['cases'])):
        value = json.loads(line)
        need(line.endswith(b'\n') and record(line) ==
             {'bytes': row['bytes'], 'sha256': row['sha256']},
             'complete original JSONL line and its original ledger')
        need(value['case_id'] == row['case_id'] == recipe['case_id'] == index
             and value['dtype'] == row['dtype'] == recipe['dtype']
             and value['order'] == row['order'] == recipe['order']
             and value['recipe'] == recipe and value['status'] == row['status']
             and value['status'] in ('ok', 'error')
             and value['no_candidate_executed'] is True and value['no_model_expectation_used'] is True
             and value['automatic_backward'] is True
             and value['retain_graph_argument_not_supplied'] is True
             and value['create_graph_argument_not_supplied'] is True,
             'original case identity, complete input and actual outcome')
        timeline = value['timeline']
        labels = [item['label'] for item in timeline]
        need(len(set(labels)) == len(labels)
             and labels == recipe['common_checkpoints'][:len(labels)],
             'actual timeline is an unaltered prefix of the frozen checkpoint order')
        snapshots = 0
        for item in timeline:
            roles = set(item['snapshots'])
            need(roles == set(recipe['expected_snapshot_roles'][item['label']])
                 and roles == set(item['tensor_identities']) == set(item['public_counts']),
                 'every full snapshot, Tensor identity and public-count role')
            for snap in item['snapshots'].values():
                need(set(snap) == set(FIELDS), 'exact original17 observed fields')
            for ident in item['tensor_identities'].values():
                need(set(ident) == {'python_id', 'tensor_impl', 'storage_impl'}
                     and all(type(number) is int and number > 0 for number in ident.values()),
                     'actual unmodified identity values')
            snapshots += len(roles)
        need(len(timeline) == row['checkpoints'] and snapshots == row['snapshots'] == value['snapshots'],
             'whole original checkpoint and snapshot census')
        if value['status'] == 'ok':
            need(labels == recipe['common_checkpoints'] and value['stage'] == 'complete',
                 'successful reference reached every declared checkpoint')
        else:
            need(set(value['error']) == {'type', 'message', 'traceback'}
                 and value['error']['traceback'], 'complete original reference exception retained')
        actual.append(value)
        counts['success' if value['status'] == 'ok' else 'errors'] += 1
        counts['checkpoints'] += len(timeline)
        counts['snapshots'] += snapshots
    counts['fields'] = 17 * counts['snapshots']
    need(counts == report['counts']
         and json.loads(streams['fixed4-automatic-backward']['stdout']) ==
             dict(status=report['status'], counts=counts),
         'whole original worker stdout equals the complete captured observations')
    need(set(p.name for p in reference_root.iterdir()) ==
         {'report.json', 'observer-report.json', 'observations.jsonl'},
         'entire original successful worker output directory')
    need(set(p.name for p in root.iterdir()) ==
         {'report.json', 'producer', 'processes', 'installation-before.json',
          'installation-after.json', 'reference'},
         'entire original successful custody output directory')
    need(set(p.name for p in (root / 'processes').iterdir()) == set(STAGES),
         'exact original four child directories')
    return actual, dict(schema='heptatorch.typed-autograd217.reference-record-proof.v2',
        counts=counts, original_processes=receipts, original_process_streams={
            label: {name: record(raw) for name, raw in streams[label].items()} for label in STAGES},
        source_files=source_inventory, coordinator_files=coordinator_inventory,
        copied_manifest=record(copied), whole_installation_reports_equal=True,
        wheel_members=12567, wheel_member_bytes=751277549,
        actual_observation_errors_retained=True,
        reader_Torch_executed=False, reader_native_executed=False,
        complete_capture_is_not_numerical_equality=True)
