"""Whole retained60006 cold/native/pure admission; never execute a product binary."""
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import stat
import types

HERE = Path(__file__).resolve().parent
ORIGINAL_ROOT = Path('/tmp/heptatorch_select_scatter60006_sixdtype_v2')
COUNTS = dict(accepted_recipes=130, accepted_lifecycles=260, separate_control_recipes=48,
              separate_control_lifecycles=96, lifecycles=356, frames=7200, owners=10964,
              snapshots=4284, fields=72828, relations=5912, relation_values=23648,
              refusals=2436, late_rollback=356, stale_refusals=972)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def admit(root, inp, support, fixtures):
    root = Path(root).resolve(strict=True)
    spec = json.loads(inp.read(HERE / 'evidence/retained-spec.json'))
    facts, manifests = {}, {}
    for stage, declared in spec['stages'].items():
        manifest = json.loads(inp.read(HERE / 'evidence' / (stage + '.complete-manifest.json'), declared['manifest']))
        manifests[stage] = manifest
        if stage == 'cold':
            count, size = manifest['member_count'], manifest['member_bytes']
            support.need(manifest['full_readback'] is True and not manifest['native_executed']
                         and not manifest['Torch_executed'], 'original cold archive is retained data only')
        else:
            count, size = manifest['files'], manifest['bytes']
            support.need(manifest['original_files_unchanged'] and manifest['whole_archive_member_reread'],
                         'original finite complete archive declaration')
        members = manifest['members']
        support.need(count == len(members) == declared['files']
                     and size == sum(r['bytes'] for r in members.values()) == declared['member_bytes'],
                     'all original archive members, without selecting only passing records')
        expected = {}
        for name, row in members.items():
            relative = PurePosixPath(name)
            support.need(not relative.is_absolute() and str(relative) == name and '..' not in relative.parts,
                         'contained original relative member')
            path = root / 'stages' / stage / name
            raw = inp.read(path, row)
            git = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
            support.need(git == row['git_blob_sha1'] and stat.S_IMODE(path.stat().st_mode) == row['mode'],
                         'complete current bytes, Git identity and original permission bits')
            facts[stage + '/' + name] = row
            expected[name] = {k: row[k] for k in ('bytes', 'sha256', 'mode')}
        support.need(support.census(root / 'stages' / stage) == expected,
                     'whole restored stage, with no aliases or additional current files')

    def read(relative):
        support.need(relative in facts, 'every original input belongs to a complete frozen manifest')
        return inp.read(root / 'stages' / relative, facts[relative])

    def document(relative):
        return json.loads(read(relative))

    def pin(relative):
        return {k: facts[relative][k] for k in ('bytes', 'sha256', 'git_blob_sha1')}

    def process(stage, name):
        receipt = document(stage + '/' + name + '/runner.json')
        stdout = read(stage + '/' + name + '/runner.stdout')
        stderr = read(stage + '/' + name + '/runner.stderr')
        support.need(receipt['started'] and receipt['exit_code'] == 0
                     and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not stderr
                     and receipt['stdout_bytes'] == len(stdout) and receipt['stdout_sha256'] == support.sha(stdout)
                     and receipt['stderr_bytes'] == 0 and receipt['stderr_sha256'] == support.sha(stderr)
                     and not any(receipt.get(k) for k in ('timed_out', 'forced_cleanup', 'execution_error',
                         'cleanup_errors', 'running_descendants_after_cleanup')),
                     'entire original actual supervisor, clean terminal and both complete streams')
        return receipt

    native_stage, pure_stage = 'finite-native-v2', 'finite-pure-v2'
    native_process = process(native_stage, 'process')
    pure_process = process(pure_stage, 'process')
    support.need(native_process == manifests[native_stage]['original_process']
                 and pure_process == manifests[pure_stage]['original_process'], 'same original finite processes')
    cold_process = process('cold', 'cold-supervision-v1')
    support.need(cold_process == manifests['cold']['original_supervisor'], 'same complete original cold program receipt')
    cold = document('cold/own-cold-v1/report.json')
    build = document('cold/own-cold-v1/native/build.json')
    source_name = 'cold/own-cold-v1/complete-inputs/source-v1/report.json'
    source = document(source_name)
    support.need(cold['status'] == 'PASS_OWN_SELECT_SCATTER60006_SIXDTYPE_COLD_ONLY'
                 and cold['source'] == spec['source'] and cold['native'] == spec['native']
                 and cold['source_functions'] == 2387 and cold['source_units'] == 43
                 and cold['tool_processes'] == 44 and cold['complete_artifacts'] == 135
                 and cold['all_inputs_unchanged'] is True
                 and all(cold[k] is False for k in ('result_executable_executed', 'torch_executed',
                     'runtime_qualified', 'qualification_transferred', 'prior_candidate_qualification_inherited'))
                 and pin(source_name) == cold['actual_SOURCE'] == spec['actual_SOURCE']
                 and pin('cold/own-cold-v1/native/heptatorch') == spec['native'],
                 'original own43/44/135/source/image, without any inherited numerical qualification')
    support.need(source['status'] == 'PASS_SOURCE_ONLY' and source['candidate'] == spec['source']
                 and source['unchanged_full_bodies'] == 2385 and source['composer_inverse']
                 and len(source['outputs']) == 49
                 and [source['partition'][k] for k in ('functions', 'blocks', 'instructions', 'units_planned')]
                     == [2387, 25302, 103094, 43], 'entire original source result and actual Python partition')
    for name, row in source['outputs'].items():
        actual = facts['cold/own-cold-v1/complete-inputs/source-v1/' + name]
        support.need(all(actual[k] == row[k] for k in ('bytes', 'sha256')), 'every complete original SOURCE output')
    support.need(len(cold['inputs']) == 78 and len(build['inputs']) == 51, 'all fixed original cold and portable inputs')
    for original, row in cold['inputs'].items():
        relative = str(Path(original).relative_to(ORIGINAL_ROOT))
        actual = facts['cold/own-cold-v1/complete-inputs/' + relative]
        support.need(all(actual[k] == row[k] for k in ('bytes', 'sha256')), 'complete original external cold input')
    for original, row in build['inputs'].items():
        relative = str(Path(original).relative_to(ORIGINAL_ROOT))
        candidates = ['cold/' + relative, 'cold/own-cold-v1/complete-inputs/' + relative]
        matching = [facts[n] for n in candidates if n in facts]
        support.need(matching and any(all(f[k] == row[k] for k in ('bytes', 'sha256')) for f in matching),
                     'complete original portable input binding')
    support.need(build['limits']['parameters'] == 16 and build['limits']['results'] == 3
                 and build['limits']['image_bytes'] == 16777216 and build['limits']['link_bytes'] == 33554432,
                 'all original compiler/linker resource limits')
    for row in cold['processes']:
        relative = str(Path(row['directory']).relative_to(ORIGINAL_ROOT))
        support.need(process('cold', relative) == row['receipt'], 'entire original partition/build child receipt')
    frozen_repo = HERE / 'evidence/original-repository'
    reader = load(root / 'stages/cold/cold-v1/artifacts43.py', 'scatter_original_artifacts43_reader')
    proof = reader.proof(frozen_repo)
    support.need(proof == cold['artifact_reader_proof'], 'entire original36-to43 reader derivation')
    bound = reader.bind(root / 'stages/cold/own-cold-v1/native', 2387,
                        'select_scatter60006_sixdtype_v2', frozen_repo)
    support.need(bound == cold['actual_artifact_binding'] and len(bound['artifacts']) == 135,
                 'unmodified original135-artifact reader checks every object, tool and44 full stream receipts')
    qbase = root / 'stages' / native_stage / 'execution-source/qualification'
    lock_raw = read(native_stage + '/execution-source/qualification/source-lock.json')
    support.need(support.sha(lock_raw) == '1d4aeaec35f34ecc825224ec70361525f32ffe4d88ec1dc344ed2d5008e8e957',
                 'entire original finite qualification contract')
    lock = json.loads(lock_raw)
    for name, expected in lock['qualification'].items():
        inp.read(qbase / name, expected)
    for name, expected in lock['repository'].items():
        inp.read(frozen_repo / name, expected)
    for name, expected in lock['source_package'].items():
        mapped = spec['original_package_mapping'][name]
        raw = inp.read(HERE / mapped['local']) if 'local' in mapped else read(mapped['retained'])
        support.need(len(raw) == expected['bytes'] and support.sha(raw) == expected['sha256'],
                     'all82 complete original source-package inputs with explicit physical relocation')
    support.need(inp.read(HERE / 'cases.py') == inp.read(qbase / 'cases.py')
                 and inp.read(HERE / 'plan.json') == inp.read(qbase / 'plan.json'), 'entire original recipe source and plan unchanged')
    native = root / 'stages' / native_stage / 'native'
    nr = document(native_stage + '/native/report.json')
    pr = document(pure_stage + '/native/report.json')
    nr_inputs = document(native_stage + '/native/inputs.json')
    source_identities = {}
    for group, prefix in (('source_package', ''), ('repository', 'repository/'),
                          ('qualification', 'finite-v1/qualification/')):
        for name, row in lock[group].items():
            original = str(ORIGINAL_ROOT / (prefix + name))
            fact = {k: row[k] for k in ('bytes', 'sha256')}
            support.need(original not in source_identities or source_identities[original] == fact,
                         'identical repeated original source binding')
            source_identities[original] = fact
    source_identities[str(ORIGINAL_ROOT / 'finite-v1/qualification/source-lock.json')] = dict(
        bytes=len(lock_raw), sha256=support.sha(lock_raw))
    support.need(nr_inputs['schema'] == 'heptatorch.select-scatter60006.sixdtype-native-inputs.v2'
                 and nr_inputs['source_lock_sha256'] == support.sha(lock_raw)
                 and nr_inputs['native'] == {k: spec['native'][k] for k in ('bytes', 'sha256')}
                 and set(nr_inputs['source_inputs']) == set(source_identities) and len(source_identities) == 101
                 and all({k: nr_inputs['source_inputs'][p][k] for k in ('bytes', 'sha256')} == fact
                         for p, fact in source_identities.items())
                 and native_process['argv'][1:4] == ['-I', '-S', '-B']
                 and native_process['argv'][4:] == nr_inputs['argv'],
                 'all101 original source bindings, exact native image and actual supervised argv')
    census = document(native_stage + '/native/records.json')
    current = support.census(native);current.pop('records.json')
    support.need(census['schema'] == 'heptatorch.complete-native-output-inventory.v1'
                 and census['files'] == current and len(current) + 1 == pr['output_files'] == 5417,
                 'all original native record files and raw bytes without omissions')
    support.need(nr['status'] == 'PASS_FINITE_PUBLIC_NATIVE_MODEL_ONLY'
                 and pr['status'] == 'PASS_COMPLETE_RETAINED_NATIVE_REPLAY'
                 and nr['build'] == nr_inputs['build'] == bound
                 and all(nr[k] == pr[k] == v for k, v in COUNTS.items())
                 and pr['original_report'] == {k: facts[native_stage + '/native/report.json'][k] for k in ('bytes', 'sha256')}
                 and pr['all_owner_blocks_consumed'] and nr['native_executed']
                 and not nr['Torch_executed'] and not nr['official_comparison_performed']
                 and nr['official_version_and_is_view'] is None and not nr['private_descriptor_or_fault_injection'],
                 'original finite native/pure reports, with official equivalence explicitly unbound')
    plan = fixtures.plan()
    support.need(json.loads(inp.read(HERE / 'plan.json')) == plan
                 and fixtures.digest(plan) == nr['plan_sha256'] == nr_inputs['plan_sha256'],
                 'all130 accepted and48 separate control recipes preserved')
    rows = [json.loads(line) for line in inp.read(native / 'cases.jsonl').decode().splitlines()]
    support.need(len(rows) == len(nr['sessions']) == 356, 'every original lifecycle row and termination')
    core = load(qbase / 'native_core.py', 'scatter_frozen_public_core_reader')
    old = load(frozen_repo / 'tests/rankn_shape_views/native_replay.py', 'scatter_original_wire_decoder')
    observer = load(frozen_repo / 'tests/rankn_views/observer.py', 'scatter_original_whole_owner_decoder')
    storage = load(frozen_repo / 'tests/rankn_views/owner_cas.py', 'scatter_original_cas_decoder')
    cas = storage.Reader(native / 'owner-cas')

    class ReplayRun:
        def __init__(self, session):
            self.session = session;self.observer = observer
            self.wire = types.SimpleNamespace(Payload=old.Payload, reference=old.ref)
        def call(self, commands, *, label, error=0):
            return self.session.call(commands, label, error)
        def owner(self, label):
            row, raw = self.session.owner(label)
            return dict(bytes=raw, pointer=row['pointer'], length=row['length'], live=row['live'])

    frames = [];totals = {k: 0 for k in ('frames', 'owners', 'snapshots', 'fields', 'relations', 'relation_values',
                                      'refusals', 'late_rollback', 'stale_refusals')}
    count = rollback = 0
    for control, samples, orders in ((False, plan['cases'], fixtures.RELEASE_ORDERS),
                                      (True, plan['controls'], fixtures.CONTROL_RELEASE_ORDERS)):
        for index, sample in enumerate(samples):
            for order in orders:
                name = ('control' if control else 'case') + f'-{index:03d}-{order}'
                session = old.Session(native / name, bound, cas, observer, nr['sessions'][count])
                actual = (core.execute_control if control else core.execute)(ReplayRun(session), sample, order)
                actual.update(index=index, session=name)
                support.need(actual == rows[count], 'entire original case reconstructed by unchanged core and independent wire/Owner readers')
                session.finish();expected = fixtures.counts(sample, control)
                support.need(session.at == expected['frames'] and session.owner_at == expected['owners'], 'all original frame and Owner observations consumed')
                original_frames = [json.loads(line) for line in inp.read(native / name / 'frames.jsonl').decode().splitlines()]
                support.need(len({r['label'] for r in original_frames}) == len(original_frames), 'unique original frame labels')
                frames.append({r['label']: r for r in original_frames})
                for key in totals:totals[key] += expected[key]
                rollback += session.rollback_bytes;count += 1
    support.need({p.stem for p in (native / 'owner-cas/owners').iterdir()} == cas.used_owners
                 and {p.name[:-3] for p in (native / 'owner-cas/blocks').iterdir()} == cas.used_blocks,
                 'every original whole Owner and compressed block was consumed')
    support.need(count == 356 and all(totals[k] == COUNTS[k] for k in totals)
                 and rollback == pr['complete_rollback_bytes'] == 2631126336, 'complete original independent pure totals')
    support.need(reader.bind(root / 'stages/cold/own-cold-v1/native', 2387,
                 'select_scatter60006_sixdtype_v2', frozen_repo) == bound, 'all135 artifacts stable after full record reading')
    return rows, frames, dict(schema='heptatorch.select-scatter60006.sixdtype-retained-admission.v1',
        status='PASS_COMPLETE_RETAINED_NATIVE_AND_ORIGINAL_REPLAY', files=len(facts), counts=COUNTS,
        source=spec['source'], native=spec['native'], original_SOURCE=pin(source_name),
        original_cold_report=pin('cold/own-cold-v1/report.json'), original_cold_program_supervisor=cold_process,
        original_build_report=pin('cold/own-cold-v1/native/build.json'), original135_binding=bound,
        original_native_process=native_process, original_pure_process=pure_process,
        native_report=pin(native_stage + '/native/report.json'), pure_report=pin(pure_stage + '/native/report.json'),
        all_original_sources_read=True, complete_rollback_bytes=rollback, all_owner_blocks_consumed=True,
        original_outer_FIRST_SDK=None, original_outer_terminal_SDK=None,
        original_outer_SDK_gap='Not persisted before the original runtime reset; complete program supervisor is retained separately.',
        historical_physical_metadata_retained=True, restored_inodes_not_claimed_equal_to_history=True,
        native_process_launched=False, compiler_executed=False, Torch_executed=False,
        original_process_rerun=False, official_reference_compared=False,
        whole_declaration_qualified=False, automatic_AD_qualified=False)
