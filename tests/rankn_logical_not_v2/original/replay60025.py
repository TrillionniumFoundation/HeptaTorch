#!/usr/bin/env python3
"""Read every actual logical_not2553 frame, raw Owner and fixed Torch result."""
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import stat
import struct
import sys
import time
import traceback
from types import SimpleNamespace

ROOT = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch')
OUT = Path(__file__).resolve().parent
PLAN = json.loads((OUT / 'plan.json').read_bytes())
NATIVE = Path(PLAN['native_root'])
REFERENCE = Path(PLAN['reference_root'])
PACKAGE = ROOT / 'tests/rankn_logical_not_v1'
BUILD = Path('/tmp/HeptaTorch-logical-not2553-build-v1/native/build.json')
PARENT = Path('/tmp/HeptaTorch-isfinite2547-source-restored-v2/aggregate.hepta')
SOURCE = 'c0b79d6c92868ae17a6f85e909d997f14c9c5d0321bd21b2aea16444261915f1'
ELF = 'd275ecd550b638cb9a3d12de9636d9e117bf517d9cd1673f679473a807a0672a'


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), 'complete regular input: ' + str(path))
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    after = path.lstat()
    fields = lambda row: (row.st_dev, row.st_ino, row.st_size, row.st_mode, row.st_mtime_ns, row.st_ctime_ns)
    need(fields(before) == fields(after), 'unchanged complete read: ' + str(path))
    return dict(bytes=before.st_size, sha256=digest, mode=stat.S_IMODE(before.st_mode))


def save(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + '\n')


def census(directory):
    rows = {}
    for path in sorted(directory.rglob('*')):
        info = path.lstat()
        if stat.S_ISDIR(info.st_mode):
            continue
        need(stat.S_ISREG(info.st_mode), 'no unsupported original evidence entry: ' + str(path))
        rows[str(path.relative_to(directory))] = identity(path)
    return rows


def guard():
    space = os.statvfs('/tmp')
    available = space.f_bavail * space.f_frsize
    written = sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file())
    need(available >= PLAN['tmp_reserve_bytes'], 'original fixed tmp reserve')
    need(written <= PLAN['new_output_limit_bytes'], 'original fixed new-output limit')
    return dict(tmp_free_bytes=available, output_bytes=written)


def audit(event, args):
    if event in ('subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.posix_spawnp', 'os.fork', 'os.forkpty'):
        raise RuntimeError('This complete replay never launches native, Torch or another process: ' + event)
    if event == 'open' and isinstance(args[0], (str, bytes, os.PathLike)):
        mode, flags = args[1], args[2]
        writing = bool(isinstance(mode, str) and any(c in mode for c in 'wax+'))
        writing |= bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
        if writing:
            path = Path(os.fsdecode(args[0])).absolute()
            need(path.is_relative_to(OUT), 'pure readback writes only its fresh audit output')


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated complete original assertions')
    resource.setrlimit(resource.RLIMIT_AS, (PLAN['address_space_limit_bytes'], PLAN['address_space_limit_bytes']))
    sys.addaudithook(audit)
    began = time.monotonic()
    save('initial-resources.json', guard())
    before_native, before_reference = census(NATIVE), census(REFERENCE)
    save('native-before.json', before_native)
    save('reference-before.json', before_reference)
    original = json.loads((NATIVE / 'report.json').read_bytes())
    captured_inputs = json.loads((NATIVE / 'inputs.json').read_bytes())
    need(original['status'] == 'PASS_NATIVE_ACTUAL_TORCH_LOGICAL_NOT'
         and original['cases'] == original['calls'] == original['success_calls'] == 731
         and original['error_calls'] == 0 and original['frames'] == 5091
         and original['owner_observations'] == 7739, 'the exact complete native population')
    source_paths = {ROOT / name for name in captured_inputs['sources']}
    source_paths.update(ROOT / name for name in PLAN['old_readers'])
    source_paths.update((Path(__file__), OUT / 'plan.json'))
    source_before = {str(p): identity(p) for p in sorted(source_paths)}
    for name, digest in captured_inputs['sources'].items():
        need(source_before[str(ROOT / name)]['sha256'] == digest
             == identity(NATIVE / 'producer' / name)['sha256'], 'all actual captured native producers: ' + name)
    for name, pin in PLAN['old_readers'].items():
        need({k: source_before[str(ROOT / name)][k] for k in pin} == pin, 'complete original independent pure reader')
    save('sources-before.json', source_before)

    gate = load(PACKAGE / 'run.py', 'logical_not2553_complete_original_gate')
    gate.scope['s'].pin_helpers()
    samples, references, reference_report = gate.read_reference(REFERENCE)
    need(captured_inputs['reference_report_sha256'] == sha((REFERENCE / 'report.json').read_bytes())
         and captured_inputs['reference_observations_sha256'] == reference_report['observations_sha256'],
         'native and independently admitted entire actual Torch reference are identical')
    binder = gate.scope['binder']
    binding_raw = (PACKAGE / 'binding.py').read_bytes()
    binding_metadata = json.loads((PACKAGE / 'producer-derivations.json').read_bytes())['binding']
    boundary = b'\ndef source_paths():\n'
    need(binding_raw.count(boundary) == 1, 'one explicit complete source-path forwarding addition')
    generated_prefix = binding_raw.split(boundary, 1)[0]
    suffix = binding_raw[len(generated_prefix):]
    need(sha(generated_prefix) == binding_metadata['wrapper_sha256']
         and suffix == b'\ndef source_paths():\n    return [ORIGINAL, *scope["source_paths"]()]\n'
         and sha(binding_raw) == captured_inputs['sources']['tests/rankn_logical_not_v1/binding.py']
         and binder.DERIVATION['derived_sha256'] == binding_metadata['derived_sha256']
         and binder.DERIVATION['original_sha256'] == binding_metadata['original_sha256']
         and binder.DERIVATION['complete_original_inverse'] is True,
         'full executed binding and exact original inverse; old wrapper metadata is only the generation-stage prefix')
    save('binding-wrapper-metadata-observation.json', dict(
        original_metadata=binding_metadata, original_metadata_unchanged=True,
        actual_complete_binding=identity(PACKAGE / 'binding.py'),
        generation_stage_prefix=dict(bytes=len(generated_prefix), sha256=sha(generated_prefix)),
        complete_source_path_forwarding_suffix=suffix.decode(),
        original_field_wrapper_sha256_is_generation_stage_prefix=True,
        actual_native_input_full_wrapper_sha256_matches=True,
        complete_original_source_inverse_verified=True, no_original_test_or_result_modified=True))
    bound = binder.bind(BUILD, BUILD.parent / 'heptatorch', SOURCE, PARENT)
    need(bound == original['build'] == captured_inputs['build'] and bound['native_sha256'] == ELF
         and bound['functions'] == 2553 and bound['objects'] == 46, 'all actual cold native artifacts and source inverse')
    save('complete-build-before.json', bound)

    native, gradient, control = gate.scope['native'], gate.scope['gradient'], gate.scope['control']
    wire = load(ROOT / 'tests/rankn_shape_views/native_replay.py', 'logical_not_original_full_transport_reader')
    observer = load(ROOT / 'tests/rankn_views/observer.py', 'logical_not_original_complete_noad_owner')
    storage = load(ROOT / 'tests/rankn_views/owner_cas.py', 'logical_not_original_complete_cas')
    cas = storage.Reader(NATIVE / 'owner-cas')

    class Session(wire.Session):
        """Keep the whole original wire/error reader; add its existing readonly predicates."""
        def __init__(self, *args):
            super().__init__(*args)
            self.readonly_bytes = 0

        def call(self, commands, label, error=0, readonly=False):
            need(not (error and readonly), 'distinct original readonly and rollback paths')
            if error:
                return super().call(commands, label, error)
            before = self.owner(label + '-before') if readonly else None
            result = super().call(commands, label, 0)
            frame = self.frames[self.at - 1]
            transport = self.transport['rows'][self.at - 1]
            need(set(transport) == {'frame', 'pid', 'response_bytes', 'stdin_open'}, 'complete transport row fields')
            if readonly:
                after = self.owner(label + '-after')
                old, new = before[0], after[0]
                need(before[1] == after[1] and old['length'] == new['length'], 'complete readonly Owner bytes')
                need(frame['readonly'] is True and frame['rollback'] is False
                     and frame['complete_owner_unchanged'] is True, 'literal readonly metadata')
                need(frame['owner_before_sha256'] == old['sha256'] == frame['owner_after_sha256'] == new['sha256']
                     and frame['owner_length'] == old['length']
                     and frame['owner_before_pointer'] == old['pointer']
                     and frame['owner_after_pointer'] == new['pointer'], 'exact readonly observation binding')
                self.readonly_bytes += old['length']
            else:
                need('readonly' not in frame and 'rollback' not in frame, 'ordinary successful transaction metadata')
            return result

        def finish(self):
            need(self.at == len(self.frames) and self.owner_at == len(self.owners), 'all original observations consumed')
            need(self.rollback_bytes == self.terminal['rollback_bytes']
                 and self.readonly_bytes == self.terminal['readonly_bytes'], 'complete rollback and readonly census')

    def no_session(*args, **kwargs):
        raise RuntimeError('No native process may be constructed during independent replay')

    independent_wire = SimpleNamespace(Payload=wire.Payload, reference=wire.ref, packet=wire.encode,
        parse=wire.response, bits=lambda value: struct.unpack('<I', struct.pack('<f', value))[0], Session=no_session)

    class Retained:
        def __init__(self, recorded):
            self.recorded, self.wire, self.observer = recorded, independent_wire, observer
            self.path, self.session = recorded.path, self

        @property
        def frames(self):
            return self.recorded.at

        @property
        def pid(self):
            return self.recorded.pid

        def call(self, commands, *, label, error=0, readonly=False):
            return self.recorded.call(commands, label, error, readonly)

        def owner(self, label):
            row, raw = self.recorded.owner(label)
            return dict(bytes=raw, pointer=row['pointer'], length=row['length'], live=row['live'])

        def finish(self):
            self.recorded.finish()
            return dict(self.recorded.terminal)

        def failure(self):
            pass

    sessions = []
    actual_rows = [json.loads(line) for line in (NATIVE / 'cases.jsonl').read_text().splitlines()]
    need(len(actual_rows) == len(samples) == 731, 'every unique original sample row')
    session_records = original['sessions']
    need([r['name'] for r in session_records] == [f'batch-{i:04d}' for i in range(46)] + ['controls', 'resources'],
         'all original 46 ordinary processes plus controls and resource process')
    current = None
    completed_rows = []
    for index, (sample, record) in enumerate(zip(samples, actual_rows)):
        name = f'batch-{index // 16:04d}'
        if current is None or current.path.name != name:
            if current is not None:
                current.finish()
                sessions.append(current.recorded)
            expected = session_records[index // 16]
            current = Retained(Session(NATIVE / name, bound, cas, observer, expected))
            current.call([], label='initialize')
            guard()
        execute = gradient.execute if 'gradient' in sample else native.execute
        actual = execute(current, sample, references[sample['id']], index)
        actual['session'] = name
        need(actual == record, 'all original numerical/descriptor/lifetime/graph predicates and recorded case: ' + sample['id'])
        completed_rows.append(actual)
    current.finish()
    sessions.append(current.recorded)
    save('case-replay.json', completed_rows)
    print(json.dumps(dict(stage='all731-complete-original-predicates', cases=len(completed_rows))), flush=True)

    sample = next(row for row in samples if row['id'] == 'd0-scalar0-word0')
    active = Retained(Session(NATIVE / 'controls', bound, cas, observer, session_records[46]))
    active.call([], label='initialize')
    controls = control.controls(active, sample, references[sample['id']])
    need(all(original[key] == value for key, value in controls.items()), 'all original protocol and inherited gradient controls')
    active.finish()
    sessions.append(active.recorded)

    # The complete resource checker is retained. Its four producer-only
    # transport/capture statements become reads of their exact original bytes.
    control_tree = ast.parse(control.source)
    definition = next(n for n in control_tree.body if isinstance(n, ast.FunctionDef) and n.name == 'resources')
    body = ''.join(control.source.splitlines(keepends=True)[definition.lineno - 1:definition.end_lineno])
    edits = [
        ('run = s.Run(binary, path, cas, limited, observer)', 'run = RETAINED_RESOURCE_ENTRY'),
        ('limits = Path(f"/proc/{run.session.pid}/limits").read_bytes()', 'limits = (path / "child-limits.txt").read_bytes()'),
        ('(path / "child-limits.txt").write_bytes(limits)', 's.need((path / "child-limits.txt").read_bytes() == limits, "whole original captured limits")'),
        ('s.save(path.parent / "resource-recoveries.json", recoveries)',
         's.need(json.loads((path.parent / "resource-recoveries.json").read_bytes()) == recoveries, "every complete original recovery record")'),
    ]
    derived = body
    for before, after in edits:
        need(derived.count(before) == 1 and after not in derived, 'one resource capture/transport replacement')
        derived = derived.replace(before, after)
    inverse = derived
    for before, after in reversed(edits):
        need(inverse.count(after) == 1, 'one complete resource inverse site')
        inverse = inverse.replace(after, before)
    need(inverse == body, 'entire original resource function restores byte-for-byte')
    save('resource-function-inverse.json', dict(original_bytes=len(body.encode()), original_sha256=sha(body.encode()),
        derived_bytes=len(derived.encode()), derived_sha256=sha(derived.encode()), complete_original_inverse=True,
        numerical_population_and_assertions_unchanged=True,
        edits=[dict(before=a, after=b) for a, b in edits]))
    (OUT / 'original-resource-function.py').write_text(body)
    (OUT / 'pure-resource-function.py').write_text(derived)
    active = Retained(Session(NATIVE / 'resources', bound, cas, observer, session_records[47]))
    namespace = dict(control.scope, RETAINED_RESOURCE_ENTRY=active, json=json)
    exec(compile(derived, str(OUT / 'pure-resource-function.py'), 'exec'), namespace)
    terminal, resources = namespace['resources'](BUILD.parent / 'heptatorch', NATIVE / 'resources', cas,
        independent_wire, observer, sample, references[sample['id']])
    need(terminal == session_records[47] and resources['failures'] == original['resource_failures']
         and len(resources['failures']) == original['allocation_refusals'] == 7
         and len(resources['recoveries']) == resources['smaller_recovery_calls'] == original['smaller_recovery_calls'] == 7
         and resources['identical_request_recovery'] is original['identical_request_recovery'] is False,
         'all seven actual allocation failures and all seven original smaller-request recoveries')
    sessions.append(active.recorded)

    frames = sum(s.at for s in sessions)
    owners = sum(s.owner_at for s in sessions)
    owner_bytes = sum(row['length'] for s in sessions for row in s.owners)
    cas_report = original['owner_cas']
    need(frames == original['frames'] == 5091 and owners == original['owner_observations'] == 7739,
         'every original frame and physical observation consumed')
    need(owner_bytes == cas_report['cumulative_raw_bytes'] == 5409746736
         and owners == cas_report['actual_observations']
         and cas_report['block_bytes'] == storage.BLOCK_BYTES == 65536
         and cas_report['full_raw_owner_bytes_retained'] is True, 'whole raw physical byte census')
    need({p.stem for p in (NATIVE / 'owner-cas/owners').iterdir()} == cas.used_owners
         and {p.stem for p in (NATIVE / 'owner-cas/blocks').iterdir()} == cas.used_blocks
         and len(cas.used_owners) == cas_report['unique_owners'] == 3208
         and len(cas.used_blocks) == cas_report['unique_blocks'] == 3862,
         'all original Owner manifests and every actual gzip block consumed with full hashes and EOF')
    need(sum(p.stat().st_size for p in (NATIVE / 'owner-cas/blocks').iterdir()) == cas_report['stored_compressed_block_bytes'],
         'complete compressed CAS byte inventory')
    need(sum(row['compared_elements'] for row in completed_rows) == original['compared_elements'] == 156332
         and sum(bool(row.get('gradient_input')) for row in completed_rows) == original['gradient_input_cases'] == 93
         and sum(row.get('inline_gradient_leaves', 0) for row in completed_rows) == original['inline_gradient_leaves'] == 36
         and sum(row.get('output_first_calls', 0) for row in completed_rows) == original['output_first_unary_calls'] == 3,
         'whole ordinary, gradient, inline and output-first populations independently reexecuted')
    after = binder.bind(BUILD, BUILD.parent / 'heptatorch', SOURCE, PARENT)
    need(after == bound, 'all complete native objects/source/composition unchanged after replay')
    save('complete-build-after.json', after)
    after_native, after_reference = census(NATIVE), census(REFERENCE)
    save('native-after.json', after_native)
    save('reference-after.json', after_reference)
    need(before_native == after_native and before_reference == after_reference, 'all original raw inputs unchanged byte/mode/file census')
    source_after = {str(p): identity(p) for p in sorted(source_paths)}
    save('sources-after.json', source_after)
    need(source_after == source_before, 'every complete original and independent replay producer unchanged')
    report = dict(schema='heptatorch.logical-not2553.complete-independent-pure-review.v1',
        status='PASS_ALL731_COMPLETE_ORIGINAL_PREDICATES_AND_EVERY_RAW_OWNER',
        source_sha256=SOURCE, native_sha256=ELF, cases=731, compared_elements=156332,
        sessions=len(sessions), frames=frames, owner_observations=owners, full_logical_owner_bytes=owner_bytes,
        unique_owners=len(cas.used_owners), unique_blocks=len(cas.used_blocks), gradient_input_cases=93,
        inline_gradient_leaves=36, output_first_unary_calls=3, controls=controls,
        actual_allocation_failures=7, smaller_request_recoveries=7, identical_request_recovery=False,
        whole_actual_Torch_reference_admitted=True, every_original_case_and_control_predicate_reexecuted=True,
        all_original_frames_and_owners_consumed=True, all_source_and_raw_inputs_unchanged=True,
        complete_native_build_read_before_and_after=True, original_native_files=len(before_native),
        original_reference_files=len(before_reference), frozen_source_files=len(source_before),
        native_executed=False, torch_executed=False, numerical_results_reused_only_from_actual_original_streams=True,
        no_new_numerical_qualification_claimed=True, elapsed_seconds=time.monotonic()-began,
        resources=guard(), max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        original_report=identity(NATIVE/'report.json'), original_reference_report=identity(REFERENCE/'report.json'),
        binding_wrapper_metadata_observation=identity(OUT/'binding-wrapper-metadata-observation.json'),
        raw_case_replay=identity(OUT/'case-replay.json'), resource_function_inverse=identity(OUT/'resource-function-inverse.json'))
    save('report.json', report)
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    try:
        main()
    except BaseException:
        save('failure.json', dict(status='FAIL_PURE_REVIEW_ATTEMPT_RETAINED', traceback=traceback.format_exc(),
             native_executed=False, torch_executed=False))
        raise
