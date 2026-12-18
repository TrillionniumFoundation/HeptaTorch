#!/usr/bin/env python3
"""Produce a separate public192 context that binds physical and historical bytes explicitly."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path('/tmp/heptatorch-public192-context-fix-c10d-v1')
BASIS = ROOT / 'basis'
OUT = ROOT / 'candidate'
def sha(raw): return hashlib.sha256(raw).hexdigest()
def pin(raw): return dict(bytes=len(raw), sha256=sha(raw))
def need(ok, message):
    if not ok: raise AssertionError(message)
def transform(raw, edits):
    result = raw
    for label, before, after in edits:
        a, b = before.encode(), after.encode()
        need(result.count(a) == 1 and a != b, 'one forward whole-file span: ' + label)
        result = result.replace(a, b, 1)
    reverse = result
    for label, before, after in reversed(edits):
        a, b = before.encode(), after.encode()
        need(reverse.count(b) == 1, 'one inverse whole-file span: ' + label)
        reverse = reverse.replace(b, a, 1)
    need(reverse == raw, 'complete original file bytes and order')
    ast.parse(result)
    return result, dict(original=pin(raw), derived=pin(result), whole_file_inverse_exact=True,
        replacements=[dict(label=n, before=a, after=b, count=1) for n,a,b in edits])

bridge = r'''
class HistoricalReaderInputs:
    """A historical byte view for the original six-source derivation only.

    Every call first binds the complete actual physical file with its actual
    SHA. A fixed original-source expectation then consumes the complete source
    inverse and returns its historical bytes. Module loading and the audit
    hook continue to read and compile actual physical bytes through TrackingInputs.
    """
    def __init__(self, track, repository, actual_sources, original_sources, restore):
        self.track = track
        self.repository = repository
        self.actual_sources = actual_sources
        self.original_sources = original_sources
        self.restore = restore
        self.calls = []
        names = ('cases.py', 'common.py', 'native.py', 'qualify.py', 'reference.py', 'run.py')
        self.paths = {str(repository / 'tests/public_f64_logical' / name): name for name in names}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        name = self.paths.get(str(path))
        if name is None or expected is None or expected != FILES[name]:
            return self.track.bind(path, expected)
        actual = self.track.bind(path, sha(self.actual_sources[name]))
        need(actual == self.actual_sources[name], 'the entire actual reader remains physically unchanged')
        relative = 'tests/public_f64_logical/' + name
        historical = self.restore(relative, actual, expected)
        need(historical == self.original_sources[name] and sha(historical) == expected,
             'every byte of the fixed historical reader is recovered')
        self.calls.append(dict(path=str(path), relative=relative,
            actual_physical_input=pin(actual), requested_original_sha256=expected,
            returned_historical_source=pin(historical),
            whole_source_inverse_required=actual != historical,
            only_original_source_derivation_uses_this_view=True))
        return historical

    def __getattr__(self, name):
        return getattr(self.track, name)

'''
basis_path = BASIS / 'tools/current_runtime/successor_image16_v1/public192_context.py'
raw = basis_path.read_bytes()
need(pin(raw) == dict(bytes=14785, sha256='8a462495c0b1a4345c621cfb2a04ffae39b61c9b2f64d660c64dd5ef1aa2b088'),
     'complete fixed predecessor context')
edits = [
    ('explicit historical six-reader view',
     '@contextmanager\ndef source_only(repository,inputs):\n',
     bridge + '@contextmanager\ndef source_only(repository,inputs):\n'),
    ('consume complete inverse proof identity',
     '        original,proof = restore_observer(relative,raw,track.bind)\n'
     "        need(type(original) is bytes and sha(original) == expected,'complete restored original SHA')\n",
     '        original,proof = restore_observer(relative,raw,track.bind)\n'
     "        need(type(original) is bytes and sha(original) == expected,'complete restored original SHA')\n"
     "        need(type(proof) is dict and proof.get('whole_file_inverse_exact') is True\n"
     "             and proof.get('derived_sha256') == sha(raw) and proof.get('original_sha256') == expected\n"
     "             and proof.get('native_execution_performed') is False\n"
     "             and proof.get('historical_PASS_transferred') is False,\n"
     "             'complete actual-to-historical source inverse and explicit nonqualification')\n"),
    ('one entered historical derivation view; actual loader unchanged',
     '            with observer.frozen_reader(repository,track) as qualifier:\n',
     '            reader_inputs = HistoricalReaderInputs(track,repository,actual_sources,original_sources,restore)\n'
     '            with observer.frozen_reader(repository,reader_inputs) as qualifier:\n'),
    ('independent old derivation consumes full original sources',
     "                    {n:actual_sources[n] for n in observer.READER_FILES},actual_sources['derive736.py'])\n",
     "                    {n:original_sources[n] for n in observer.READER_FILES},actual_sources['derive736.py'])\n"),
    ('explicit roles of historical view and actual loaded modules',
     '            source_inverse_proofs=restoration,\n',
     '            source_inverse_proofs=restoration,\n'
     '            entered_historical_reader_input_calls=reader_inputs.calls,\n'
     '            actual_modules_still_loaded_from_complete_physical_sources=True,\n'
     '            historical_views_used_only_for_original_six_source_derivations=True,\n'),
]
candidate, proof = transform(raw, edits)
tree0, tree1 = ast.parse(raw), ast.parse(candidate)
def definitions(source):
    lines = source.splitlines(keepends=True)
    return {n.name: b''.join(lines[min([n.lineno] + [d.lineno for d in n.decorator_list])-1:n.end_lineno])
            for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
before, after = definitions(raw), definitions(candidate)
need(set(after) == set(before) | {'HistoricalReaderInputs'}, 'one explicit new source-view class')
need(all(after[n] == b for n,b in before.items() if n != 'verify'), 'all other original complete definitions unchanged')
for name in ('ORIGINAL_READER', 'READER', 'FILES', 'NAMES', 'MODULE_FILES'):
    def assignment(source_tree):
        matches = [ast.dump(n, include_attributes=False) for n in source_tree.body
            if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)]
        need(len(matches)==1,'one fixed source constant '+name)
        return matches
    need(assignment(tree0)==assignment(tree1),'all original source constants unchanged '+name)
proof.update(unchanged_complete_definitions=sorted(set(before)-{'verify'}),
    unchanged_original_source_constants=['ORIGINAL_READER','READER','FILES','NAMES','MODULE_FILES'],
    original_frozen_reader_body_modified=False,
    original_derive736_body_modified=False,
    actual_physical_byte_reader_modified=False,
    source_only_audit_hook_modified=False,
    native_executed=False,Torch_executed=False)
destination = OUT / 'tools/current_runtime/successor_image16_v1/public192_joint_context.py'
destination.parent.mkdir(parents=True,exist_ok=True)
destination.write_bytes(candidate)
original_consumer = (BASIS/'tools/ci/f64_original2831_v1/consume_public192.py').read_bytes()
need(pin(original_consumer)==dict(bytes=3209,sha256='fcd19ca72dba274c5a93e67a984740c1578822751fbd95608f29cd7d09623f85'),'complete original consumer')
new_consumer, consumer_proof = transform(original_consumer, [
    ('bind the actual complete new context source',
     'CONTEXT = "8a462495c0b1a4345c621cfb2a04ffae39b61c9b2f64d660c64dd5ef1aa2b088"\n',
     'CONTEXT = "' + sha(candidate) + '"\n')])
consumer_destination = OUT/'tools/ci/full35_joint2831_v1/consume_public192.py'
consumer_destination.parent.mkdir(parents=True,exist_ok=True)
consumer_destination.write_bytes(new_consumer)
controller = (BASIS/'tools/ci/full35_joint2831_v1/run.py').read_bytes()
new_controller, controller_proof = transform(controller, [
    ('use the independently versioned joint consumer',
     '                str(repository / "tools/ci/f64_original2831_v1/consume_public192.py"), "--candidate", str(candidate), "--context",\n',
     '                str(repository / "tools/ci/full35_joint2831_v1/consume_public192.py"), "--candidate", str(candidate), "--context",\n'),
    ('actual new source; fixed69 external archive remains unchanged',
     '                str(EXTERNAL / SUCCESSOR / "public192_context.py"), "--physical-inputs",\n',
     '                str(repository / SUCCESSOR / "public192_joint_context.py"), "--physical-inputs",\n')
])
(OUT/'tools/ci/full35_joint2831_v1/run.py').write_bytes(new_controller)
lock_raw=(BASIS/'tools/ci/full35_joint2831_v1/inputs.json').read_bytes()
lock=json.loads(lock_raw)
new_files={}
for path in (destination,consumer_destination):
    relative=path.relative_to(OUT).as_posix()
    need(relative not in lock['files'],'distinct new joint-only input')
    new_files[relative]=dict(pin(path.read_bytes()),mode=420)
    lock['files'][relative]=new_files[relative]
encoded=(json.dumps(lock,sort_keys=True,indent=2)+'\n').encode()
restored=json.loads(encoded)
for path in new_files:del restored['files'][path]
need(restored==json.loads(lock_raw),'all original lock values, floors, counts and old-source pins unchanged')
# The exact original JSON bytes are retained, and reconstruction uses them only
# after proving the full parsed object and the two added rows are identical.
lock_proof=dict(original=pin(lock_raw),derived=pin(encoded),added_complete_input_rows=new_files,
    all_original_fields_preserved=True,original_raw_file='basis/tools/ci/full35_joint2831_v1/inputs.json',
    original_byte_reconstruction_requires_full_JSON_equality=True)
(OUT/'tools/ci/full35_joint2831_v1/inputs.json').write_bytes(encoded)
report=dict(status='PASS_COMPLETE_PUBLIC192_CONTEXT_SOURCE_INVERSES_ONLY',
    context=proof,consumer=consumer_proof,controller=controller_proof,lock=lock_proof,
    old_context_and_F64_consumer_files_unchanged=True,
    original_native_reader_pin='cc48760e9dad13dfdd834dca5086bc5fb96803dc29914d43b20f29cfb239320e',
    failed_run=50199727778,failed_job=154817729872,
    failed_run_source33_passed=33,failed_run_F64_native_started=False,
    new_joint_attempt_started=False,native_executed=False,Torch_executed=False)
(ROOT/'source-derivation.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=report['status'],context=pin(candidate),consumer=pin(new_consumer),controller=pin(new_controller),lock=pin(encoded),actual_joint_started=False),sort_keys=True))
